"""自動偵測網站公開網址與子路徑（支援本機預覽、GitHub Pages 自動子路徑與未來獨立網域）。"""

from __future__ import annotations

import os
from typing import Any

DEFAULT_PLACEHOLDER_URL = "https://suansuan-tw.pages.dev"


def resolve_site_urls(persona_cfg: dict[str, Any], explicit_base_path: str | None = None) -> tuple[str, str, str]:
    """回傳 (origin_url, base_path, full_site_root)。

    例如在 GitHub Actions 部署至 `alice/suansuan-tw` 時，自動回傳：
      ('https://alice.github.io', '/suansuan-tw', 'https://alice.github.io/suansuan-tw')
    無須使用者手動改設定檔，全站 CSS/JS/連結與 IG 圖卡 PNG 網址即自動對齊！
    """
    cfg_url = (persona_cfg.get("base_url") or DEFAULT_PLACEHOLDER_URL).rstrip("/")
    gh_repo = os.environ.get("GITHUB_REPOSITORY", "").strip()

    if explicit_base_path is not None:
        bp = explicit_base_path.rstrip("/")
        if bp and not bp.startswith("/"):
            bp = "/" + bp
        return cfg_url, bp, f"{cfg_url}{bp}"

    env_bp = os.environ.get("SITE_BASE_PATH")
    if env_bp is not None and env_bp.strip() != "":
        bp = env_bp.strip().rstrip("/")
        if bp and not bp.startswith("/"):
            bp = "/" + bp
        return cfg_url, bp, f"{cfg_url}{bp}"

    # 若在 GitHub Actions 中執行，且尚未綁定自訂獨立網域，自動對齊 GitHub Pages 網址
    if gh_repo and "/" in gh_repo and cfg_url == DEFAULT_PLACEHOLDER_URL:
        owner, repo = gh_repo.split("/", 1)
        owner_lower = owner.lower()
        origin = f"https://{owner_lower}.github.io"
        if repo.lower() == f"{owner_lower}.github.io":
            return origin, "", origin
        bp = f"/{repo}"
        return origin, bp, f"{origin}{bp}"

    return cfg_url, "", cfg_url
