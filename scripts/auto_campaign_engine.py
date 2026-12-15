"""《算算日子 SuanSuan》三階段流量衝刺排程與 100+ 不重複精算題庫自動生成引擎。

自動依據開站日期 (2026-11-30) 切換發文密度：
- 第 1 個月（Day 1~30 衝刺期）：每日 3 發（08:30、12:30、20:00）
  * Threads & FB 粉專：早、午、晚共 3 篇全發（最大化演算法推薦籤筒）
  * IG 輪播圖卡：早(08:30) 與 晚(20:00) 共 2 篇（午間僅巡檢回私訊，避開新帳號垃圾訊息風控！）
- 第 2 個月（Day 31~60 穩定期）：自動降為每日 2 發（12:30、20:00 發文；08:30 僅巡檢回覆）
- 第 3 個月起（Day 61+ 長青期）：自動降為每日 1 發（20:00 黃金檔發文；08:30、12:30 巡檢回覆）
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import subprocess
import tempfile
from pathlib import Path
from typing import Any

from scripts.render_png_cards import PS_RENDER_SCRIPT
from src.calculators import (
    calculate_childcare,
    calculate_mortgage,
    calculate_rent_subsidy,
    calculate_salary,
    load_rules,
)

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
DIST_DIR = ROOT_DIR / "dist"
HISTORY_PATH = DATA_DIR / "published_history.json"
CAMPAIGN_START = dt.date(2026, 11, 30)
LIVE_SITE = "https://garylee888.github.io/suansuan-tw"


def fmt_nt(val: int | float) -> str:
    return f"{int(round(val)):,}"


def build_topic_pool() -> list[dict[str, Any]]:
    """從台灣真實法規動態組合超過 95 個不重複的高搜尋/高收藏精算主題。"""
    rules = load_rules()
    persona = json.loads((DATA_DIR / "persona_config.json").read_text(encoding="utf-8"))
    handle = persona["social_accounts"]["instagram_handle"]
    pool: list[dict[str, Any]] = []

    # A. 22 縣市租金補貼單獨深度卡 (22 題)
    for c in rules["rent_subsidy"]["counties"]:
        slug = c["slug"]
        cname = c["name"]
        lim3 = c.get("income_limit_3x", c["income_limit_per_person"])
        lim35 = c["income_limit_per_person"]
        r_s = calculate_rent_subsidy(slug, 1, lim3 - 3000, "single_under_40", 18000, rules=rules)
        r_w = calculate_rent_subsidy(slug, 2, lim35 * 2 - 5000, "newlywed_2yr", 20000, rules=rules)
        r_k1 = calculate_rent_subsidy(slug, 3, lim35 * 3 - 5000, "children_1", 22000, rules=rules)
        r_wk = calculate_rent_subsidy(slug, 3, lim35 * 3 - 5000, "newlywed_with_1_child", 25000, rules=rules)
        rows = [
            ["單身青年(3倍門檻)", f"< ${fmt_nt(lim3)}", f"${fmt_nt(r_s['monthly_subsidy'])}/月"],
            ["新婚夫妻(3.5倍放寬)", f"< ${fmt_nt(lim35*2)}", f"${fmt_nt(r_w['monthly_subsidy'])}/月"],
            ["育有1寶(3.5倍放寬)", f"< ${fmt_nt(lim35*3)}", f"${fmt_nt(r_k1['monthly_subsidy'])}/月"],
            ["新婚+1寶專案加碼", f"< ${fmt_nt(lim35*3)}", f"${fmt_nt(r_wk['monthly_subsidy'])}/月"],
        ]
        pool.append({
            "topic_id": f"rent-{slug}",
            "keyword": "補助",
            "title": f"{cname}租屋補助 2026 資格與加碼金額表",
            "tool_url": f"{LIVE_SITE}/rent-subsidy/{slug}/",
            "threads_text": (
                f"住在【{cname}】租屋的朋友別白白放棄這筆錢！🏠\n\n"
                f"2026 年{cname}一般單身月收低於 NT${fmt_nt(lim3)}、新婚與育兒家庭更放寬到每人月均低於 NT${fmt_nt(lim35)} 就能線上申請（免房東同意）！\n"
                f"・單身青年每月領：NT${fmt_nt(r_s['monthly_subsidy'])}\n"
                f"・新婚 2 年內每月領：NT${fmt_nt(r_w['monthly_subsidy'])}\n"
                f"・新婚＋1寶最高月領：NT${fmt_nt(r_wk['monthly_subsidy'])}（一年省下 ${fmt_nt(r_wk['annual_subsidy'])}！）\n\n"
                f"👇 30 秒線上試算你家能領多少＋領開戶現金禮：\n{LIVE_SITE}/rent-subsidy/{slug}/"
            ),
            "ig_caption": (
                f"住【{cname}】的租屋族與雙薪小家庭一定要存這張表！🏠\n"
                f"{cname}婚育家庭適用 3.5 倍放寬門檻，一家三口合計月收只要低於 NT${fmt_nt(lim35*3)} 元就符合資格，而且免房東同意！\n\n"
                f"💡 順手省錢秘訣：用永豐大戶每月 20 次跨行轉房租 0 手續費（開戶最高領 $200），或開台新 Richart 領 $300 用戶禮！\n\n"
                f"👇 底下留言【補助】兩個字，阿算自動傳送「{cname}租金補貼一鍵試算機＋領 $500 開戶禮攻略」給你！\n"
                f"#算算日子 #{cname} #租金補貼 #租屋補助 #新婚加碼 #育兒補貼 #家庭理財"
            ),
            "slides": [
                {"type": "cover", "tag": f"{cname}租屋族必存表", "lines": [f"{cname}租屋補助", "雙薪家庭也能領", f"最高月領 ${fmt_nt(r_wk['monthly_subsidy'])}"], "sub": "免房東同意！30秒看懂 3倍/3.5倍門檻與婚育加碼", "handle": handle},
                {"type": "table", "header": f"{cname}各身分月領金額與全家月收上限", "cols": ["申請身分", "全家總月收上限", "每月補貼"], "rows": rows, "note": f"一般戶每人上限 ${fmt_nt(lim3)}｜婚育放寬至 ${fmt_nt(lim35)}"},
                {"type": "tips", "title": f"申請{cname}租金補貼 3 個省錢關鍵", "bullets": [
                    ["1. 免房東身分證、免房東同意", "只要有租賃契約且房屋具合法稅籍（非頂加違建）即可線上送件！"],
                    ["2. 匯房租別再被扣 15 元手續費", "善用數位帳戶每月免費跨轉次數，一年省下好幾杯咖啡錢。"],
                    ["3. 把補貼存進 3.5% 優利子帳戶", "搭配台新 Richart 首登領 $300、永豐大戶最高領 $200 現金禮！"],
                ]},
                {"type": "cta", "kw": "補助", "tool": f"{cname}租金補貼 30 秒資格試算機", "bonus": "台新 Richart($300)＋永豐大戶($200)領錢通道", "handle": handle},
            ],
        })

    # B. 熱門月薪級距實領與節稅深度卡 (40 題)
    for sal in range(31000, 71000, 1000):
        r26 = calculate_salary(sal, "2026", dependents=0, voluntary_pension_pct=0, rules=rules)
        r_dep1 = calculate_salary(sal, "2026", dependents=1, voluntary_pension_pct=0, rules=rules)
        r_dep2 = calculate_salary(sal, "2026", dependents=2, voluntary_pension_pct=0, rules=rules)
        r_pen6 = calculate_salary(sal, "2026", dependents=0, voluntary_pension_pct=6, marginal_tax_rate_pct=12, rules=rules)
        rows = [
            ["單身無眷屬", f"-${fmt_nt(r26['total_deduction'])}", f"${fmt_nt(r26['net_take_home'])}"],
            ["扶養 1 名眷屬", f"-${fmt_nt(r_dep1['total_deduction'])}", f"${fmt_nt(r_dep1['net_take_home'])}"],
            ["扶養 2 名眷屬", f"-${fmt_nt(r_dep2['total_deduction'])}", f"${fmt_nt(r_dep2['net_take_home'])}"],
            ["自提6%勞退後", f"-${fmt_nt(r_pen6['total_deduction'])}", f"${fmt_nt(r_pen6['net_take_home'])}"],
        ]
        pool.append({
            "topic_id": f"salary-{sal}",
            "keyword": "薪水",
            "title": f"月薪 {fmt_nt(sal)} 元扣完勞健保實領多少？",
            "tool_url": f"{LIVE_SITE}/salary/{sal}/",
            "threads_text": (
                f"月薪 NT${fmt_nt(sal)} 元，每個月扣完勞健保到底實領多少？🧮 阿算幫你算好了：\n\n"
                f"・勞保自付額：-${fmt_nt(r26['labor_employee_fee'])} 元\n"
                f"・健保自付額（單身）：-${fmt_nt(r26['nhi_employee_fee'])} 元\n"
                f"👉 每月實際入帳：NT${fmt_nt(r26['net_take_home'])} 元！\n"
                f"🎁 別忘了雇主每個月還要「額外」幫你提撥 ${fmt_nt(r26['employer_pension'])} 元進退休專戶！\n\n"
                f"一鍵切換眷屬人數＆領 $300 高利薪轉包：\n{LIVE_SITE}/salary/{sal}/"
            ),
            "ig_caption": (
                f"月薪 {fmt_nt(sal)} 元的朋友快對照看看薪資單有沒有算錯！🧮\n"
                f"單身扣完勞健保每月實領 NT${fmt_nt(r26['net_take_home'])} 元；若加上高利數位帳戶 3.5% 活儲＋新戶 $300 現金禮，等於直接幫自己加薪！\n\n"
                f"👇 底下留言【薪水】兩個字，馬上傳送「2026-2027 薪資實領計算機＋3 大銀行領現金禮連結」給你！\n"
                f"#算算日子 #薪資試算 #月薪 #勞保 #健保 #省錢攻略 #台新Richart #永豐大戶"
            ),
            "slides": [
                {"type": "cover", "tag": "薪資單秒懂精算", "lines": [f"月薪 {fmt_nt(sal)} 元", "扣完勞健保後", "實領多少錢？"], "sub": f"單身實領 ${fmt_nt(r26['net_take_home'])} 元！眷屬與勞退節稅一次看", "handle": handle},
                {"type": "table", "header": f"月薪 {fmt_nt(sal)} 元實領明細對照", "cols": ["投保情境", "每月總扣款", "實際入帳薪資"], "rows": rows, "note": f"雇主每月須外加提撥 6% 勞退金 ${fmt_nt(r26['employer_pension'])} 元！"},
                {"type": "tips", "title": "把被扣的勞健保費賺回來！", "bullets": [
                    ["1. 開台新 Richart 直接先領 $300", "先綁定→開戶→首登 App 現拿 $300，再享 30 萬內最高 3.5% 優利！"],
                    ["2. 永豐大戶最高領 $200＋20次免跨轉", "薪水轉房租、分帳生活費完全免收 15 元跨行手續費。"],
                    ["3. 12% 稅率族善用勞退自提 6%", f"每年報稅可直接少繳約 NT${fmt_nt(r_pen6['annual_tax_saved'])} 元綜所稅！"],
                ]},
                {"type": "cta", "kw": "薪水", "tool": "2026-2027 薪資實領＆勞退省稅計算機", "bonus": "Richart($300)・大戶($200)・王道銀行專屬禮", "handle": handle},
            ],
        })

    # C. 熱門房貸總額 20/30/40 年期與提前還款省息卡 (30 題)
    for wan in range(600, 2100, 50):
        m20 = calculate_mortgage(wan, 20, 1.775, 0, 0)
        m30 = calculate_mortgage(wan, 30, 1.775, 0, 3000)
        m40 = calculate_mortgage(wan, 40, 1.775, 0, 0)
        g3 = calculate_mortgage(wan, 30, 1.775, 3, 0)
        rows = [
            ["20 年期無寬限", f"${fmt_nt(m20['monthly_pay'])}/月", f"總息 ${fmt_nt(m20['total_interest'])}"],
            ["30 年期無寬限", f"${fmt_nt(m30['monthly_pay'])}/月", f"總息 ${fmt_nt(m30['total_interest'])}"],
            ["40 年期無寬限", f"${fmt_nt(m40['monthly_pay'])}/月", f"總息 ${fmt_nt(m40['total_interest'])}"],
            ["30年(含3年寬限)", f"後 ${fmt_nt(g3['monthly_pay'])}/月", f"多付息 ${fmt_nt(g3['grace_extra_interest'])}"],
        ]
        pool.append({
            "topic_id": f"mortgage-{wan}w",
            "keyword": "房貸",
            "title": f"房貸 {wan:,} 萬月繳多少？省息實測表",
            "tool_url": f"{LIVE_SITE}/mortgage/{wan}w/",
            "threads_text": (
                f"想買房扛【{wan:,} 萬房貸】，每個月到底要繳多少錢？🏡（以青安3.0前3年 1.775% 實算，第7年起 2.275%）：\n\n"
                f"・20 年期：月繳 NT${fmt_nt(m20['monthly_pay'])}\n"
                f"・30 年期：月繳 NT${fmt_nt(m30['monthly_pay'])}（建議家庭月收 ≥ ${fmt_nt(m30['recommended_family_income'])}）\n"
                f"・40 年期：月繳 NT${fmt_nt(m40['monthly_pay'])}\n\n"
                f"✨ 驚人實測：30 年期只要每個月順手多還 3,000 元本金，總共直接少繳 NT${fmt_nt(m30['interest_saved_by_extra'])} 元利息！\n"
                f"線上拉滑桿算你家的房貸：\n{LIVE_SITE}/mortgage/{wan}w/"
            ),
            "ig_caption": (
                f"房貸 {wan:,} 萬千萬別只傻傻扣最低月付金！🏡\n"
                f"阿算實算給你看：30 年期每個月只要多還 3,000 元本金，直接省下 NT${fmt_nt(m30['interest_saved_by_extra'])} 元利息，還提早 {m30['months_saved_by_extra']//12} 年還完！\n\n"
                f"👇 底下留言【房貸】兩個字，阿算自動傳送「房貸寬限期＆提前還款省息計算機＋3.5% 預備金領 $300 攻略」給你！\n"
                f"#算算日子 #房貸試算 #{wan}萬房貸 #新青安 #買房理財 #提前還款 #家庭理財"
            ),
            "slides": [
                {"type": "cover", "tag": "買房族必看實算", "lines": [f"房貸 {wan:,} 萬元", "20/30/40 年期", "每月要繳多少？"], "sub": f"順手多還 3 千元竟直接省下 ${fmt_nt(m30['interest_saved_by_extra'])} 元利息！", "handle": handle},
                {"type": "table", "header": f"房貸 {wan:,} 萬月付金與總利息對照", "cols": ["還款方案", "每月應繳", "總利息影響"], "rows": rows, "note": f"建議家庭月收至少達 ${fmt_nt(m30['recommended_family_income'])} 元較不吃緊"},
                {"type": "tips", "title": f"{wan:,} 萬房貸省息減壓 3 招", "bullets": [
                    ["1. 每月順手多還 3,000 元本金", f"直接省息 ${fmt_nt(m30['interest_saved_by_extra'])} 元，提早 {m30['months_saved_by_extra']//12} 年 {m30['months_saved_by_extra']%12} 個月無債一身輕！"],
                    ["2. 房貸預備金先停泊 3.5% 高利帳戶", "台新 Richart 30 萬內最高 3.5% 活儲（比房貸利率還高！）開戶再領 $300。"],
                    ["3. 跨行轉房貸用 20 次免手續費帳戶", "永豐大戶每月 20 次跨轉免費，開戶最高再拿 $200 推薦禮。"],
                ]},
                {"type": "cta", "kw": "房貸", "tool": "房貸 20/30/40 年期＆省息一鍵計算機", "bonus": "3.5% 房貸預備金高利帳戶領最高 $500 攻略", "handle": handle},
            ],
        })

    # 交錯排列三大主題（租屋 -> 薪資 -> 房貸），讓每天早中晚主題豐富不單調！
    interleaved: list[dict[str, Any]] = []
    buckets = [
        [p for p in pool if p["topic_id"].startswith("rent-")],
        [p for p in pool if p["topic_id"].startswith("salary-")],
        [p for p in pool if p["topic_id"].startswith("mortgage-")],
    ]
    max_len = max(len(b) for b in buckets)
    for i in range(max_len):
        for b in buckets:
            if i < len(b):
                interleaved.append(b[i])
    return interleaved


def determine_slot_action(now_local: dt.datetime | None = None) -> dict[str, Any]:
    """依距離開站天數與當前時段 (morning / noon / evening) 決定本輪是否發 IG 與 Threads/FB。"""
    if now_local is None:
        now_local = dt.datetime.now(dt.timezone(dt.timedelta(hours=8)))

    days_elapsed = max(0, (now_local.date() - CAMPAIGN_START).days)
    hour = now_local.hour
    slot = "morning" if hour < 11 else ("noon" if hour < 17 else "evening")

    if days_elapsed < 30:
        phase = "第 1 個月衝刺期（Threads/FB 每日 3 發・IG 每日 2 發防風控）"
        post_threads_fb = True
        # 新 IG 帳號安全保護：早、晚發 IG 輪播，午間只發 Threads/FB 並巡檢回私訊
        post_ig = slot in ("morning", "evening")
    elif days_elapsed < 60:
        phase = "第 2 個月穩定期（每日 2 發：午間＋晚間）"
        post_threads_fb = slot in ("noon", "evening")
        post_ig = slot in ("noon", "evening")
    else:
        phase = "第 3 個月長青期（每日 1 發：晚間 20:00 黃金檔）"
        post_threads_fb = slot == "evening"
        post_ig = slot == "evening"

    return {
        "date": now_local.date().isoformat(),
        "slot": slot,
        "days_elapsed": days_elapsed,
        "phase": phase,
        "should_post_threads_fb": post_threads_fb,
        "should_post_ig": post_ig,
        "should_patrol_replies": True,
    }


def prepare_next_slot_bundle(force_render: bool = False) -> dict[str, Any]:
    plan = determine_slot_action()
    history_data = {"history": []}
    if HISTORY_PATH.exists():
        history_data = json.loads(HISTORY_PATH.read_text(encoding="utf-8"))

    used_ids = {
        h.get("topic_id") or h.get("pack_id")
        for h in history_data.get("history", [])
    }
    already_ran_slot = any(
        h.get("date") == plan["date"] and h.get("slot") == plan["slot"]
        for h in history_data.get("history", [])
    )

    pool = build_topic_pool()
    chosen = next((t for t in pool if t["topic_id"] not in used_ids), pool[0])

    out_dir = DIST_DIR / "current_slot_post"
    out_dir.mkdir(parents=True, exist_ok=True)

    if (plan["should_post_ig"] or force_render) and not already_ran_slot:
        spec = [{"pack_id": "active", "slides": chosen["slides"]}]
        with tempfile.TemporaryDirectory(prefix="suansuan_slot_") as tmp:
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
        "already_ran_slot": already_ran_slot,
        "topic_id": chosen["topic_id"],
        "title": chosen["title"],
        "keyword": chosen["keyword"],
        "tool_url": chosen["tool_url"],
        "ig_caption": chosen["ig_caption"],
        "threads_text": chosen["threads_text"],
        "png_dir": str((out_dir / "active").resolve()),
        "total_pool_size": len(pool),
    }
    (out_dir / "slot_plan.json").write_text(
        json.dumps(bundle, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return bundle


def main() -> None:
    parser = argparse.ArgumentParser(description="產出當前時段之三階段動態發文計畫與 PNG 圖卡")
    parser.add_argument("--force-render", action="store_true", help="強制渲染當前主題 PNG 圖卡")
    args = parser.parse_args()

    res = prepare_next_slot_bundle(force_render=args.force_render)
    print(f"✅ 階段策略：{res['phase']}")
    print(f"📅 日期時段：{res['date']} ({res['slot']})｜本時段已執行過：{res['already_ran_slot']}")
    print(f"🎯 排定主題：{res['title']} ({res['topic_id']} / 題庫共 {res['total_pool_size']} 題不重複)")
    print(f"📢 動作指示：發 Threads/FB={res['should_post_threads_fb']}｜發 IG 輪播={res['should_post_ig']}｜巡檢回留言私訊=True")


if __name__ == "__main__":
    main()
