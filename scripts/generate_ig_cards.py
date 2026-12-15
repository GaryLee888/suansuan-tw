"""《算算日子 SuanSuan》Instagram 1080x1350 (4:5 滿版比例) 多頁輪播知識圖卡自動生成器。"""

from __future__ import annotations

import html
import json
import textwrap
from pathlib import Path
from typing import Any

from src.calculators import calculate_mortgage, calculate_rent_subsidy, calculate_salary, load_rules
from src.site_urls import resolve_site_urls

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
DIST_DIR = ROOT_DIR / "dist"


def esc(text: Any) -> str:
    return html.escape(str(text), quote=True)


def fmt_nt(val: int | float) -> str:
    return f"{int(round(val)):,}"


def wrap_lines(text: str, width: int = 16, max_lines: int = 4) -> list[str]:
    lines: list[str] = []
    for paragraph in text.split("\n"):
        wrapped = textwrap.wrap(paragraph, width=width) or [""]
        lines.extend(wrapped)
    return lines[:max_lines]


def render_cover_svg(tag: str, big_title: str, subtitle: str, handle: str = "@suansuan.tw") -> str:
    title_lines = wrap_lines(big_title, width=11, max_lines=3)
    sub_lines = wrap_lines(subtitle, width=20, max_lines=3)

    title_svg = "".join(
        f'<text x="90" y="{450 + i * 110}" font-size="82" font-weight="900" fill="#FFFFFF">{esc(line)}</text>'
        for i, line in enumerate(title_lines)
    )
    sub_y_start = 450 + len(title_lines) * 110 + 45
    sub_svg = "".join(
        f'<text x="90" y="{sub_y_start + i * 58}" font-size="40" font-weight="600" fill="#FDE68A">{esc(line)}</text>'
        for i, line in enumerate(sub_lines)
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1350" width="1080" height="1350">
  <defs>
    <linearGradient id="bgGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#114634"/>
      <stop offset="100%" stop-color="#1B6B50"/>
    </linearGradient>
  </defs>
  <rect width="1080" height="1350" fill="url(#bgGrad)"/>
  <circle cx="960" cy="180" r="240" fill="#FFFFFF" fill-opacity="0.05"/>
  <circle cx="120" cy="1220" r="280" fill="#FDE68A" fill-opacity="0.06"/>
  <rect x="60" y="60" width="960" height="1230" rx="36" fill="none" stroke="#FFFFFF" stroke-opacity="0.22" stroke-width="3"/>
  <rect x="90" y="130" width="440" height="68" rx="34" fill="#FEF3C7"/>
  <text x="310" y="177" text-anchor="middle" font-family="Noto Sans TC, Microsoft JhengHei, sans-serif" font-size="32" font-weight="800" fill="#92400E">{esc(tag)}</text>
  <g font-family="Noto Sans TC, Microsoft JhengHei, sans-serif">
    {title_svg}
    {sub_svg}
  </g>
  <rect x="90" y="1090" width="900" height="120" rx="24" fill="#FFFFFF" fill-opacity="0.13"/>
  <text x="130" y="1163" font-family="Noto Sans TC, Microsoft JhengHei, sans-serif" font-size="36" font-weight="800" fill="#FFFFFF">🧮 算算日子 SuanSuan｜阿算精算室</text>
  <text x="950" y="1163" text-anchor="end" font-family="Noto Sans TC, Microsoft JhengHei, sans-serif" font-size="32" font-weight="700" fill="#FDE68A">往左滑看實算 👉</text>
</svg>"""


def render_table_svg(header: str, col_headers: list[str], rows: list[list[str]], footer_note: str) -> str:
    col_x = [105, 410, 720]
    head_cells = "".join(
        f'<text x="{col_x[i]}" y="345" font-size="32" font-weight="800" fill="#114634">{esc(h)}</text>'
        for i, h in enumerate(col_headers[:3])
    )
    row_elems = []
    for r_idx, row in enumerate(rows[:6]):
        y_top = 385 + r_idx * 120
        bg = "#F3FAF7" if r_idx % 2 == 0 else "#FFFFFF"
        row_elems.append(f'<rect x="80" y="{y_top}" width="920" height="108" rx="16" fill="{bg}" stroke="#E5E0D8" stroke-width="2"/>')
        for c_idx, cell in enumerate(row[:3]):
            color = "#1B6B50" if c_idx == 2 else "#1F2937"
            weight = "900" if c_idx == 2 else "700"
            row_elems.append(
                f'<text x="{col_x[c_idx]}" y="{y_top + 66}" font-size="33" font-weight="{weight}" fill="{color}">{esc(cell)}</text>'
            )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1350" width="1080" height="1350">
  <rect width="1080" height="1350" fill="#FAF8F5"/>
  <rect x="50" y="50" width="980" height="1250" rx="34" fill="#FFFFFF" stroke="#E5E0D8" stroke-width="3"/>
  <g font-family="Noto Sans TC, Microsoft JhengHei, sans-serif">
    <text x="90" y="150" font-size="30" font-weight="800" fill="#D97706">📊 阿算幫你算好直接對照（先按右下角收藏！）</text>
    <text x="90" y="230" font-size="50" font-weight="900" fill="#114634">{esc(header)}</text>
    <rect x="80" y="285" width="920" height="85" rx="16" fill="#E6F4EE"/>
    {head_cells}
    {''.join(row_elems)}
    <rect x="80" y="1135" width="920" height="110" rx="18" fill="#FEF3C7"/>
    <text x="115" y="1202" font-size="31" font-weight="700" fill="#92400E">💡 {esc(footer_note)}</text>
  </g>
</svg>"""


def render_tips_svg(title: str, bullets: list[tuple[str, str]]) -> str:
    cards = []
    for idx, (b_head, b_desc) in enumerate(bullets[:3]):
        y = 260 + idx * 305
        desc_lines = wrap_lines(b_desc, width=22, max_lines=3)
        desc_svg = "".join(
            f'<text x="130" y="{y + 135 + j * 48}" font-size="32" font-weight="600" fill="#4B5563">{esc(dl)}</text>'
            for j, dl in enumerate(desc_lines)
        )
        cards.append(f"""
    <rect x="85" y="{y}" width="910" height="270" rx="24" fill="#FFFFFF" stroke="#C6E6D8" stroke-width="3"/>
    <circle cx="145" cy="{y + 68}" r="30" fill="#1B6B50"/>
    <text x="145" y="{y + 80}" text-anchor="middle" font-size="32" font-weight="900" fill="#FFFFFF">{idx + 1}</text>
    <text x="195" y="{y + 80}" font-size="40" font-weight="900" fill="#114634">{esc(b_head)}</text>
    {desc_svg}""")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1350" width="1080" height="1350">
  <rect width="1080" height="1350" fill="#FAF8F5"/>
  <g font-family="Noto Sans TC, Microsoft JhengHei, sans-serif">
    <text x="90" y="135" font-size="32" font-weight="800" fill="#1B6B50">🧮 阿算實戰省錢筆記</text>
    <text x="90" y="210" font-size="52" font-weight="900" fill="#114634">{esc(title)}</text>
    {''.join(cards)}
    <text x="540" y="1245" text-anchor="middle" font-size="32" font-weight="800" fill="#1B6B50">算算日子 SuanSuan｜把每分辛苦錢留在自己家</text>
  </g>
</svg>"""


def render_cta_svg(keyword: str, tool_title: str, bonus_line: str, handle: str = "@suansuan.tw") -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1350" width="1080" height="1350">
  <rect width="1080" height="1350" fill="#114634"/>
  <rect x="70" y="70" width="940" height="1210" rx="38" fill="#1B6B50" stroke="#FDE68A" stroke-opacity="0.4" stroke-width="3"/>
  <g font-family="Noto Sans TC, Microsoft JhengHei, sans-serif" text-anchor="middle">
    <text x="540" y="220" font-size="42" font-weight="800" fill="#FDE68A">🎁 免翻表格！阿算把計算機寫好了</text>
    <text x="540" y="330" font-size="56" font-weight="900" fill="#FFFFFF">想直接輸入你家的數字</text>
    <text x="540" y="410" font-size="56" font-weight="900" fill="#FFFFFF">1 秒算出精準金額嗎？</text>
    <rect x="150" y="490" width="780" height="250" rx="32" fill="#FEF3C7"/>
    <text x="540" y="575" font-size="38" font-weight="800" fill="#92400E">👇 在底下留言這 2 個字 👇</text>
    <text x="540" y="690" font-size="96" font-weight="900" fill="#114634">【 {esc(keyword)} 】</text>
    <text x="540" y="835" font-size="38" font-weight="700" fill="#FFFFFF">系統會立刻自動私訊傳給你：</text>
    <text x="540" y="910" font-size="40" font-weight="900" fill="#A7F3D0">✅ {esc(tool_title)}</text>
    <text x="540" y="980" font-size="36" font-weight="800" fill="#FDE68A">✨ 加碼附贈：{esc(bonus_line)}</text>
    <rect x="180" y="1065" width="720" height="110" rx="55" fill="#FFFFFF"/>
    <text x="540" y="1134" font-size="36" font-weight="900" fill="#114634">追蹤 {esc(handle)} 不漏接每筆家庭補助</text>
  </g>
</svg>"""


def generate_all_ig_packs(dist_dir: Path = DIST_DIR) -> dict[str, Any]:
    rules = load_rules()
    persona_cfg = json.loads((DATA_DIR / "persona_config.json").read_text(encoding="utf-8"))
    updates_cfg = json.loads((DATA_DIR / "latest_updates.json").read_text(encoding="utf-8"))
    handle = persona_cfg["social_accounts"]["instagram_handle"]
    _, _, base_url = resolve_site_urls(persona_cfg)

    out_root = dist_dir / "ig_cards"
    out_root.mkdir(parents=True, exist_ok=True)

    # Pack 1: 薪資實領對照
    sal_rows = []
    for s in (30900, 36000, 42000, 50000, 60000, 75000):
        r = calculate_salary(s, year="2026", rules=rules)
        sal_rows.append([f"NT$ {fmt_nt(s)}", f"-${fmt_nt(r['total_deduction'])}", f"NT$ {fmt_nt(r['net_take_home'])}"])

    # Pack 2: 六都租金補貼新婚育兒加碼
    rent_rows = []
    for slug in ("taipei", "new-taipei", "taoyuan", "taichung", "tainan", "kaohsiung"):
        r_wed = calculate_rent_subsidy(slug, household_members=2, household_monthly_income=70000, status_key="newlywed_2yr", actual_rent=20000, rules=rules)
        r_kid = calculate_rent_subsidy(slug, household_members=3, household_monthly_income=80000, status_key="newlywed_with_1_child", actual_rent=22000, rules=rules)
        rent_rows.append([r_wed["county_name"], f"新婚 ${fmt_nt(r_wed['monthly_subsidy'])}", f"婚育 ${fmt_nt(r_kid['monthly_subsidy'])}"])

    # Pack 3: 房貸省息
    mg_rows = []
    for w in (800, 1000, 1200, 1500, 1800, 2000):
        m30 = calculate_mortgage(loan_wan=w, years=30, annual_rate_pct=1.775, extra_monthly_pay=3000)
        mg_rows.append([f"{w:,} 萬房貸", f"${fmt_nt(m30['monthly_pay'])}/月", f"省息 ${fmt_nt(m30['interest_saved_by_extra'])}"])

    latest = updates_cfg["items"][0]

    pack_defs = [
        {
            "pack_id": "salary-2026-guide",
            "title": "月薪 3萬～7萬5 扣完勞健保實領多少？2026-2027 最新對照表",
            "keyword": "薪水",
            "caption": (
                "每次發薪水看到勞健保扣款都霧煞煞嗎？🧮\n"
                "阿算直接幫大家把 2026 現行標準跟 2027 元旦新制（最低工資 30,900 元）寫成自動計算機了！\n\n"
                "📌 重點先存起來：\n"
                "1️⃣ 雇主每個月依法要「額外」幫你存 6% 勞退金，不能從你的薪水裡偷扣！\n"
                "2️⃣ 如果你的所得稅率在 12% 以上，勞退自提 6% 等於當年直接省下 12% 稅金。\n"
                "3️⃣ 實領薪水留 5,000～10,000 自動轉高利數位帳戶，一年利息直接賺回好幾個月勞健保費！\n\n"
                "👇 在底下留言【薪水】兩個字，阿算自動私訊把「一鍵薪資＆省稅計算機＋高利活存整理包」傳給你！\n"
                f"（也可以直接點個人檔案連結試算：{base_url}/links/ ）\n\n"
                "#算算日子 #薪資試算 #勞保 #健保 #勞退自提 #省錢攻略 #家庭理財 #數位帳戶 #小資理財"
            ),
            "svgs": [
                ("封面痛點卡", render_cover_svg("2026-2027 最新精算", "月薪3萬到7萬5\n扣完勞健保\n實領多少錢？", "附：一招把被扣的勞健保費靠活存利息賺回來！", handle)),
                ("實領對照表", render_table_svg("單身無眷屬・每月實領速查表", ["約定月薪", "勞健保自付", "每月實領入帳"], sal_rows, "2027 元旦起最低工資調升至 30,900 元！")),
                ("省錢攻略卡", render_tips_svg("領薪水必檢查這 3 件事", [
                    ("檢查勞退 6% 有沒有被內扣", "雇主提撥的 6% 退休金依法必須外加，若從本薪扣除是違法的！"),
                    ("超過 3 口眷屬健保免費", "同一位被保險人依附眷屬超過 3 人時，第 4 口起健保費 0 元！"),
                    ("薪轉順手轉高利數位帳戶", "把緊急預備金放 3%+ 活存子帳戶，一年無腦多領 3,000 元買菜金。"),
                ])),
                ("留言互動卡", render_cta_svg("薪水", "2026-2027 薪資實領＆勞退節稅計算機", "2026 高利活存數位帳戶開戶禮清單", handle)),
            ],
        },
        {
            "pack_id": "rent-subsidy-2026",
            "title": "雙薪家庭別放棄！300億租金補貼六都門檻＆新婚育兒加碼表",
            "keyword": "補助",
            "caption": (
                "超多雙薪夫妻以為自己薪水超過門檻，結果白白少領一年 6～9 萬的租屋補助！🏠\n"
                "2026 中央擴大租金補貼把所得標準放寬到「每人每月平均所得低於最低生活費 3.5 倍」：\n"
                "👉 比如在新北市一家三口，全家合計月收低於 17.7 萬就能申請！\n\n"
                "✨ 2026 年起登記結婚加碼 1.5 倍、2026 年起新生兒最高 3 倍（加碼擇高不疊加）！而且完全「免房東同意」！\n\n"
                "👇 在底下留言【補助】兩個字，阿算自動私訊傳送「全台 22 縣市租金補貼 30 秒試算機」給你！\n"
                f"（個人簡介也有傳送門：{base_url}/links/ ）\n\n"
                "#租金補貼 #租屋補助 #新婚加碼 #育兒補貼 #雙薪家庭 #省錢日常 #算算日子 #租屋族"
            ),
            "svgs": [
                ("封面痛點卡", render_cover_svg("免房東同意・線上申請", "雙薪家庭也能領！\n2026 租金補貼\n新婚育兒大加碼", "最高一年幫家裡省下超過 8 萬元房租！", handle)),
                ("六都加碼表", render_table_svg("六都每月補貼金額（新婚 vs 婚育1寶）", ["租屋縣市", "新婚 1.5 倍", "新婚＋1寶加碼"], rent_rows, "其餘 16 縣市完整金額可至阿算試算機一鍵查詢！")),
                ("避坑攻略卡", render_tips_svg("2026 申請租屋補助 3 大關鍵", [
                    ("所得看『全家平均』不是看總額", "把夫妻月收加總除以包含小孩的人數，多數雙薪小家庭都合格！"),
                    ("確認租屋處為『合法住宅』", "2026 明確規定頂樓加蓋與違章建築不予補貼，簽約前先看建物謄本或稅單。"),
                    ("水電費順手綁高回饋信用卡", "領補助同時把台電水費改用行動支付信用卡扣款，再省 3.8%~5%！"),
                ])),
                ("留言互動卡", render_cta_svg("補助", "全台 22 縣市租金補貼＆資格試算機", "水電瓦斯生活費最高 5% 回饋神卡清單", handle)),
            ],
        },
        {
            "pack_id": "mortgage-interest-saver",
            "title": "房貸每月順手多還 3,000 元本金，30 年竟然少繳這麼多利息！",
            "keyword": "房貸",
            "caption": (
                "扛房貸的朋友一定要看這張表！🏡\n"
                "很多人辦了 30 年房貸就每個月傻傻只扣最低應繳，其實只要每個月把省下來的外食或回饋金「順手多還 3,000 元本金」，省下的利息夠買一台國產代步車！\n\n"
                "👇 想知道你的房貸金額每月多還 3,000 或 5,000 元能提早幾年畢業嗎？\n"
                "在底下留言【房貸】兩個字，阿算立刻私訊把「房貸寬限期＆提前還款省息計算機」傳給你！\n\n"
                "#房貸試算 #新青安 #買房理財 #提前還款 #家庭記帳 #算算日子 #首購族 #房貸減壓"
            ),
            "svgs": [
                ("封面痛點卡", render_cover_svg("屋主減壓必存表", "房貸每月順手\n多還 3,000 元本金\n竟少繳幾十萬利息！", "30 年期實測算給你看，提早好幾年無債一身輕", handle)),
                ("省息對照表", render_table_svg("30年期(青安3.0前3年1.775%) 每月多還3千省息表", ["貸款總額", "原本月付金", "多還3千總省息"], mg_rows, "越早開始定期定額多還本金，複利省息效果越驚人！")),
                ("減壓攻略卡", render_tips_svg("小家庭房貸不踩雷 3 原則", [
                    ("月付金控制在家庭月收 1/3 內", "保留足夠現金流應付育兒與緊急醫療，千萬別把寬限期當成永久月付金！"),
                    ("高利信貸／卡債優先整合降息", "若有超過 5%~8% 的信貸或循環息，先比較低利轉貸方案立刻減壓。"),
                    ("五月房屋稅善用分期 0 利率卡", "大額稅單用繳稅神卡分 6~12 期 0 利率，不讓單月家庭現金流斷鏈。"),
                ])),
                ("留言互動卡", render_cta_svg("房貸", "房貸 20/30/40 年期＆提前還款省息計算機", "免費線上低利轉增貸試算與繳稅神卡整理", handle)),
            ],
        },
        {
            "pack_id": "latest-policy-alert",
            "title": f"【最新情報】{latest['title']}",
            "keyword": latest["manychat_keyword"],
            "caption": (
                f"📢 阿算最新家庭省錢快訊（{latest['date']}）：\n"
                f"【{latest['title']}】\n\n"
                f"{latest['summary']}\n\n"
                f"👇 在底下留言【{latest['manychat_keyword']}】，阿算自動私訊把「{latest['related_tool_name']}」傳給你馬上算！\n"
                f"（或點個人簡介連結：{base_url}/links/ ）\n\n"
                f"#算算日子 #{latest['category']} #台灣補助 #省錢情報 #家庭理財"
            ),
            "svgs": [
                ("快訊封面卡", render_cover_svg(f"最新情報｜{latest['category']}", latest["title"][:28], f"更新日期：{latest['date']}｜阿算重點整理", handle)),
                ("快訊重點卡", render_tips_svg("這波新制跟你家的關係", [
                    ("新制核心重點", latest["summary"]),
                    ("誰最需要馬上檢查？", "雙薪上班族、租屋族與育兒小家庭建議花 30 秒重新試算最新額度。"),
                    ("免費工具已同步更新", f"阿算已將最新參數寫入【{latest['related_tool_name']}】，打開就能算！"),
                ])),
                ("留言互動卡", render_cta_svg(latest["manychat_keyword"], latest["related_tool_name"], "阿算精選家庭開戶與帳單回饋懶人包", handle)),
            ],
        },
    ]

    manifest_packs = []
    for pack in pack_defs:
        pid = pack["pack_id"]
        p_dir = out_root / pid
        p_dir.mkdir(parents=True, exist_ok=True)
        slides_meta = []
        for idx, (label, svg_str) in enumerate(pack["svgs"], start=1):
            fname = f"slide-{idx}.svg"
            (p_dir / fname).write_text(svg_str, encoding="utf-8")
            slides_meta.append(
                {
                    "index": idx,
                    "label": label,
                    "filename": fname,
                    "web_path": f"/ig_cards/{pid}/{fname}",
                }
            )
        manifest_packs.append(
            {
                "pack_id": pid,
                "title": pack["title"],
                "keyword": pack["keyword"],
                "caption": pack["caption"],
                "slides": slides_meta,
            }
        )

    manifest = {"total_packs": len(manifest_packs), "packs": manifest_packs}
    (out_root / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return manifest


def main() -> None:
    manifest = generate_all_ig_packs(DIST_DIR)
    total_slides = sum(len(p["slides"]) for p in manifest["packs"])
    print(f"✅ IG 1080x1350 圖卡生成完成！共產出 {manifest['total_packs']} 組主題、{total_slides} 張 SVG 圖卡。")


if __name__ == "__main__":
    main()
