"""全自動多平台排程發文引擎（支援 IG 多圖輪播 Carousel API、Threads API、Telegram Bot API 與長青題庫自動輪播）。"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

from src.site_urls import resolve_site_urls

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
DIST_DIR = ROOT_DIR / "dist"
HISTORY_PATH = DATA_DIR / "published_history.json"


def load_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def _post_form(url: str, params: dict[str, Any], timeout: int = 20) -> dict[str, Any]:
    payload = urllib.parse.urlencode(params).encode("utf-8")
    req = urllib.request.Request(url, data=payload, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def build_channel_drafts(
    persona_cfg: dict[str, Any],
    monetization_cfg: dict[str, Any],
    latest_item: dict[str, Any],
) -> dict[str, str]:
    _, _, base_url = resolve_site_urls(persona_cfg)
    tool_url = f"{base_url}{latest_item['related_tool_url']}"
    bio_url = f"{base_url}/links/"
    kw = latest_item["manychat_keyword"]
    ig_handle = persona_cfg["social_accounts"]["instagram_handle"]

    cat_map = {"薪水": "salary", "補助": "rent", "育兒": "childcare", "房貸": "mortgage"}
    offer_cat = cat_map.get(kw, "salary")
    offers = monetization_cfg.get("offers", {}).get(offer_cat, [])
    top_offer = offers[0] if offers else None
    offer_url = (
        f"{base_url}{top_offer['url']}"
        if top_offer and top_offer.get("is_internal")
        else (top_offer["url"] if top_offer else bio_url)
    )
    offer_line = (
        f"\n💡 順手省錢攻略：{top_offer['title']}\n👉 {offer_url}"
        if top_offer
        else ""
    )

    telegram_html = (
        f"🧮 <b>【算算日子｜阿算省錢快訊】</b> ({latest_item['date']})\n\n"
        f"📌 <b>{latest_item['title']}</b>\n\n"
        f"{latest_item['summary']}\n\n"
        f"👉 <a href=\"{tool_url}\">點此打開【{latest_item['related_tool_name']}】一鍵試算</a>"
        f"{offer_line}\n\n"
        f"<i>（本站含部分聯盟推廣連結，不影響您的申辦權益）</i>"
    )

    threads_text = (
        f"阿算幫大家把這筆家庭帳算清楚了👇\n\n"
        f"【{latest_item['title']}】\n"
        f"{latest_item['summary']}\n\n"
        f"不用自己查表格按計算機，點下面網頁拉動滑桿 5 秒鐘直接看結果：\n"
        f"🔗 {tool_url}\n\n"
        f"覺得實用記得先按愛心存起來，傳給另一半一起算！"
    )

    ig_caption = (
        f"📢 小家庭省錢快訊：{latest_item['title']}\n\n"
        f"{latest_item['summary']}\n\n"
        f"與其看長篇公文看到頭痛，阿算已經幫大家把公式寫成免費互動工具了！\n\n"
        f"👇 在底下留言【{kw}】兩個字，機器人會 1 秒自動私訊把「{latest_item['related_tool_name']}＋省錢排行榜」傳給你！\n"
        f"（或直接點 {ig_handle} 個人檔案傳送門：{bio_url} ）\n\n"
        f"#算算日子 #{latest_item['category']} #家庭理財 #台灣補助 #省錢攻略 #小資族 #雙薪家庭"
    )

    reels_script = (
        f"🎬 【30 秒免露臉 IG Reels / Shorts 字卡腳本】\n"
        f"[00:00 - 00:04] 字幕：「先別滑走！這筆錢沒算到，今年可能少領好幾萬！」\n"
        f"[00:04 - 00:18] 重點：「{latest_item['title']} — {latest_item['summary']}」\n"
        f"[00:18 - 00:28] 結尾：「在底下留言『{kw}』兩個字，阿算自動私訊免費計算機給你！」\n"
    )

    manychat_dm = (
        f"嗨！我是阿算 🧮 這是你剛才索取的免費工具：\n\n"
        f"✅ 【{latest_item['related_tool_name']}】\n"
        f"👉 {tool_url}\n"
        f"{offer_line}\n\n"
        f"隨時在對話框輸入【薪水】【補助】【育兒】或【房貸】，我都會自動傳對應的計算機給你喔！"
    )

    return {
        "telegram_html": telegram_html,
        "threads_text": threads_text,
        "ig_caption": ig_caption,
        "reels_script": reels_script,
        "manychat_dm": manychat_dm,
    }


def send_telegram_message(bot_token: str, chat_id: str, html_text: str) -> bool:
    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    try:
        res = _post_form(
            url,
            {
                "chat_id": chat_id,
                "text": html_text,
                "parse_mode": "HTML",
                "disable_web_page_preview": "false",
            },
        )
        return bool(res.get("ok"))
    except (urllib.error.URLError, TimeoutError, ValueError) as exc:
        print(f"⚠️ Telegram 自動發送失敗：{exc}")
        return False


def publish_instagram_carousel_or_single(
    ig_user_id: str,
    access_token: str,
    image_urls: list[str],
    caption: str,
) -> bool:
    """透過 Meta Instagram Graph API 全自動發布多圖輪播貼文（Carousel）或單圖貼文。"""
    if not image_urls:
        return False
    base = f"https://graph.facebook.com/v21.0/{ig_user_id}"
    try:
        if len(image_urls) == 1:
            c1 = _post_form(
                f"{base}/media",
                {"image_url": image_urls[0], "caption": caption, "access_token": access_token},
            )
            creation_id = c1.get("id")
        else:
            child_ids: list[str] = []
            for img_url in image_urls[:10]:
                child = _post_form(
                    f"{base}/media",
                    {
                        "image_url": img_url,
                        "is_carousel_item": "true",
                        "access_token": access_token,
                    },
                )
                if child.get("id"):
                    child_ids.append(child["id"])
            if not child_ids:
                return False
            parent = _post_form(
                f"{base}/media",
                {
                    "media_type": "CAROUSEL",
                    "children": ",".join(child_ids),
                    "caption": caption,
                    "access_token": access_token,
                },
            )
            creation_id = parent.get("id")

        if not creation_id:
            return False

        # 等待 Meta 處理影像容器後正式發布
        time.sleep(3)
        pub = _post_form(
            f"{base}/media_publish",
            {"creation_id": creation_id, "access_token": access_token},
        )
        return bool(pub.get("id"))
    except (urllib.error.URLError, TimeoutError, ValueError) as exc:
        print(f"⚠️ Instagram Graph API 自動發文失敗：{exc}")
        return False


def publish_threads_post(threads_user_id: str, threads_access_token: str, text: str) -> bool:
    """透過 Meta 官方 Threads API 全自動發布引流貼文。"""
    base = f"https://graph.threads.net/v1.0/{threads_user_id}"
    try:
        container = _post_form(
            f"{base}/threads",
            {"media_type": "TEXT", "text": text[:490], "access_token": threads_access_token},
        )
        cid = container.get("id")
        if not cid:
            return False
        time.sleep(2)
        pub = _post_form(
            f"{base}/threads_publish",
            {"creation_id": cid, "access_token": threads_access_token},
        )
        return bool(pub.get("id"))
    except (urllib.error.URLError, TimeoutError, ValueError) as exc:
        print(f"⚠️ Threads API 自動發文失敗：{exc}")
        return False


def publish_facebook_page_post(
    fb_page_id: str,
    fb_page_access_token: str,
    message: str,
    link_url: str = "",
    image_url: str = "",
) -> bool:
    """透過 Meta Facebook Page Graph API 全自動發布粉專圖文／導購連結貼文。"""
    base = f"https://graph.facebook.com/v21.0/{fb_page_id}"
    try:
        if image_url:
            res = _post_form(
                f"{base}/photos",
                {
                    "url": image_url,
                    "caption": message,
                    "access_token": fb_page_access_token,
                },
            )
            return bool(res.get("id") or res.get("post_id"))
        params: dict[str, Any] = {"message": message, "access_token": fb_page_access_token}
        if link_url:
            params["link"] = link_url
        res = _post_form(f"{base}/feed", params)
        return bool(res.get("id"))
    except (urllib.error.URLError, TimeoutError, ValueError) as exc:
        print(f"⚠️ Facebook 粉專自動發文失敗：{exc}")
        return False


def select_pack_for_today(manifest: dict[str, Any]) -> dict[str, Any] | None:
    packs = manifest.get("packs", [])
    if not packs:
        return None
    day_index = dt.date.today().toordinal() % len(packs)
    return packs[day_index]


def run_broadcast(dry_run: bool = False, dist_dir: Path = DIST_DIR) -> dict[str, Any]:
    persona_cfg = load_json(DATA_DIR / "persona_config.json")
    monetization_cfg = load_json(DATA_DIR / "monetization.json")
    updates_cfg = load_json(DATA_DIR / "latest_updates.json")
    items = updates_cfg.get("items", [])
    if not items:
        raise RuntimeError("latest_updates.json 無可用情報項目")

    # 依日期輪播情報與長青圖卡包，確保每天／每週自動發文內容不重複
    day_idx = dt.date.today().toordinal()
    selected_item = items[day_idx % len(items)]
    drafts = build_channel_drafts(persona_cfg, monetization_cfg, selected_item)

    ig_manifest = load_json(dist_dir / "ig_cards" / "manifest.json")
    selected_pack = select_pack_for_today(ig_manifest)

    drafts_dir = dist_dir / "social_drafts"
    drafts_dir.mkdir(parents=True, exist_ok=True)
    today = dt.date.today().isoformat()

    summary_md = (
        f"# 《算算日子 SuanSuan》每日全自動排程文案包 ({today})\n\n"
        f"## 1. Instagram 自動輪播文案\n```text\n{drafts['ig_caption']}\n```\n\n"
        f"## 2. 留言關鍵字「{selected_item['manychat_keyword']}」自動私訊回覆模版\n```text\n{drafts['manychat_dm']}\n```\n\n"
        f"## 3. IG Reels / Shorts 30 秒腳本\n```text\n{drafts['reels_script']}\n```\n\n"
        f"## 4. Threads 自動發布短文\n```text\n{drafts['threads_text']}\n```\n\n"
        f"## 5. Telegram 頻道自動推播訊息\n```html\n{drafts['telegram_html']}\n```\n"
    )
    out_file = drafts_dir / "latest.md"
    out_file.write_text(summary_md, encoding="utf-8")

    tg_sent = False
    ig_sent = False
    threads_sent = False
    fb_sent = False

    if not dry_run:
        tg_token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
        tg_chat = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
        if tg_token and tg_chat:
            tg_sent = send_telegram_message(tg_token, tg_chat, drafts["telegram_html"])

        ig_token = os.environ.get("IG_ACCESS_TOKEN", "").strip()
        ig_uid = os.environ.get("IG_USER_ID", "").strip()
        _, _, base_url = resolve_site_urls(persona_cfg)
        png_urls: list[str] = []
        if selected_pack:
            png_urls = [
                f"{base_url}{s['web_path'].replace('.svg', '.png')}"
                for s in selected_pack["slides"]
            ]
        if ig_token and ig_uid and png_urls:
            ig_sent = publish_instagram_carousel_or_single(
                ig_uid, ig_token, png_urls, selected_pack["caption"]
            )

        fb_page_id = os.environ.get("FB_PAGE_ID", "").strip()
        fb_page_token = os.environ.get("FB_PAGE_ACCESS_TOKEN", "").strip()
        if fb_page_id and fb_page_token:
            cover_png = png_urls[0] if png_urls else ""
            tool_link = f"{base_url}{selected_item['related_tool_url']}"
            fb_sent = publish_facebook_page_post(
                fb_page_id,
                fb_page_token,
                f"{drafts['threads_text']}\n\n👉 全站免費工具傳送門：{base_url}/links/",
                link_url=tool_link,
                image_url=cover_png,
            )

        th_token = os.environ.get("THREADS_ACCESS_TOKEN", "").strip()
        th_uid = os.environ.get("THREADS_USER_ID", "").strip()
        if th_token and th_uid:
            threads_sent = publish_threads_post(th_uid, th_token, drafts["threads_text"])

    return {
        "draft_file": str(out_file),
        "telegram_sent": tg_sent,
        "instagram_sent": ig_sent,
        "facebook_sent": fb_sent,
        "threads_sent": threads_sent,
        "keyword": selected_item["manychat_keyword"],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="全自動發文至 IG / Threads / Telegram")
    parser.add_argument("--dry-run", action="store_true", help="僅產出本地文案檔案，不呼叫外部社群 API")
    args = parser.parse_args()

    res = run_broadcast(dry_run=args.dry_run)
    print(
        f"✅ 全自動推播引擎執行完畢！\n"
        f"   📄 備份文案：{res['draft_file']}\n"
        f"   📸 IG 輪播已發：{res['instagram_sent']}｜💬 Threads 已發：{res['threads_sent']}｜✈️ TG 已發：{res['telegram_sent']}"
    )


if __name__ == "__main__":
    main()
