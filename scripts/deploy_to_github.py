"""免安裝 Git！使用純 Python 直連 GitHub API 一鍵上傳、開通 GitHub Pages 並即時監控雲端上線進度。"""

from __future__ import annotations

import base64
import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import webbrowser
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
ENV_FILE = ROOT_DIR / ".env"
SKIP_DIRS = {"dist", "__pycache__", ".git", ".venv", "venv", "generated_assets"}
SKIP_EXTS = {".pyc", ".pyo", ".pyd", ".bat", ".html"}
SKIP_FILES = {
    ".env",
    "suansuan_config.json",
    "suansuan_history.json",
    "suansuan_usage.json",
    "suansuan_replied_comments.json",
}


def git_blob_sha1(raw_bytes: bytes) -> str:
    header = f"blob {len(raw_bytes)}\0".encode("ascii")
    return hashlib.sha1(header + raw_bytes).hexdigest()


def load_saved_token() -> str:
    if not ENV_FILE.exists():
        return ""
    for line in ENV_FILE.read_text(encoding="utf-8", errors="ignore").splitlines():
        if line.startswith("GITHUB_TOKEN="):
            return line.split("=", 1)[1].strip()
    return ""


def save_token_locally(token: str) -> None:
    # .env 已在 .gitignore 與上傳排除清單中，只會保存在您的個人電腦不會外洩
    ENV_FILE.write_text(f"GITHUB_TOKEN={token}\n", encoding="utf-8")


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


def ensure_github_pages_workflow_mode(owner: str, repo: str, default_branch: str, token: str) -> bool:
    st_check, pages_info = gh_api("GET", f"/repos/{owner}/{repo}/pages", token)
    if st_check == 200:
        if pages_info.get("build_type") != "workflow":
            gh_api("PUT", f"/repos/{owner}/{repo}/pages", token, {"build_type": "workflow"})
        return True

    # 嘗試直接以 workflow 模式建立 Pages
    st_p1, _ = gh_api(
        "POST",
        f"/repos/{owner}/{repo}/pages",
        token,
        {"build_type": "workflow", "source": {"branch": default_branch, "path": "/"}},
    )
    if st_p1 in (200, 201, 409):
        gh_api("PUT", f"/repos/{owner}/{repo}/pages", token, {"build_type": "workflow"})
        return True

    # 備援：先以分支建立再切換為 workflow
    st_p2, _ = gh_api(
        "POST",
        f"/repos/{owner}/{repo}/pages",
        token,
        {"source": {"branch": default_branch, "path": "/"}},
    )
    if st_p2 in (200, 201, 409):
        gh_api("PUT", f"/repos/{owner}/{repo}/pages", token, {"build_type": "workflow"})
        return True

    st_recheck, _ = gh_api("GET", f"/repos/{owner}/{repo}/pages", token)
    return st_recheck == 200


def collect_project_files(root: Path) -> list[Path]:
    normal_files: list[Path] = []
    workflow_files: list[Path] = []
    for p in sorted(root.rglob("*")):
        if not p.is_file():
            continue
        rel_parts = p.relative_to(root).parts
        if any(part in SKIP_DIRS for part in rel_parts):
            continue
        if (
            p.name in SKIP_FILES
            or p.name.startswith("suansuan_auto_studio")
            or p.suffix.lower() in SKIP_EXTS
        ):
            continue
        if rel_parts[0] == ".github":
            workflow_files.append(p)
        else:
            normal_files.append(p)
    return normal_files + workflow_files


def wait_for_workflow_completion(owner: str, repo: str, token: str) -> tuple[bool, str]:
    print("\n⏳ 正在連線監控 GitHub 雲端網站編譯進度（約需 50～80 秒，請勿關閉視窗）...")
    time.sleep(6)
    for elapsed in range(6, 210, 6):
        st, runs_data = gh_api("GET", f"/repos/{owner}/{repo}/actions/runs?per_page=5", token)
        runs = runs_data.get("workflow_runs", []) if st == 200 else []
        if runs:
            # 優先尋找正在排隊或執行中的最新任務（忽略被新提交自動取代而 cancelled 的舊任務）
            active = [r for r in runs if r.get("status") != "completed"]
            if active:
                cur = active[0]
                print(f"   🔄 雲端正在編譯 149 個網頁與 PNG 圖卡中...（已執行 {elapsed} 秒，狀態：{cur.get('status')}）")
                time.sleep(6)
                continue

            # 全部皆已 completed，取最新一筆非 cancelled 的結果
            non_cancelled = [r for r in runs if r.get("conclusion") != "cancelled"]
            target = non_cancelled[0] if non_cancelled else runs[0]
            conclusion = target.get("conclusion")
            run_id = target.get("id")
            html_url = target.get("html_url", f"https://github.com/{owner}/{repo}/actions")
            if conclusion == "success":
                return True, html_url

            # 若失敗，自動抓出哪一個步驟報錯方便秒速診斷
            failed_step_msg = ""
            st_j, jobs_data = gh_api("GET", f"/repos/{owner}/{repo}/actions/runs/{run_id}/jobs", token)
            if st_j == 200:
                for job in jobs_data.get("jobs", []):
                    for step in job.get("steps", []):
                        if step.get("conclusion") == "failure":
                            failed_step_msg = f"｜失敗步驟：{step.get('name')}"
                            break
            return False, f"雲端工作流狀態：{conclusion}{failed_step_msg}（詳見 {html_url}）"
        else:
            print(f"   🔄 等待雲端排程啟動中...（{elapsed} 秒）")
        time.sleep(6)
    return False, f"等待逾時，請查看 https://github.com/{owner}/{repo}/actions"


def main() -> None:
    quick_sync = "--quick-sync" in sys.argv
    print("=" * 66)
    print("🚀 《算算日子 SuanSuan》一鍵部署與即時上線監控小幫手")
    print("=" * 66)

    token = load_saved_token()
    if token:
        st_saved, saved_user = gh_api("GET", "/user", token)
        if st_saved == 200 and "login" in saved_user:
            print(f"\n🔑 已自動讀取本機儲存的 GitHub 通行證（帳號：{saved_user['login']}）！")
        else:
            token = ""

    if not token:
        print("\n請貼上您的 GitHub Token（貼上這次後會自動保存在本機，下次免重貼！）：")
        token = input("👉 Token: ").strip()
        if not token:
            print("❌ 未輸入 Token，已取消。")
            sys.exit(1)
        os.system("cls" if os.name == "nt" else "clear")
        print("🔒 已安全儲存並自動清除畫面上的 Token（截圖也不怕外洩！）")

    status, user_info = gh_api("GET", "/user", token)
    if status != 200 or "login" not in user_info:
        print(f"❌ Token 驗證失敗（HTTP {status}）：{user_info.get('message', '')}")
        sys.exit(1)

    save_token_locally(token)
    owner = user_info["login"]
    repo = "suansuan-tw" if quick_sync else (input("👉 網站儲存庫名稱（直接按 Enter 採用預設 suansuan-tw）：").strip() or "suansuan-tw")

    st_repo, repo_data = gh_api("GET", f"/repos/{owner}/{repo}", token)
    default_branch = "main"
    if st_repo == 404:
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

    pages_ok = ensure_github_pages_workflow_mode(owner, repo, default_branch, token)
    if pages_ok:
        print("✅ GitHub Pages 免費網站主機狀態：已成功開通 (GitHub Actions 模式)")
    else:
        print(
            f"⚠️ 提醒：請在瀏覽器打開 https://github.com/{owner}/{repo}/settings/pages "
            "將 Source 選為『GitHub Actions』"
        )

    files = collect_project_files(ROOT_DIR)
    print(f"☁️ 正在同步最新修正檔案（共檢查 {len(files)} 個檔案）...")
    updated_count = 0
    for idx, fpath in enumerate(files, start=1):
        rel_posix = fpath.relative_to(ROOT_DIR).as_posix()
        raw_bytes = fpath.read_bytes()
        local_sha = git_blob_sha1(raw_bytes)

        st_get, existing = gh_api("GET", f"/repos/{owner}/{repo}/contents/{rel_posix}", token)
        if st_get == 200 and existing.get("sha") == local_sha:
            continue

        put_body: dict[str, Any] = {
            "message": f"chore: sync {rel_posix}",
            "content": base64.b64encode(raw_bytes).decode("ascii"),
        }
        if st_get == 200 and "sha" in existing:
            put_body["sha"] = existing["sha"]

        st_put, put_res = gh_api("PUT", f"/repos/{owner}/{repo}/contents/{rel_posix}", token, put_body)
        if st_put not in (200, 201):
            print(f"❌ 上傳 {rel_posix} 失敗（HTTP {st_put}）：{put_res.get('message', '')}")
            sys.exit(1)
        updated_count += 1
        print(f"   ✔ 已更新：{rel_posix}")

    # 若本次無檔案變更，才手動觸發一次雲端編譯（避免重複觸發）
    if updated_count == 0:
        gh_api(
            "POST",
            f"/repos/{owner}/{repo}/actions/workflows/daily_autopilot.yml/dispatches",
            token,
            {"ref": default_branch},
        )

    if quick_sync:
        print(f"✅ 已成功同步 {updated_count} 個檔案至 GitHub 並觸發自動編譯！")
        return

    ok, detail = wait_for_workflow_completion(owner, repo, token)
    owner_lower = owner.lower()
    live_root = (
        f"https://{owner_lower}.github.io"
        if repo.lower() == f"{owner_lower}.github.io"
        else f"https://{owner_lower}.github.io/{repo}"
    )

    if ok:
        print("\n" + "=" * 66)
        print("🎉 網站編譯與發布 100% 完成！正在自動為您打開瀏覽器！")
        print("=" * 66)
        print(f"   🏠 公開網站首頁：   {live_root}/")
        print(f"   📲 IG 傳送門網址： {live_root}/links/")
        webbrowser.open(f"{live_root}/")
        webbrowser.open(f"{live_root}/links/")
    else:
        print("\n⚠️ 雲端編譯回報訊息：", detail)
        print("請將上方這行訊息截圖貼給阿算助手，我立刻幫您排除！")


if __name__ == "__main__":
    main()
