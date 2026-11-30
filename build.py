"""《算算日子 SuanSuan》全站靜態生成器與本地預覽伺服器。

用法：
  python build.py                # 一鍵編譯全站 140+ 靜態頁面至 dist/
  python build.py --serve        # 編譯並啟動 http://127.0.0.1:8080 本地預覽伺服器
"""

from __future__ import annotations

import argparse
import datetime as dt
import functools
import http.server
import json
import os
import shutil
import socketserver
from pathlib import Path
from typing import Any

from src.calculators import load_rules
from src.pseo_generator import build_all_pseo_pages
from src.site_urls import resolve_site_urls
from src.templates import SiteRenderer, esc

ROOT_DIR = Path(__file__).resolve().parent
DATA_DIR = ROOT_DIR / "data"
ASSETS_DIR = ROOT_DIR / "src" / "assets"
DIST_DIR = ROOT_DIR / "dist"


def load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def write_page(dist_dir: Path, url_path: str, content: str) -> Path:
    clean = url_path.strip("/")
    if not clean:
        out_path = dist_dir / "index.html"
    elif clean.endswith((".html", ".xml", ".txt")):
        out_path = dist_dir / clean
    else:
        out_path = dist_dir / clean / "index.html"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(content, encoding="utf-8")
    return out_path


def build_sitemap(renderer: SiteRenderer, all_paths: list[str], today: str) -> str:
    urls_xml = []
    for p in sorted(set(all_paths)):
        priority = "1.0" if p == "/" else ("0.9" if p.startswith("/tools/") or p == "/links/" else "0.7")
        urls_xml.append(
            f"  <url>\n"
            f"    <loc>{esc(renderer.full_url(p))}</loc>\n"
            f"    <lastmod>{today}</lastmod>\n"
            f"    <changefreq>weekly</changefreq>\n"
            f"    <priority>{priority}</priority>\n"
            f"  </url>"
        )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(urls_xml)
        + "\n</urlset>\n"
    )


def build_rss(renderer: SiteRenderer, updates: list[dict[str, Any]]) -> str:
    site_name = renderer.persona_cfg["site_name"]
    items_xml = []
    for u in updates:
        link = renderer.full_url(u["related_tool_url"])
        items_xml.append(
            f"    <item>\n"
            f"      <title>{esc(u['title'])}</title>\n"
            f"      <link>{esc(link)}</link>\n"
            f"      <guid isPermaLink=\"false\">{esc(u['id'])}</guid>\n"
            f"      <pubDate>{esc(u['date'])}</pubDate>\n"
            f"      <description>{esc(u['summary'])}</description>\n"
            f"    </item>"
        )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<rss version="2.0">\n'
        "  <channel>\n"
        f"    <title>{esc(site_name)}｜最新補助與省錢情報</title>\n"
        f"    <link>{esc(renderer.full_url('/'))}</link>\n"
        f"    <description>{esc(renderer.persona_cfg['site_subtitle'])}</description>\n"
        "    <language>zh-Hant-TW</language>\n"
        + "\n".join(items_xml)
        + "\n  </channel>\n</rss>\n"
    )


def build_site(dist_dir: Path = DIST_DIR, base_path: str | None = None) -> dict[str, Any]:
    persona_cfg = load_json(DATA_DIR / "persona_config.json")
    monetization_cfg = load_json(DATA_DIR / "monetization.json")
    rules_cfg = load_rules()
    updates_data = load_json(DATA_DIR / "latest_updates.json")
    updates = updates_data.get("items", [])

    origin_url, resolved_bp, _ = resolve_site_urls(persona_cfg, explicit_base_path=base_path)
    persona_cfg = {**persona_cfg, "base_url": origin_url}

    renderer = SiteRenderer(
        persona_cfg=persona_cfg,
        monetization_cfg=monetization_cfg,
        rules_cfg=rules_cfg,
        base_path=resolved_bp,
    )

    # 保留已生成的 ig_cards 與 social_drafts，其餘乾淨重編譯
    dist_dir.mkdir(parents=True, exist_ok=True)
    assets_out = dist_dir / "assets"
    if assets_out.exists():
        shutil.rmtree(assets_out)
    shutil.copytree(ASSETS_DIR, assets_out)

    # 若尚未生成 IG 圖卡，若存在生成腳本則自動呼叫一次確保 /ig-studio/ 完整呈現
    ig_manifest_path = dist_dir / "ig_cards" / "manifest.json"
    if not ig_manifest_path.exists():
        try:
            from scripts.generate_ig_cards import generate_all_ig_packs

            generate_all_ig_packs(dist_dir=dist_dir)
        except ImportError:
            pass

    card_packs = []
    if ig_manifest_path.exists():
        card_packs = load_json(ig_manifest_path).get("packs", [])

    pseo_pages = build_all_pseo_pages(rules_cfg)
    sitemap_paths: list[str] = []

    # 1. 首頁
    write_page(dist_dir, "/", renderer.render_home_page(updates, pseo_pages))
    sitemap_paths.append("/")

    # 2. 四大核心計算機總頁
    for tool_key in ("salary", "rent", "childcare", "mortgage"):
        t_path, t_html = renderer.render_hub_tool_page(tool_key, pseo_pages)
        write_page(dist_dir, t_path, t_html)
        sitemap_paths.append(t_path)

    # 3. 135+ 頁長尾關鍵字 pSEO 專頁
    pseo_count = 0
    for cluster_pages in pseo_pages.values():
        for p in cluster_pages:
            write_page(dist_dir, p["url"], renderer.render_pseo_page(p))
            sitemap_paths.append(p["url"])
            pseo_count += 1

    # 4. 站內精選排行榜與懶人包專頁 (/guides/...)
    for guide in monetization_cfg.get("guides", {}).values():
        write_page(dist_dir, guide["path"], renderer.render_guide_page(guide))
        sitemap_paths.append(guide["path"])

    # 5. 最新情報、全站總目錄、IG Bio 傳送門頁、IG 圖卡工作台、404
    write_page(dist_dir, "/updates/", renderer.render_updates_page(updates))
    sitemap_paths.append("/updates/")

    write_page(dist_dir, "/directory/", renderer.render_directory_page(pseo_pages))
    sitemap_paths.append("/directory/")

    write_page(dist_dir, "/links/", renderer.render_bio_links_page())
    sitemap_paths.append("/links/")

    write_page(dist_dir, "/ig-studio/", renderer.render_ig_studio_page(card_packs))
    write_page(dist_dir, "/404.html", renderer.render_404_page())

    # 5. Sitemap, RSS, Robots.txt
    today = dt.date.today().isoformat()
    write_page(dist_dir, "/sitemap.xml", build_sitemap(renderer, sitemap_paths, today))
    write_page(dist_dir, "/rss.xml", build_rss(renderer, updates))
    robots_txt = (
        "User-agent: *\n"
        "Allow: /\n"
        "Disallow: /ig-studio/\n\n"
        f"Sitemap: {renderer.full_url('/sitemap.xml')}\n"
    )
    write_page(dist_dir, "/robots.txt", robots_txt)

    return {
        "total_html_pages": len(sitemap_paths) + 2,
        "pseo_pages": pseo_count,
        "sitemap_urls": len(sitemap_paths),
        "dist_dir": str(dist_dir),
    }


def serve_dist(dist_dir: Path, port: int = 8080) -> None:
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(dist_dir))
    with socketserver.TCPServer(("127.0.0.1", port), handler) as httpd:
        print(f"🚀 《算算日子 SuanSuan》本地預覽已啟動：http://127.0.0.1:{port}/")
        print(f"   👉 IG Bio 傳送門頁：http://127.0.0.1:{port}/links/")
        print(f"   👉 IG 圖卡工作台：  http://127.0.0.1:{port}/ig-studio/")
        print("   （按 Ctrl+C 停止預覽伺服器）")
        httpd.serve_forever()


def main() -> None:
    parser = argparse.ArgumentParser(description="編譯《算算日子 SuanSuan》全站靜態資產")
    parser.add_argument("--serve", action="store_true", help="編譯完成後啟動本地預覽伺服器")
    parser.add_argument("--port", type=int, default=8080, help="本地預覽連接埠（預設 8080）")
    parser.add_argument("--base-path", type=str, default=None, help="子路徑前綴（如 /suansuan）")
    args = parser.parse_args()

    stats = build_site(DIST_DIR, base_path=args.base_path)
    print(
        f"✅ 全站編譯完成！共輸出 {stats['total_html_pages']} 個靜態頁面 "
        f"（含 {stats['pseo_pages']} 個 pSEO 長尾關鍵字專頁）→ {stats['dist_dir']}"
    )
    if args.serve:
        serve_dist(DIST_DIR, port=args.port)


if __name__ == "__main__":
    main()
