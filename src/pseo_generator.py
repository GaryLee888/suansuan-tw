"""程式化 SEO (Programmatic SEO) 135+ 長尾關鍵字著陸頁資料生成器。"""

from __future__ import annotations

from typing import Any

from src.calculators import (
    calculate_mortgage,
    calculate_rent_subsidy,
    calculate_salary,
    load_rules,
)


def fmt_nt(val: int | float) -> str:
    return f"{int(round(val)):,}"


def build_salary_pseo_pages(rules: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    """生成 67 個不同月薪級距的長尾 SEO 專頁資料（例如：月薪 40,000 實領多少？勞健保扣多少？）。"""
    rules = rules or load_rules()
    salaries = sorted(
        set(
            [29500, 30000, 30900]
            + list(range(31000, 81000, 1000))
            + list(range(85000, 155000, 5000))
        )
    )
    pages: list[dict[str, Any]] = []

    for idx, sal in enumerate(salaries):
        res_2026 = calculate_salary(sal, year="2026", dependents=0, voluntary_pension_pct=0, rules=rules)
        res_2027 = calculate_salary(sal, year="2027", dependents=0, voluntary_pension_pct=0, rules=rules)
        res_6pct_5tax = calculate_salary(
            sal, year="2027", dependents=0, voluntary_pension_pct=6, marginal_tax_rate_pct=5, rules=rules
        )
        res_6pct_12tax = calculate_salary(
            sal, year="2027", dependents=0, voluntary_pension_pct=6, marginal_tax_rate_pct=12, rules=rules
        )

        dep_rows = [
            calculate_salary(sal, year="2027", dependents=d, voluntary_pension_pct=0, rules=rules)
            for d in (0, 1, 2, 3)
        ]

        neighbors = []
        for offset in (-2, -1, 1, 2):
            n_idx = idx + offset
            if 0 <= n_idx < len(salaries):
                n_sal = salaries[n_idx]
                neighbors.append(
                    {
                        "label": f"月薪 {fmt_nt(n_sal)} 元實領試算",
                        "url": f"/salary/{n_sal}/",
                    }
                )

        sal_wan_str = (
            f"{sal // 10000}萬{(sal % 10000) // 1000 if sal % 10000 else ''}"
            if sal >= 30000 and sal % 1000 == 0
            else f"{fmt_nt(sal)}元"
        )

        faqs = [
            {
                "q": f"2027 年月薪 {fmt_nt(sal)} 元，扣掉勞健保後每個月實際領多少錢？",
                "a": (
                    f"以單身無眷屬、未自提勞退計算，2027 年月薪 {fmt_nt(sal)} 元對應勞保級距 {fmt_nt(res_2027['labor_bracket'])} 元"
                    f"（自付 {fmt_nt(res_2027['labor_employee_fee'])} 元）、健保級距 {fmt_nt(res_2027['nhi_bracket'])} 元"
                    f"（自付 {fmt_nt(res_2027['nhi_employee_fee'])} 元），合計扣除 {fmt_nt(res_2027['total_deduction'])} 元，"
                    f"每月實領薪資為 NT${fmt_nt(res_2027['net_take_home'])} 元。"
                ),
            },
            {
                "q": f"月薪 {fmt_nt(sal)} 元如果辦理「勞退自提 6%」，可以省下多少所得稅？",
                "a": (
                    f"月薪 {fmt_nt(sal)} 元自提 6% 每月會存入個人退休專戶 {fmt_nt(res_6pct_5tax['voluntary_pension'])} 元"
                    f"（全年 {fmt_nt(res_6pct_5tax['annual_voluntary_pension'])} 元免計入當年綜所稅所得）。"
                    f"若適用 5% 稅率每年可省稅 NT${fmt_nt(res_6pct_5tax['annual_tax_saved'])} 元；"
                    f"若適用 12% 稅率每年預估約省稅 NT${fmt_nt(res_6pct_12tax['annual_tax_saved'])} 元！"
                ),
            },
            {
                "q": f"月薪 {fmt_nt(sal)} 元雇主每個月要幫我提撥多少 6% 勞退金？",
                "a": (
                    f"依勞工退休金月提繳分級表對應級距 {fmt_nt(res_2027['pension_bracket'])} 元計算，"
                    f"雇主每月依法須額外幫您提撥 NT${fmt_nt(res_2027['employer_pension'])} 元至您的勞保局個人退休金專戶（不得從您的薪資內扣除）。"
                ),
            },
        ]

        pages.append(
            {
                "cluster": "salary",
                "slug": str(sal),
                "url": f"/salary/{sal}/",
                "title": f"月薪 {fmt_nt(sal)} 元（{sal_wan_str}）實領多少？2026-2027 勞健保自付額＆勞退節稅試算表",
                "meta_description": (
                    f"2027年月薪 {fmt_nt(sal)} 元扣完勞健保實領 NT${fmt_nt(res_2027['net_take_home'])} 元！"
                    f"阿算幫你完整列出 2027 勞保 {fmt_nt(res_2027['labor_employee_fee'])} 元（費率合計 13%、就保級距上限 50,600 元）、2026 勞保 {fmt_nt(res_2026['labor_employee_fee'])} 元、健保眷屬自付額、雇主 6% 勞退與自提節稅金額（未含所得稅預扣）。"
                ),
                "h1": f"月薪 {fmt_nt(sal)} 元實領多少？勞健保扣除額與勞退節稅完整明細",
                "offer_category": "salary",
                "manychat_keyword": "薪水",
                "preset_salary": sal,
                "res_2026": res_2026,
                "res_2027": res_2027,
                "res_6pct_5tax": res_6pct_5tax,
                "res_6pct_12tax": res_6pct_12tax,
                "dep_rows": dep_rows,
                "neighbors": neighbors,
                "faqs": faqs,
                "asuan_tip": (
                    f"阿算實話說：2027年月薪 {fmt_nt(sal)} 元每月實領 {fmt_nt(res_2027['net_take_home'])} 元，"
                    f"把其中 10,000 元放進 3% 高利數位帳戶，一年利息約 300 元"
                    f"（5,000 元約 150 元），雖不能折抵整月勞健保自付額 {fmt_nt(res_2027['total_deduction'])} 元，"
                    f"但長期累積加上開戶禮仍是小家庭不無小補的被動收入。"
                ),
            }
        )

    return pages


def build_rent_pseo_pages(rules: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    """生成全台 22 縣市租金補貼資格門檻與新婚育兒加碼對照專頁。"""
    rules = rules or load_rules()
    counties = rules["rent_subsidy"]["counties"]
    pages: list[dict[str, Any]] = []

    scenario_defs = [
        ("單身未滿 40 歲青年", 1, "single_under_40"),
        ("一般已婚夫妻（無子女）", 2, "none"),
        ("新婚家庭（2 年內結婚、2026 年起登記）", 2, "newlywed_2026"),
        ("育有 1 名未成年子女（2026 年前出生）", 3, "children_pre2026_1"),
        ("育有 2 名未成年子女（2026 年前出生）", 4, "children_pre2026_2"),
        ("育有 2026 年起出生新生兒 1 人", 3, "newborn_2026_1"),
        ("低收入戶家庭（2 人）", 2, "low_income"),
    ]

    for idx, c in enumerate(counties):
        slug = c["slug"]
        cname = c["name"]
        limit_3x = int(c.get("income_limit_3x", c["income_limit_per_person"]))
        limit_35x = int(c["income_limit_per_person"])

        scenarios = []
        for label, members, skey in scenario_defs:
            test_lim = limit_35x if skey in ("newlywed_2026", "children_pre2026_1", "children_pre2026_2", "newborn_2026_1") else limit_3x
            calc = calculate_rent_subsidy(
                county_slug=slug,
                household_members=members,
                household_monthly_income=test_lim * members - 5000,
                status_key=skey,
                actual_rent=25000,
                rules=rules,
            )
            scenarios.append({"label": label, "members": members, **calc})

        family_income_ceilings = [
            {
                "members": m,
                "max_3x": limit_3x * m,
                "max_total_income": limit_35x * m,
            }
            for m in (1, 2, 3, 4)
        ]

        neighbors = []
        for offset in (-2, -1, 1, 2):
            n_idx = (idx + offset) % len(counties)
            nc = counties[n_idx]
            if nc["slug"] != slug:
                neighbors.append(
                    {
                        "label": f"{nc['name']}租金補貼試算",
                        "url": f"/rent-subsidy/{nc['slug']}/",
                    }
                )

        newlywed_child = scenarios[5]
        single_res = scenarios[0]

        faqs = [
            {
                "q": f"2027 年申請{cname}租金補貼，家庭收入不能超過多少？",
                "a": (
                    f"{cname}一般戶申請標準為每人每月平均所得低於 NT${fmt_nt(limit_3x)} 元（最低生活費 3 倍）；"
                    f"若為新婚 2 年內或育有未成年子女（含胎兒）之婚育家庭，放寬至每人每月平均低於 NT${fmt_nt(limit_35x)} 元（3.5 倍）！"
                    f"例如一家 3 口育兒家庭合計月收低於 {fmt_nt(limit_35x * 3)} 元即可線上申請。"
                ),
            },
            {
                "q": f"{cname}租屋補助每個月可以領多少錢？新婚或生小孩有加碼嗎？",
                "a": (
                    f"在{cname}租屋，單身未滿 40 歲青年每月可領約 NT${fmt_nt(single_res['monthly_subsidy'])} 元（含 1.2 倍加碼）；"
                    f"審查基準日前 2 年內結婚、2026 年起登記的新婚夫妻享 1.5 倍加碼每月可領 NT${fmt_nt(scenarios[2]['monthly_subsidy'])} 元（逾 2 年不適用新婚加碼）；"
                    f"若育有 2026 年起出生新生兒 1 人（加碼擇高 2.0 倍）可達 NT${fmt_nt(newlywed_child['monthly_subsidy'])} 元／月（一年省下 {fmt_nt(newlywed_child['annual_subsidy'])} 元）！"
                ),
            },
            {
                "q": f"在{cname}申請租屋補助需要房東同意或提供房東身分證嗎？",
                "a": (
                    "不需要房東同意！只要具備有效租賃契約且租賃房屋為合法住宅（具房屋稅籍＋已保存登記或合法證明＋住家用稅率或用途含住／農舍／套房／公寓／宿舍），"
                    "房客可直接線上申請，房東還能自動成為公益出租人享綜合所得稅每屋每月最高 1.5 萬元免稅及房屋稅自用住宅稅率。"
                ),
            },
        ]

        pages.append(
            {
                "cluster": "rent",
                "slug": slug,
                "url": f"/rent-subsidy/{slug}/",
                "title": f"2027 {cname}租金補貼金額與資格試算｜單身・新婚 1.5 倍・育兒加碼對照表",
                "meta_description": (
                    f"{cname}租屋族必看！一般戶月均低於 ${fmt_nt(limit_3x)}、婚育家庭放寬至 ${fmt_nt(limit_35x)} 即可申請，"
                    f"單身月領 {fmt_nt(single_res['monthly_subsidy'])} 元（核心區）、新生兒家庭月領 {fmt_nt(newlywed_child['monthly_subsidy'])} 元，30 秒線上試算。"
                ),
                "h1": f"2026 {cname}租金補貼資格門檻（3倍/3.5倍）＆新婚育兒加碼試算表",
                "offer_category": "rent",
                "manychat_keyword": "補助",
                "county": c,
                "scenarios": scenarios,
                "family_income_ceilings": family_income_ceilings,
                "neighbors": neighbors,
                "faqs": faqs,
                "asuan_tip": (
                    f"阿算提醒{cname}租屋的朋友：雙薪育兒小家庭適用放寬後的 3.5 倍門檻（舊戶：115 年度核定戶於 115 年 8~12 月續領不適用，116 年起適用），"
                    f"{cname}一家三口每人每月平均所得（年度所得÷3÷12）低於門檻只是第一關，還須符合無自有房屋、合法住宅（稅籍＋保存登記＋住家用）等條件。115 年度受理至 2026/12/31 17:00；2027 年新申請所得年度（公告後為準，暫以 114 年度稅籍推估）。"
                ),
            }
        )

    return pages


def build_mortgage_pseo_pages(rules: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    """生成 46 個不同房貸總額（300萬～3500萬）之 20/30/40 年期月付金對照專頁。"""
    rules = rules or load_rules()
    mp = rules["mortgage_presets"]
    youth_rate = float(mp.get("new_youth_rate_first_3y", 1.9))
    bank_rate = float(mp["general_bank_rate"])

    amounts_wan = sorted(
        set([300, 400] + list(range(500, 2550, 50)) + [2800, 3000, 3500])
    )
    pages: list[dict[str, Any]] = []

    for idx, wan in enumerate(amounts_wan):
        matrix_rows = []
        for yrs in (20, 30, 40):
            r_youth = calculate_mortgage(loan_wan=wan, years=yrs, annual_rate_pct=youth_rate)
            r_bank = calculate_mortgage(loan_wan=wan, years=yrs, annual_rate_pct=bank_rate)
            r_stress = calculate_mortgage(loan_wan=wan, years=yrs, annual_rate_pct=2.75)
            matrix_rows.append(
                {
                    "years": yrs,
                    "youth": r_youth,
                    "bank": r_bank,
                    "stress": r_stress,
                }
            )

        base_30y = calculate_mortgage(
            loan_wan=wan, years=30, annual_rate_pct=youth_rate, grace_years=0, extra_monthly_pay=3000
        )
        grace_3y = calculate_mortgage(
            loan_wan=wan, years=30, annual_rate_pct=youth_rate, grace_years=3, extra_monthly_pay=0
        )

        neighbors = []
        for offset in (-2, -1, 1, 2):
            n_idx = idx + offset
            if 0 <= n_idx < len(amounts_wan):
                n_wan = amounts_wan[n_idx]
                neighbors.append(
                    {
                        "label": f"房貸 {n_wan:,} 萬月繳試算",
                        "url": f"/mortgage/{n_wan}w/",
                    }
                )

        faqs = [
            {
                "q": f"房貸 {wan:,} 萬貸款 30 年，每個月要繳多少錢？",
                "a": (
                    f"以本息平均攤還計算：青安3.0前3年補貼後 {youth_rate}%（2026-12-23起；第4-6年2.025/2.15/2.275%、第7年起 2.4% 機動；申辦 2026/8/1–2029/7/31，額度一般 1,000 萬、新婚 2 年內登記 1,200 萬、育有未成年子女 1,500 萬，最高 8 成、未滿 50 歲且年齡＋年限≤80、房價上限臺北3,500萬／新北新竹2,500萬／其他2,000萬、一生限貸1次）。⚠️ 本頁 {wan:,} 萬若超過你的適用額度或房價上限，超出部分不能全額套青安利率，下方青安欄僅為同利率示意；全額適用時 30 年每月應繳 NT${fmt_nt(base_30y['monthly_pay'])} 元；"
                    f"若依一般房貸示意利率 {bank_rate}%（非即時報價、實際依銀行核貸）計算，每月應繳 NT${fmt_nt(matrix_rows[1]['bank']['monthly_pay'])} 元。"
                    f"若拉長至 40 年期（{youth_rate}%），月付金可降至 NT${fmt_nt(matrix_rows[2]['youth']['monthly_pay'])} 元。"
                ),
            },
            {
                "q": f"想扛 {wan:,} 萬房貸，家庭月收入建議至少要多少才不會太吃緊？",
                "a": (
                    f"依家庭理財安全的「房貸不超過家庭月收 1/3 原則」，30 年期月繳約 {fmt_nt(base_30y['monthly_pay'])} 元，"
                    f"建議雙薪或個人每月穩定實領收入至少達 NT${fmt_nt(base_30y['recommended_family_income'])} 元以上，較能保留育兒與緊急預備金彈性。"
                ),
            },
            {
                "q": f"房貸 {wan:,} 萬如果使用 3 年寬限期，寬限期前後月付金差多少？",
                "a": (
                    f"以 {youth_rate}% 計算，前 3 年寬限期只繳息每月僅需 NT${fmt_nt(grace_3y['grace_monthly_pay'])} 元；"
                    f"但第 4 年起本金壓縮在剩餘 27 年攤還，月付金會跳升至 NT${fmt_nt(grace_3y['monthly_pay'])} 元，"
                    f"且 30 年總利息會比無寬限期多支出約 NT${fmt_nt(grace_3y['grace_extra_interest'])} 元。"
                ),
            },
        ]

        pages.append(
            {
                "cluster": "mortgage",
                "slug": f"{wan}w",
                "url": f"/mortgage/{wan}w/",
                "title": f"房貸 {wan:,} 萬月繳多少？20年／30年／40年期本息攤還與寬限期試算表",
                "meta_description": (
                    f"房貸 {wan:,} 萬 30 年期月繳約 NT${fmt_nt(base_30y['monthly_pay'])} 元！"
                    f"完整比較 20/30/40 年期、青安前3年 1.9% vs 一般房貸利率、3 年寬限期跳升金額與提前還款省息（利率不變假設，留意綁約違約金）。"
                ),
                "h1": f"房貸 {wan:,} 萬元月付金試算：20／30／40 年期與寬限期完整對照",
                "offer_category": "mortgage",
                "manychat_keyword": "房貸",
                "loan_wan": wan,
                "youth_rate": youth_rate,
                "bank_rate": bank_rate,
                "matrix_rows": matrix_rows,
                "base_30y": base_30y,
                "grace_3y": grace_3y,
                "neighbors": neighbors,
                "faqs": faqs,
                "asuan_tip": (
                    f"阿算省息秘訣：{wan:,} 萬房貸（30 年期）只要每個月順手多還 3,000 元本金，"
                    f"整個貸款期間約可少繳 NT${fmt_nt(base_30y['interest_saved_by_extra'])} 元利息（假設利率不變、寬限期後開始多還，且無綁約違約金），"
                    f"還款期程還能提早 {base_30y['months_saved_by_extra'] // 12} 年 {base_30y['months_saved_by_extra'] % 12} 個月畢業！"
                ),
            }
        )

    return pages


def build_all_pseo_pages(rules: dict[str, Any] | None = None) -> dict[str, list[dict[str, Any]]]:
    rules = rules or load_rules()
    return {
        "salary": build_salary_pseo_pages(rules),
        "rent": build_rent_pseo_pages(rules),
        "mortgage": build_mortgage_pseo_pages(rules),
    }
