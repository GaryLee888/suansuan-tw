"""每日自動巡檢台灣政府公開 RSS 補助與勞動民生情報腳本（支援免費規則摘要與選配 Gemini API）。"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
UPDATES_PATH = DATA_DIR / "latest_updates.json"

RSS_SOURCES = [
    {
        "name": "行政院民生政策新聞",
        "url": "https://www.ey.gov.tw/RSS/ey_news.xml",
    },
    {
        "name": "勞動部最新新聞稿",
        "url": "https://www.mol.gov.tw/1607/1632/1633/LpsimplelistRss",
    },
]

CATEGORY_RULES = [
    {
        "keywords": ["租金", "租屋", "住宅補貼", "包租代管", "社宅"],
        "category": "租屋補助",
        "tool_url": "/tools/rent-subsidy/",
        "tool_name": "22 縣市租金補貼試算機",
        "manychat_keyword": "補助",
    },
    {
        "keywords": ["育兒", "托育", "育嬰", "生育", "少子女化", "公托", "保母"],
        "category": "育兒津貼",
        "tool_url": "/tools/childcare-calculator/",
        "tool_name": "育兒津貼與育嬰留停試算機",
        "manychat_keyword": "育兒",
    },
    {
        "keywords": ["房貸", "青安", "購屋", "貸款", "升息", "降息", "房屋稅"],
        "category": "房貸省息",
        "tool_url": "/tools/mortgage-calculator/",
        "tool_name": "房貸月付金與省息試算機",
        "manychat_keyword": "房貸",
    },
    {
        "keywords": ["最低工資", "基本工資", "勞保", "健保", "勞退", "薪資", "報稅", "所得稅", "補助", "津貼"],
        "category": "薪資勞健保",
        "tool_url": "/tools/salary-calculator/",
        "tool_name": "2026-2027 薪資實領精算機",
        "manychat_keyword": "薪水",
    },
]


def strip_html(raw: str) -> str:
    clean = re.sub(r"<[^>]+>", " ", raw or "")
    clean = re.sub(r"\s+", " ", clean).strip()
    return clean


def match_category(title: str, desc: str) -> dict[str, str] | None:
    combined = f"{title} {desc}"
    for rule in CATEGORY_RULES:
        if any(kw in combined for kw in rule["keywords"]):
            return rule
    return None


def summarize_with_gemini_or_fallback(title: str, raw_desc: str, tool_name: str) -> str:
    """若有設定免費額度 GEMINI_API_KEY 則自動改寫為阿算白話懶人包；未設定時使用零成本本地摘要。"""
    cleaned = strip_html(raw_desc)
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()

    if api_key:
        prompt = (
            "你是台灣家庭省錢精算師『阿算』，請用親切白話、不誇大的語氣，在 95 字以內摘要以下政府新訊對小家庭或上班族的重點，"
            f"最後順帶提醒可用站內「{tool_name}」試算：\n標題：{title}\n內容：{cleaned[:500]}"
        )
        endpoint = (
            "https://generativelanguage.googleapis.com/v1beta/models/"
            f"gemini-2.5-flash:generateContent?key={api_key}"
        )
        payload = json.dumps({"contents": [{"parts": [{"text": prompt}]}]}).encode("utf-8")
        req = urllib.request.Request(
            endpoint, data=payload, headers={"Content-Type": "application/json"}, method="POST"
        )
        try:
            with urllib.request.urlopen(req, timeout=12) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                text = (
                    data.get("candidates", [{}])[0]
                    .get("content", {})
                    .get("parts", [{}])[0]
                    .get("text", "")
                    .strip()
                )
                if text:
                    return text
        except (urllib.error.URLError, TimeoutError, KeyError, ValueError):
            pass

    snippet = cleaned[:110] + ("..." if len(cleaned) > 110 else "")
    if not snippet:
        snippet = f"官方發布最新「{title}」相關規定與時程。"
    return f"阿算快訊整理：{snippet} 想知道新制對你家每月預算差多少？可直接打開【{tool_name}】一鍵試算！"


def parse_rss_xml(xml_bytes: bytes, source_name: str) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    try:
        root = ET.fromstring(xml_bytes)
    except ET.ParseError:
        return results

    for item in root.findall(".//item"):
        title = (item.findtext("title") or "").strip()
        link = (item.findtext("link") or "").strip()
        desc = (item.findtext("description") or "").strip()
        pub_date = (item.findtext("pubDate") or "").strip()

        matched = match_category(title, desc)
        if not title or not matched:
            continue

        uid = "gov-" + hashlib.md5(f"{title}:{link}".encode("utf-8")).hexdigest()[:10]
        date_str = dt.date.today().isoformat()
        date_match = re.search(r"(202\d[-/]\d{1,2}[-/]\d{1,2})", pub_date)
        if date_match:
            date_str = date_match.group(1).replace("/", "-")

        results.append(
            {
                "id": uid,
                "date": date_str,
                "category": matched["category"],
                "title": title,
                "summary": summarize_with_gemini_or_fallback(title, desc, matched["tool_name"]),
                "related_tool_url": matched["tool_url"],
                "related_tool_name": matched["tool_name"],
                "manychat_keyword": matched["manychat_keyword"],
                "source_name": source_name,
                "source_url": link or "https://www.ey.gov.tw/",
            }
        )
    return results


def fetch_latest_updates(dry_run: bool = False, max_items: int = 12) -> dict[str, Any]:
    existing_data: dict[str, Any] = {"items": []}
    if UPDATES_PATH.exists():
        existing_data = json.loads(UPDATES_PATH.read_text(encoding="utf-8"))

    existing_items: list[dict[str, Any]] = existing_data.get("items", [])
    existing_ids = {item["id"] for item in existing_items}
    newly_added: list[dict[str, Any]] = []

    if not dry_run:
        for src in RSS_SOURCES:
            req = urllib.request.Request(
                src["url"],
                headers={"User-Agent": "SuanSuanFamilyBot/1.0 (+https://suansuan-tw.pages.dev)"},
            )
            try:
                with urllib.request.urlopen(req, timeout=10) as resp:
                    xml_bytes = resp.read()
                parsed = parse_rss_xml(xml_bytes, src["name"])
                for entry in parsed:
                    if entry["id"] not in existing_ids:
                        newly_added.append(entry)
                        existing_ids.add(entry["id"])
            except (urllib.error.URLError, TimeoutError, OSError) as exc:
                print(f"⚠️ 略過暫時無法連線之來源 {src['name']}: {exc}")

    merged = (newly_added + existing_items)[:max_items]
    output = {
        "last_fetched": dt.datetime.now(dt.timezone(dt.timedelta(hours=8))).isoformat(timespec="seconds"),
        "newly_added_count": len(newly_added),
        "items": merged,
    }

    if not dry_run:
        UPDATES_PATH.write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8")

    return output


def main() -> None:
    parser = argparse.ArgumentParser(description="抓取台灣政府最新家庭補助與勞健保 RSS 情報")
    parser.add_argument("--dry-run", action="store_true", help="測試解析流程但不覆寫檔案或發出外部請求")
    args = parser.parse_args()

    res = fetch_latest_updates(dry_run=args.dry_run)
    print(
        f"✅ 情報巡檢完成（dry_run={args.dry_run}）：目前共保留 {len(res['items'])} 則情報，"
        f"本次新增 {res['newly_added_count']} 則。"
    )


if __name__ == "__main__":
    main()
