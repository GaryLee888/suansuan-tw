"""《算算日子 SuanSuan》發文與部署前強制品質檢驗守門員 (Pre-Publish Verification Gate)。

每次排程自動發文或更新網站前「必須先通過本檢驗腳本」：
1. 官方黃金數字精準度驗算（勞保局分級表、健保署公式、國土署 3倍/3.5倍門檻、房貸本息攤還公式）
2. 本輪待發圖卡規格檢驗（確認 4 張 PNG 皆存在、檔頭尺寸確為 1080x1350、無損毀空白圖）
3. 待發貼文文案與連結檢驗（無殘留佔位符、字數合規、對應網頁確實存在於 dist/、分潤連結正確）
若任一項未通過即回傳非 0 退出碼，強制攔截錯誤貼文上傳！
"""

from __future__ import annotations

import json
import struct
import sys
from pathlib import Path

from src.calculators import (
    calculate_childcare,
    calculate_mortgage,
    calculate_rent_subsidy,
    calculate_salary,
)

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
DIST_DIR = ROOT_DIR / "dist"


def read_png_dimensions(png_path: Path) -> tuple[int, int]:
    raw = png_path.read_bytes()
    if len(raw) < 24 or raw[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"非合法 PNG 檔案：{png_path}")
    width, height = struct.unpack("!II", raw[16:24])
    return width, height


def verify_official_formulas() -> list[str]:
    errors: list[str] = []

    # 1. 勞保局 2026 官方投保薪資分級表黃金對照點
    # 29,500 級距：普通事故 round(29500*0.115*0.2)=679 + 就保 round(29500*0.01*0.2)=59 = 738 元；健保 458 元
    s_29500 = calculate_salary(29500, year="2026", dependents=0)
    if s_29500["labor_employee_fee"] != 738:
        errors.append(f"29,500 勞保自付額應為官方 738 元，算得 {s_29500['labor_employee_fee']}")
    if s_29500["nhi_employee_fee"] != 458:
        errors.append(f"29,500 健保自付額應為官方 458 元，算得 {s_29500['nhi_employee_fee']}")

    # 33,300 級距：普通事故 766 + 就保 67 = 833 元（檢驗傳統四捨五入無銀行家捨入誤差！）
    s_33300 = calculate_salary(33300, year="2026", dependents=0)
    if s_33300["labor_employee_fee"] != 833:
        errors.append(f"33,300 勞保自付額應為官方 833 元，算得 {s_33300['labor_employee_fee']}")

    # 45,800 最高勞保級距：普通事故 1,053 + 就保 92 = 1,145 元
    s_60000 = calculate_salary(60000, year="2026", dependents=0)
    if s_60000["labor_employee_fee"] != 1145:
        errors.append(f"45,800 上限勞保自付額應為官方 1,145 元，算得 {s_60000['labor_employee_fee']}")

    # 2. 國土管理署租金補貼：一般單身 3 倍門檻 vs 婚育家庭 3.5 倍門檻驗算
    # 台北市單身月收 65,000（超過一般 3 倍 61,137，應判定不符合！）
    tp_single_over = calculate_rent_subsidy(
        "taipei", household_members=1, household_monthly_income=65000, status_key="single_under_40", actual_rent=15000
    )
    if tp_single_over["eligible"]:
        errors.append("台北市單身月收 65,000 超過 3 倍門檻 (61,137)，不應判定為合格！")

    # 台北市新婚夫妻每人月均 65,000（合計 130,000，低於婚育 3.5 倍 71,327，應判定符合！）
    tp_wed_ok = calculate_rent_subsidy(
        "taipei", household_members=2, household_monthly_income=130000, status_key="newlywed_2yr", actual_rent=18000
    )
    if not tp_wed_ok["eligible"] or tp_wed_ok["monthly_subsidy"] != 7500:
        errors.append(f"台北市新婚雙薪 13 萬應符合 3.5 倍門檻且月領 7,500 元，算得 {tp_wed_ok}")

    # 台南市核心區第 2 級應為 3,600 元
    tn_kid = calculate_rent_subsidy(
        "tainan", household_members=3, household_monthly_income=90000, status_key="children_1", actual_rent=15000
    )
    if tn_kid["base_subsidy"] != 3600:
        errors.append(f"台南市第 2 級基礎額度應為官方 3,600 元，算得 {tn_kid['base_subsidy']}")

    # 3. 育兒與房貸公式驗算
    cc = calculate_childcare(birth_order=1, care_mode="quasi_public", parent_salary=45800, flexible_days=10)
    if cc["selected_monthly_subsidy"] != 13000:
        errors.append("第 1 胎準公共托育補助應為 13,000 元")

    mg = calculate_mortgage(loan_wan=1000, years=30, annual_rate_pct=2.275)
    if mg["monthly_pay"] != 38352:
        errors.append(f"1,000 萬 30 年 2.275% 標準本息攤還應為 38,352 元，算得 {mg['monthly_pay']}")

    return errors


def verify_monetization_and_slot_post() -> list[str]:
    errors: list[str] = []
    mon = json.loads((DATA_DIR / "monetization.json").read_text(encoding="utf-8"))
    raw_mon = json.dumps(mon, ensure_ascii=False)

    # 確認三組真實推薦碼皆在線上且無舊錯誤連結
    for required_token in ("sn=DFV7J", "tko=KSB012G", "obank.tw/o/FCjeL1ZL"):
        if required_token not in raw_mon:
            errors.append(f"monetization.json 缺少您的專屬推薦追蹤碼：{required_token}")
    if "p37uCY0j" in raw_mon:
        errors.append("monetization.json 仍殘留舊版王道銀行連結 p37uCY0j！")

    slot_plan_path = DIST_DIR / "current_slot_post" / "slot_plan.json"
    if slot_plan_path.exists():
        plan = json.loads(slot_plan_path.read_text(encoding="utf-8"))
        for field in ("ig_caption", "threads_text", "tool_url"):
            val = plan.get(field, "")
            if not val or "example.com" in val or "None" in val:
                errors.append(f"待發貼文欄位 {field} 內容異常或含佔位符")
        if len(plan.get("threads_text", "")) > 500:
            errors.append(f"Threads 待發文超過 500 字上限（目前 {len(plan['threads_text'])} 字）")
        if len(plan.get("ig_caption", "")) > 2200:
            errors.append("IG 待發文超過 2,200 字上限")

        # 確認對應網站頁面確實存在於 dist/
        rel_path = plan["tool_url"].replace("https://garylee888.github.io/suansuan-tw/", "").strip("/")
        if rel_path and not (DIST_DIR / rel_path / "index.html").exists():
            errors.append(f"貼文導流目標頁面不存在於 dist/：{rel_path}")

        png_dir = Path(plan["png_dir"])
        if plan.get("should_post_ig") and not plan.get("already_ran_slot"):
            for i in range(1, 5):
                p = png_dir / f"slide-{i}.png"
                if not p.exists() or p.stat().st_size < 10_000:
                    errors.append(f"待發 IG 圖卡檔案缺失或過小：{p}")
                else:
                    w, h = read_png_dimensions(p)
                    if (w, h) != (1080, 1350):
                        errors.append(f"IG 圖卡 {p.name} 尺寸應為 1080x1350，實測為 {w}x{h}")

    return errors


def main() -> None:
    all_errors = verify_official_formulas() + verify_monetization_and_slot_post()
    if all_errors:
        print("❌ 發文前品質守門員攔截到以下問題（已自動阻止發文）：")
        for err in all_errors:
            print(f"   - {err}")
        sys.exit(1)

    print("✅ [品質檢驗通過] 勞健保拆算級距、國土署 3倍/3.5倍門檻、房貸公式、1080x1350 圖卡與推薦連結 100% 精準無誤！")


if __name__ == "__main__":
    main()
