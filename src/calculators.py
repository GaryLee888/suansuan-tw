"""台灣家庭理財與政府補助四大精算核心模組（純 Python 標準庫、零外部依賴）。"""

from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP
import json
import math
from pathlib import Path
from typing import Any


def round_tw(val: float | Decimal) -> int:
    """採用台灣政府機關（勞保局／健保署／稅務）標準『傳統四捨五入』，避免 Python 預設銀行家捨入誤差。"""
    return int(Decimal(str(val)).quantize(Decimal("1"), rounding=ROUND_HALF_UP))

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"

PENSION_MAX_BRACKET = 150_000
PENSION_BRACKETS_2026 = [
    1500, 3000, 4500, 6000, 7500, 8700, 9900, 11100, 12540, 13500, 15840,
    16500, 17280, 17880, 19047, 20008, 21009, 22000, 23100, 24000, 25250,
    26400, 27600, 28590, 29500, 30300, 31800, 33300, 34800, 36300, 38200,
    40100, 42000, 43900, 45800, 48200, 50600, 53000, 55400, 57800, 60800,
    63800, 66800, 69800, 72800, 76500, 80200, 83900, 87600, 92100, 96600,
    101100, 105600, 110100, 115500, 120900, 126300, 131700, 137100, 142500,
    147900, 150000,
]
# 2027 版：第 26 級上限由 30,300 改為 30,900（最低工資調整連動）
PENSION_BRACKETS_2027 = [30900 if b == 30300 else b for b in PENSION_BRACKETS_2026]
PENSION_BRACKETS = PENSION_BRACKETS_2026


def load_rules() -> dict[str, Any]:
    with (DATA_DIR / "taiwan_rules_2026.json").open("r", encoding="utf-8") as f:
        return json.load(f)


def lookup_bracket(salary: int, brackets: list[int]) -> int:
    """依台灣勞健保投保薪資分級表，回傳大於等於實領月薪之最低級距（超過上限則取最高級距）。"""
    for b in brackets:
        if salary <= b:
            return b
    return brackets[-1]


def calculate_salary(
    monthly_salary: int,
    year: str = "2027",
    dependents: int = 0,
    voluntary_pension_pct: float = 0.0,
    marginal_tax_rate_pct: float = 5.0,
    rules: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """計算台灣受僱勞工每月實領薪資、勞保、健保、雇主提撥與勞退自提節稅效益。"""
    rules = rules or load_rules()
    year_key = year if year in rules["salary_rules"] else "2027"
    yr = rules["salary_rules"][year_key]

    monthly_salary = max(int(monthly_salary), 0)
    dependents = max(int(dependents), 0)
    billed_dependents = min(dependents, int(yr["nhi_max_dependents_charged"]))
    voluntary_pension_pct = max(0.0, min(float(voluntary_pension_pct), 6.0))
    marginal_tax_rate_pct = max(0.0, min(float(marginal_tax_rate_pct), 40.0))

    labor_bracket = lookup_bracket(monthly_salary, yr["labor_brackets"])
    nhi_bracket = lookup_bracket(monthly_salary, yr["nhi_brackets"])
    pension_table = PENSION_BRACKETS_2027 if year_key == "2027" else PENSION_BRACKETS_2026
    pension_bracket = lookup_bracket(max(monthly_salary, yr["min_monthly_wage"]), pension_table)

    # 勞保自付額（普通事故費率 2026 年 11.5%、2027 年起 12%，與就業保險 1% 分別計算四捨五入後加總）
    ord_rate = float(yr.get("labor_ordinary_rate", 0.115))
    emp_ins_rate = float(yr.get("employment_insurance_rate", 0.01))
    emp_bracket = lookup_bracket(monthly_salary, yr.get("employment_insurance_brackets") or yr["labor_brackets"])
    labor_ordinary_emp = round_tw(Decimal(str(labor_bracket)) * Decimal(str(ord_rate)) * Decimal(str(yr["labor_employee_share"])))
    labor_job_emp = round_tw(Decimal(str(emp_bracket)) * Decimal(str(emp_ins_rate)) * Decimal(str(yr["labor_employee_share"])))
    labor_employee_fee = labor_ordinary_emp + labor_job_emp

    labor_employer_fee = (
        round_tw(Decimal(str(labor_bracket)) * Decimal(str(ord_rate)) * Decimal(str(yr["labor_employer_share"])))
        + round_tw(Decimal(str(emp_bracket)) * Decimal(str(emp_ins_rate)) * Decimal(str(yr["labor_employer_share"])))
    )

    # 健保自付額：投保金額 × 健保費率(5.17%) × 勞工負擔比例(30%) 四捨五入後 × (本人1 + 眷屬最多3口)
    single_nhi_fee = round_tw(
        Decimal(str(nhi_bracket)) * Decimal(str(yr["nhi_rate"])) * Decimal(str(yr["nhi_employee_share"]))
    )
    nhi_employee_fee = single_nhi_fee * (1 + billed_dependents)
    nhi_employer_fee = round_tw(
        Decimal(str(nhi_bracket)) * Decimal(str(yr["nhi_rate"])) * Decimal(str(yr["nhi_employer_share"])) * Decimal("1.56")
    )

    # 勞退雇主強制提撥 6% 與勞工自願提繳 0%~6%
    employer_pension = round_tw(Decimal(str(pension_bracket)) * Decimal(str(yr["employer_pension_rate"])))
    voluntary_pension = round_tw(Decimal(str(pension_bracket)) * Decimal(str(voluntary_pension_pct)) / Decimal("100"))

    total_deduction = labor_employee_fee + nhi_employee_fee + voluntary_pension
    net_take_home = monthly_salary - total_deduction

    annual_voluntary_pension = voluntary_pension * 12
    annual_tax_saved = round_tw(Decimal(str(annual_voluntary_pension)) * Decimal(str(marginal_tax_rate_pct)) / Decimal("100"))
    # 若自提 6% 的潛在節稅提示（方便比較）
    max_voluntary_6pct_monthly = round_tw(Decimal(str(pension_bracket)) * Decimal("0.06"))
    potential_tax_saved_at_6pct = round_tw(
        Decimal(str(max_voluntary_6pct_monthly * 12)) * Decimal(str(marginal_tax_rate_pct)) / Decimal("100")
    )

    return {
        "year": year_key,
        "year_label": yr["label"],
        "monthly_salary": monthly_salary,
        "dependents": dependents,
        "billed_dependents": billed_dependents,
        "labor_bracket": labor_bracket,
        "employment_insurance_bracket": emp_bracket,
        "nhi_bracket": nhi_bracket,
        "pension_bracket": pension_bracket,
        "labor_employee_fee": labor_employee_fee,
        "labor_employer_fee": labor_employer_fee,
        "single_nhi_fee": single_nhi_fee,
        "nhi_employee_fee": nhi_employee_fee,
        "nhi_employer_fee": nhi_employer_fee,
        "employer_pension": employer_pension,
        "voluntary_pension_pct": voluntary_pension_pct,
        "voluntary_pension": voluntary_pension,
        "total_deduction": total_deduction,
        "net_take_home": net_take_home,
        "annual_net_take_home": net_take_home * 12,
        "annual_voluntary_pension": annual_voluntary_pension,
        "marginal_tax_rate_pct": marginal_tax_rate_pct,
        "annual_tax_saved": annual_tax_saved,
        "max_voluntary_6pct_monthly": max_voluntary_6pct_monthly,
        "potential_tax_saved_at_6pct": potential_tax_saved_at_6pct,
        "true_total_compensation": monthly_salary + employer_pension,
    }


STATUS_LABELS = {
    "single_under_40": "單身青年（未滿 40 歲且無弱勢身分，加碼 1.2 倍）",
    "none": "一般家庭／40 歲以上單身（基本額度 1.0 倍）",
    "newlywed_2026": "新婚家庭（審查基準日前 2 年內結婚、2026 年起登記，加碼 1.5 倍）",
    "newlywed_before_2026": "新婚家庭（審查基準日前 2 年內結婚、2025 年底前登記，加碼 1.3 倍；逾 2 年不適用）",
    "children_pre2026_1": "育有未成年子女 1 人（2026 年前出生，加碼 1.4 倍）",
    "children_pre2026_2": "育有未成年子女 2 人（2026 年前出生，加碼 1.6 倍）",
    "children_pre2026_3_plus": "育有未成年子女 3 人以上（2026 年前出生，加碼 1.8 倍）",
    "newborn_2026_1": "育有 2026 年起出生新生兒 1 人（加碼 2.0 倍）",
    "newborn_2026_2": "育有 2026 年起出生新生兒 2 人（加碼 2.5 倍）",
    "newborn_2026_3_plus": "育有 2026 年起出生新生兒 3 人以上（加碼 3.0 倍）",
    "low_income": "低收入戶（經濟弱勢加碼 1.4 倍）",
    "mid_low_income": "中低收入戶（經濟弱勢加碼 1.4 倍）",
    "social_vulnerable": "身心障礙／原住民／65歲以上等社會弱勢（加碼 1.2 倍）",
}
# 舊版身分代碼相容對照（加碼擇高、不疊加；舊「新婚＋幼兒」以新生兒級距為準）
STATUS_ALIASES = {
    "newlywed_2yr": "newlywed_2026",
    "children_1": "children_pre2026_1",
    "children_2": "children_pre2026_2",
    "children_3_plus": "children_pre2026_3_plus",
    "newlywed_with_1_child": "newborn_2026_1",
    "newlywed_with_2_children": "newborn_2026_2",
    "newlywed_with_3_plus_children": "newborn_2026_3_plus",
    "low_income_vulnerable": "low_income",
}


def calculate_rent_subsidy(
    county_slug: str,
    household_members: int = 1,
    household_monthly_income: int = 42000,
    status_key: str = "single_under_40",
    actual_rent: int = 12000,
    is_legal_housing: bool = True,
    district_group: int = 0,
    vulnerable_status: str = "",
    minor_children: int = 0,
    newborn_children: int = 0,
    rules: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """計算 300 億中央擴大租金補貼資格、分級額度與婚育加碼（加碼擇高、不疊加）。

    所得基準：最近一年度綜合所得稅各類所得總額 ÷ 家庭人數 ÷ 12，非當月薪資。
    四都（新北／臺中／臺南／高雄）依行政區分組，district_group 0=核心區、1=非核心區。
    """
    rules = rules or load_rules()
    rent_cfg = rules["rent_subsidy"]
    counties = {c["slug"]: c for c in rent_cfg["counties"]}
    county = counties.get(county_slug, rent_cfg["counties"][0])
    status_key = STATUS_ALIASES.get(status_key, status_key)

    household_members = max(int(household_members), 1)
    household_monthly_income = max(int(household_monthly_income), 0)
    actual_rent = max(int(actual_rent), 0)

    groups = county.get("district_groups") or []
    group = groups[min(max(int(district_group), 0), len(groups) - 1)] if groups else None
    tier_amounts = group or county
    district_label = group["label"] if group else "全縣市適用"

    per_person_income = round_tw(household_monthly_income / household_members)
    wedding_child_set = set(rent_cfg.get("wedding_child_statuses", []))
    is_wedding_or_child = status_key in wedding_child_set
    income_limit = int(
        county["income_limit_per_person"]
        if is_wedding_or_child
        else county.get("income_limit_3x", county["income_limit_per_person"])
    )
    income_eligible = per_person_income < income_limit
    rent_cap = int(county.get("rent_cap", 39000))
    rent_within_cap = actual_rent <= rent_cap
    eligible = income_eligible and is_legal_housing and rent_within_cap

    multipliers = rent_cfg["multipliers"]
    if status_key not in multipliers:
        status_key = "none"
    # 複合身分：第1級由經濟弱勢身分決定，加碼倍數取婚育與弱勢兩者較高（不疊加）
    if status_key in ("low_income", "mid_low_income", "social_vulnerable") and not vulnerable_status:
        vulnerable_status = status_key
    # 新生兒倍數以未成年子女總人數計（2名年長＋1新生兒＝3人→3.0倍）
    minor_children = max(int(minor_children), 0)
    newborn_children = max(int(newborn_children), 0)
    if newborn_children > 0:
        total_minors = max(minor_children, newborn_children)
        status_key = "newborn_2026_1" if total_minors == 1 else ("newborn_2026_2" if total_minors == 2 else "newborn_2026_3_plus")
        is_wedding_or_child = True
        income_limit = int(county["income_limit_per_person"])
        income_eligible = per_person_income < income_limit
        eligible = income_eligible and is_legal_housing and rent_within_cap
    multiplier = float(multipliers[status_key])
    # 逾 3 名未成年子女：非新生兒類每增 1 人 +0.2 倍；2026 年起有新生兒者每增 1 人 +0.5 倍
    if minor_children > 3 and status_key.startswith("children_pre2026"):
        multiplier = 1.8 + 0.2 * (minor_children - 3)
    if newborn_children > 0 and max(minor_children, newborn_children) > 3:
        multiplier = 3.0 + 0.5 * (max(minor_children, newborn_children) - 3)
    multiplier = round(multiplier, 2)
    if vulnerable_status in multipliers:
        multiplier = max(multiplier, float(multipliers[vulnerable_status]))

    # 級距判定（官方附表四）：
    # 第 1 級：家庭 2 人以上且含低收入戶，或家庭 3 人以上且含中低收入戶（與子女人數無關）
    # 第 3 級：家庭 1 人、未滿 40 歲且無經濟／社會弱勢身分
    # 第 2 級：非屬第 1、3 級者
    if (vulnerable_status == "low_income" and household_members >= 2) or (
        vulnerable_status == "mid_low_income" and household_members >= 3
    ):
        tier_used = 1
    elif status_key == "single_under_40" and household_members == 1:
        tier_used = 3
    else:
        tier_used = 2
    base_subsidy = int(tier_amounts[f"tier{tier_used}"])

    raw_subsidy = round_tw(Decimal(str(base_subsidy)) * Decimal(str(multiplier)))
    monthly_subsidy = min(raw_subsidy, actual_rent) if eligible else 0

    return {
        "county_slug": county["slug"],
        "county_name": county["name"],
        "region": county["region"],
        "district_label": district_label,
        "household_members": household_members,
        "household_monthly_income": household_monthly_income,
        "per_person_income": per_person_income,
        "income_limit": income_limit,
        "income_eligible": income_eligible,
        "rent_cap": rent_cap,
        "rent_within_cap": rent_within_cap,
        "is_legal_housing": is_legal_housing,
        "eligible": eligible,
        "status_key": status_key,
        "status_label": STATUS_LABELS.get(status_key, status_key),
        "tier_used": tier_used,
        "base_subsidy": base_subsidy,
        "multiplier": multiplier,
        "vulnerable_status": vulnerable_status,
        "minor_children": minor_children,
        "newborn_children": newborn_children,
        "raw_subsidy": raw_subsidy,
        "actual_rent": actual_rent,
        "monthly_subsidy": monthly_subsidy,
        "annual_subsidy": monthly_subsidy * 12,
        "net_rent_after_subsidy": max(actual_rent - monthly_subsidy, 0),
    }


def calculate_childcare(
    birth_order: int = 1,
    care_mode: str = "self_care",
    income_status: str = "none",
    parent_salary: int = 42000,
    leave_months: int = 6,
    flexible_days: int = 10,
    rules: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """計算育兒津貼（0 至未滿 6 歲）、托育補助（未滿 2 歲，延至未滿 3 歲）與育嬰留停津貼（前 6 個月平均投保薪資 8 成、就保級距上限 50,600、最高 40,480 元；雙親各領滿 6 個月再各加 3 個月）。"""
    rules = rules or load_rules()
    cc = rules["childcare"]
    salary_yr = rules["salary_rules"]["2027"]

    order_key = "3" if int(birth_order) >= 3 else ("2" if int(birth_order) == 2 else "1")
    extra = int(cc["low_income_extra"].get(income_status, 0))

    self_care_monthly = int(cc["self_care_allowance"][order_key])
    public_monthly = int(cc["public_daycare_subsidy"][order_key]) + extra
    quasi_public_monthly = int(cc["quasi_public_daycare_subsidy"][order_key]) + extra

    mode_map = {
        "self_care": ("自己帶／親友帶／一般私托（領育兒津貼）", self_care_monthly),
        "public": ("公設民營托嬰中心／公共托育家園", public_monthly),
        "quasi_public": ("準公共化保母／準公共托嬰中心", quasi_public_monthly),
    }
    selected_label, selected_monthly = mode_map.get(care_mode, mode_map["self_care"])

    labor_bracket = lookup_bracket(max(int(parent_salary), 0), salary_yr.get("employment_insurance_brackets") or salary_yr["labor_brackets"])
    parental_leave_monthly = min(round_tw(Decimal(str(labor_bracket)) * Decimal(str(cc["parental_leave_rate"]))), int(cc.get("parental_leave_monthly_cap", 40480)))
    leave_months = max(0, min(int(leave_months), 9))  # 雙親各領滿6個月再各加3個月，每人最長9個月
    flexible_days = max(0, min(int(flexible_days), 60))  # 育兒假每名子女60日，屬同一津貼額度不另加

    daily_leave_benefit = round_tw(Decimal(str(parental_leave_monthly)) / Decimal("30") * Decimal(str(flexible_days)))

    return {
        "birth_order": int(birth_order),
        "order_key": order_key,
        "care_mode": care_mode,
        "selected_mode_label": selected_label,
        "selected_monthly_subsidy": selected_monthly,
        "selected_annual_subsidy": selected_monthly * 12,
        "comparison": {
            "self_care": self_care_monthly,
            "public": public_monthly,
            "quasi_public": quasi_public_monthly,
        },
        "parent_salary": int(parent_salary),
        "labor_bracket": labor_bracket,
        "employment_insurance_bracket": labor_bracket,
        "parental_leave_monthly": parental_leave_monthly,
        "leave_months": leave_months,
        "total_parental_leave_benefit": parental_leave_monthly * leave_months,
        "flexible_days": flexible_days,
        "daily_leave_benefit": daily_leave_benefit,
    }


def _amortized_monthly_payment(principal: float, annual_rate_pct: float, months: int) -> float:
    if months <= 0 or principal <= 0:
        return 0.0
    if annual_rate_pct <= 0:
        return principal / months
    r = (annual_rate_pct / 100.0) / 12.0
    factor = math.pow(1.0 + r, months)
    return principal * (r * factor) / (factor - 1.0)


def calculate_mortgage(
    loan_wan: float = 1000.0,
    years: int = 30,
    annual_rate_pct: float = 1.9,  # 青安前3年補貼後利率（2026-12-23起）；第7年起2.4%
    grace_years: int = 0,
    extra_monthly_pay: int = 0,
) -> dict[str, Any]:
    """計算房貸本息平均攤還、寬限期前後月付金、總利息與提前還款省息效果。"""
    loan_wan = max(float(loan_wan), 10.0)
    principal = round(loan_wan * 10_000)
    years = max(int(years), 5)
    grace_years = max(0, min(int(grace_years), years - 1))
    annual_rate_pct = max(float(annual_rate_pct), 0.0)
    extra_monthly_pay = max(int(extra_monthly_pay), 0)

    total_months = years * 12
    grace_months = grace_years * 12
    repay_months = total_months - grace_months
    monthly_rate = (annual_rate_pct / 100.0) / 12.0

    grace_monthly_pay = round(principal * monthly_rate) if grace_months > 0 else 0
    post_grace_monthly_raw = _amortized_monthly_payment(principal, annual_rate_pct, repay_months)
    post_grace_monthly_pay = round(post_grace_monthly_raw)

    total_paid_standard = (grace_monthly_pay * grace_months) + round(post_grace_monthly_raw * repay_months)
    total_interest_standard = max(total_paid_standard - principal, 0)

    # 無寬限期對照組（讓讀者看清楚使用寬限期多付多少利息）
    no_grace_monthly_raw = _amortized_monthly_payment(principal, annual_rate_pct, total_months)
    no_grace_total_interest = max(round(no_grace_monthly_raw * total_months) - principal, 0)
    grace_extra_interest = max(total_interest_standard - no_grace_total_interest, 0)

    # 模擬每月額外多還本金（extra_monthly_pay）省下多少利息與縮短幾個月
    interest_saved_by_extra = 0
    months_saved_by_extra = 0
    if extra_monthly_pay > 0 and repay_months > 0:
        balance = float(principal)
        sim_months = 0
        sim_interest = float(grace_monthly_pay * grace_months)
        target_pay = post_grace_monthly_raw + extra_monthly_pay
        while balance > 0.5 and sim_months < repay_months:
            interest_part = balance * monthly_rate
            principal_part = target_pay - interest_part
            if principal_part <= 0:
                break
            if principal_part >= balance:
                sim_interest += interest_part
                balance = 0.0
                sim_months += 1
                break
            sim_interest += interest_part
            balance -= principal_part
            sim_months += 1
        interest_saved_by_extra = max(total_interest_standard - round(sim_interest), 0)
        months_saved_by_extra = max(repay_months - sim_months, 0)

    recommended_family_income = round(post_grace_monthly_pay * 3)

    return {
        "loan_wan": loan_wan,
        "principal": principal,
        "years": years,
        "annual_rate_pct": annual_rate_pct,
        "grace_years": grace_years,
        "grace_monthly_pay": grace_monthly_pay,
        "monthly_pay": post_grace_monthly_pay,
        "no_grace_monthly_pay": round(no_grace_monthly_raw),
        "total_paid": total_paid_standard,
        "total_interest": total_interest_standard,
        "grace_extra_interest": grace_extra_interest,
        "extra_monthly_pay": extra_monthly_pay,
        "interest_saved_by_extra": interest_saved_by_extra,
        "months_saved_by_extra": months_saved_by_extra,
        "recommended_family_income": recommended_family_income,
    }
