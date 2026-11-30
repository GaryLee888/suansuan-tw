"""免安裝 Git！使用純 Python 直連 GitHub API 一鍵建立儲存庫、上傳全站檔案並自動開通免費網站與每日排程。"""

from __future__ import annotations

import base64
import hashlib
import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
SKIP_DIRS = {"dist", "__pycache__", ".git", ".venv", "venv"}
SKIP_EXTS = {".pyc", ".pyo", ".pyd", ".bat"}


def git_blob_sha1(raw_bytes: bytes) -> str:
    header = f"blob {len(raw_bytes)}\0".encode("ascii")
    return hashlib.sha1(header + raw_bytes).hexdigest()


def gh_api(
    method: str,
    endpoint: str,
    token: str,
    body: dict[str, Any] | None = None,
) -> tuple[int, dict[str, Any]]:
    safe_endpoint = urllib.parse.quote(endpoint, safe="/:?&=")
    url = f"https://api.github.com{safe_endpoint}"
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(
        url,
        data=data,
        method=method,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "Content-Type": "application/json",
            "User-Agent": "SuanSuan-OneClick-Deploy",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            raw = resp.read().decode("utf-8")
            return resp.status, (json.loads(raw) if raw else {})
    except urllib.error.HTTPError as err:
        raw = err.read().decode("utf-8", errors="ignore")
        try:
            parsed = json.loads(raw) if raw else {}
        except ValueError:
            parsed = {"message": raw}
        return err.code, parsed


def collect_project_files(root: Path) -> list[Path]:
    normal_files: list[Path] = []
    workflow_files: list[Path] = []
    for p in sorted(root.rglob("*")):
        if not p.is_file():
            continue
        rel_parts = p.relative_to(root).parts
        if any(part in SKIP_DIRS for part in rel_parts):
            continue
        if p.name == ".env" or p.suffix.lower() in SKIP_EXTS:
            continue
        if rel_parts[0] == ".github":
            workflow_files.append(p)
        else:
            normal_files.append(p)
    return normal_files + workflow_files


def main() -> None:
    print("=" * 64)
    print("🚀 《算算日子 SuanSuan》免裝 Git 一鍵部署上線小幫手 (已修復中文編碼)")
    print("=" * 64)
    print("\n請貼上剛才那組 GitHub Token：")
    token = input("👉 Token: ").strip()
    if not token:
        print("❌ 未輸入 Token，已取消。")
        sys.exit(1)

    status, user_info = gh_api("GET", "/user", token)
    if status != 200 or "login" not in user_info:
        print(f"❌ Token 驗證失敗（HTTP {status}）：{user_info.get('message', '')}")
        sys.exit(1)

    owner = user_info["login"]
    print(f"\n✅ 驗證成功！歡迎 GitHub 帳號：{owner}")

    repo = input("👉 請輸入網站儲存庫名稱（直接按 Enter 採用預設 suansuan-tw）：").strip() or "suansuan-tw"

    # 1. 檢查或自動建立公開儲存庫
    st_repo, repo_data = gh_api("GET", f"/repos/{owner}/{repo}", token)
    default_branch = "main"
    if st_repo == 404:
        print(f"📦 正在為您自動建立公開儲存庫 {owner}/{repo} ...")
        st_create, create_info = gh_api(
            "POST",
            "/user/repos",
            token,
            {
                "name": repo,
                "description": "算算日子 SuanSuan｜台灣家庭薪資・補助・房貸精算室",
                "private": False,
                "auto_init": True,
            },
        )
        if st_create not in (200, 201):
            print(f"❌ 建立儲存庫失敗（HTTP {st_create}）：{create_info.get('message', '')}")
            sys.exit(1)
        default_branch = create_info.get("default_branch", "main")
    else:
        default_branch = repo_data.get("default_branch", "main")
        print(f"📦 偵測到現有儲存庫 {owner}/{repo}，將快速補齊剩餘檔案...")

    # 2. 先開通免費 GitHub Pages (GitHub Actions 模式)，確保後續排程可直接發布網站
    print("🌐 正在確認開通免費 GitHub Pages 網站主機...")
    st_pages, _ = gh_api("POST", f"/repos/{owner}/{repo}/pages", token, {"build_type": "workflow"})
    if st_pages in (409, 422):
        gh_api("PUT", f"/repos/{owner}/{repo}/pages", token, {"build_type": "workflow"})

    # 3. 逐一同步專案檔案（已上傳過的檔案會秒速跳過！）
    files = collect_project_files(ROOT_DIR)
    print(f"☁️ 正在檢查並同步 {len(files)} 個雲端檔案...")
    for idx, fpath in enumerate(files, start=1):
        rel_posix = fpath.relative_to(ROOT_DIR).as_posix()
        raw_bytes = fpath.read_bytes()
        local_sha = git_blob_sha1(raw_bytes)

        st_get, existing = gh_api("GET", f"/repos/{owner}/{repo}/contents/{rel_posix}", token)
        if st_get == 200 and existing.get("sha") == local_sha:
            print(f"   [{idx}/{len(files)}] ⚡ 已在雲端無須重傳：{rel_posix}")
            continue

        b64_content = base64.b64encode(raw_bytes).decode("ascii")
        put_body: dict[str, Any] = {
            "message": f"chore: sync {rel_posix}",
            "content": b64_content,
        }
        if st_get == 200 and "sha" in existing:
            put_body["sha"] = existing["sha"]

        st_put, put_res = gh_api("PUT", f"/repos/{owner}/{repo}/contents/{rel_posix}", token, put_body)
        if st_put not in (200, 201):
            print(f"❌ 上傳 {rel_posix} 失敗（HTTP {st_put}）：{put_res.get('message', '')}")
            if ".github/workflows" in rel_posix:
                print("💡 提示：請確認產生 Token 時有勾選『workflow』權限！")
            sys.exit(1)
        print(f"   [{idx}/{len(files)}] ✔ 上傳成功：{rel_posix}")

    # 4. 主動觸發一次雲端編譯與上線工作流
    gh_api(
        "POST",
        f"/repos/{owner}/{repo}/actions/workflows/daily_autopilot.yml/dispatches",
        token,
        {"ref": default_branch},
    )

    owner_lower = owner.lower()
    live_root = (
        f"https://{owner_lower}.github.io"
        if repo.lower() == f"{owner_lower}.github.io"
        else f"https://{owner_lower}.github.io/{repo}"
    )

    print("\n" + "=" * 64)
    print("🎉 大功告成！全站程式碼與每日自動排程已成功部署上雲端！")
    print("=" * 64)
    print("⏳ 請等待約 60～90 秒讓 GitHub 雲端完成第一次網站編譯，之後即可點擊開啟：")
    print(f"   🏠 您的公開網站首頁：   {live_root}/")
    print(f"   📲 IG 個人檔案傳送門： {live_root}/links/")
    print(f"   ⚙️ 雲端自動排程進度頁： https://github.com/{owner}/{repo}/actions")
    print("\n👉 請把上面那串『公開網站首頁網址』複製貼回對話框告訴阿算助手，我們就進入第 2 站串 IG！")


if __name__ == "__main__":
    main()
