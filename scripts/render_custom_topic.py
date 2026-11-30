"""即時時事／生活優惠／台股心態共鳴圖卡渲染器：將 data/live_trending_topic.json 渲染為 4 張 1080x1350 高清 PNG 圖卡與發佈計畫。"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import subprocess
import tempfile
from pathlib import Path

from scripts.auto_campaign_engine import determine_slot_action
from scripts.render_png_cards import PS_RENDER_SCRIPT

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
DIST_DIR = ROOT_DIR / "dist"


def render_live_topic(json_path: Path | None = None) -> dict:
    if json_path is None:
        json_path = DATA_DIR / "live_trending_topic.json"

    topic = json.loads(json_path.read_text(encoding="utf-8"))
    plan = determine_slot_action()

    out_dir = DIST_DIR / "current_slot_post"
    out_dir.mkdir(parents=True, exist_ok=True)

    spec = [{"pack_id": "active", "slides": topic["slides"]}]
    with tempfile.TemporaryDirectory(prefix="suansuan_live_") as tmp:
        spec_file = Path(tmp) / "spec.json"
        ps1_file = Path(tmp) / "render.ps1"
        spec_file.write_text(json.dumps(spec, ensure_ascii=False), encoding="utf-8")
        ps1_file.write_text("\ufeff" + PS_RENDER_SCRIPT, encoding="utf-8")
        subprocess.run(
            [
                "powershell", "-NoProfile", "-ExecutionPolicy", "Bypass",
                "-File", str(ps1_file),
                "-SpecPath", str(spec_file),
                "-OutRoot", str(out_dir),
            ],
            check=True,
            capture_output=True,
            timeout=30,
        )

    bundle = {
        **plan,
        "already_ran_slot": False,
        "topic_id": topic["topic_id"],
        "title": topic["title"],
        "keyword": topic.get("keyword", "補助"),
        "tool_url": topic.get("tool_url", "https://garylee888.github.io/suansuan-tw/updates/"),
        "ig_caption": topic["ig_caption"],
        "threads_text": topic["threads_text"],
        "png_dir": str((out_dir / "active").resolve()),
        "mode": "live_trending",
    }
    (out_dir / "slot_plan.json").write_text(
        json.dumps(bundle, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return bundle


def main() -> None:
    parser = argparse.ArgumentParser(description="將即時時事或生活優惠 JSON 渲染為 1080x1350 PNG 輪播圖卡")
    parser.add_argument("--json", type=str, default=None, help="指定主題 JSON 路徑")
    args = parser.parse_args()

    jpath = Path(args.json) if args.json else None
    res = render_live_topic(jpath)
    print(f"🔥 即時時事／生活優惠圖卡渲染完成：{res['title']} ({res['topic_id']}) → {res['png_dir']}")


if __name__ == "__main__":
    main()
