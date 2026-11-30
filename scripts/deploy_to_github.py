"""免安裝 Git！使用純 Python 直連 GitHub API 一鍵建立儲存庫、上傳全站檔案並自動開通免費網站與每日排程。"""

from __future__ import annotations

import base64
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
SKIP_DIRS = {"dist", "__pycache__", ".git", ".venv", "venv"}
SKIP_EXTS = {".pyc", ".pyo", ".pyd"}


def gh_api(
    method: str,
    endpoint: str,
    token: str,
    body: dict[str, Any] | None = None,
) -> tuple[int, dict[str, Any]]:
    url = f"https://api.github.com{endpoint}"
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
    # 最後才上傳 .github/workflows，確保觸發雲端編譯時所有程式與資料檔皆已到位
    return normal_files + workflow_files


def main() -> None:
    print("=" * 64)
    print("🚀 《算算日子 SuanSuan》免裝 Git 一鍵部署上線小幫手")
    print("=" * 64)
    print("\n請貼上您的 GitHub Personal Access Token（需勾選 repo 與 workflow 權限）：")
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

    repo = input("👉 請輸入想建立的網站儲存庫名稱（直接按 Enter 採用預設 suansuan-tw）：").strip() or "suansuan-tw"

    # 1. 檢查或自動建立公開儲存庫
    st_repo, _ = gh_api("GET", f"/repos/{owner}/{repo}", token)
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
    else:
        print(f"📦 偵測到現有儲存庫 {owner}/{repo}，將直接同步最新檔案...")

    # 2. 逐一同步專案檔案
    files = collect_project_files(ROOT_DIR)
    print(f"☁️ 正在上傳 {len(files)} 個核心程式與設定檔至雲端...")
    for idx, fpath in enumerate(files, start=1):
        rel_posix = fpath.relative_to(ROOT_DIR).as_posix()
        b64_content = base64.b64encode(fpath.read_bytes()).decode("ascii")

        st_get, existing = gh_api("GET", f"/repos/{owner}/{repo}/contents/{rel_posix}", token)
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
        print(f"   [{idx}/{len(files)}] ✔ {rel_posix}")

    # 3. 自動開通免費 GitHub Pages (GitHub Actions 模式)
    print("\n🌐 正在為您自動開通免費 GitHub Pages 網站主機...")
    st_pages, _ = gh_api("POST", f"/repos/{owner}/{repo}/pages", token, {"build_type": "workflow"})
    if st_pages == 409:
        gh_api("PUT", f"/repos/{owner}/{repo}/pages", token, {"build_type": "workflow"})

    owner_lower = owner.lower()
    live_root = (
        f"https://{owner_lower}.github.io"
        if repo.lower() == f"{owner_lower}.github.io"
        else f"https://{owner_lower}.github.io/{repo}"
    )

    print("\n" + "=" * 64)
    print("🎉 恭喜！全站程式碼與每日自動排程已成功部署上雲端！")
    print("=" * 64)
    print(f"⏳ 請等待約 60～90 秒讓 GitHub 雲端完成第一次編譯，之後即可開啟：")
    print(f"   🏠 您的公開網站首頁：   {live_root}/")
    print(f"   📲 IG 個人檔案傳送門： {live_root}/links/")
    print(f"   ⚙️ 雲端自動排程狀態頁： https://github.com/{owner}/{repo}/actions")
    print("\n👉 請把上面那串『公開網站首頁網址』複製貼回對話框告訴阿算助手，我們就繼續下一步串 IG！")


if __name__ == "__main__":
    main()
