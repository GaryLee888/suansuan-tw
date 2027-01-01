"""《算算日子 SuanSuan》精算邏輯、pSEO 全站編譯、IG 圖卡與自動化腳本整合測試。"""

from __future__ import annotations

import shutil
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from build import build_site
from scripts.broadcast import run_broadcast
from scripts.fetch_updates import fetch_latest_updates, parse_rss_xml
from scripts.generate_ig_cards import generate_all_ig_packs
from src.calculators import (
    calculate_childcare,
    calculate_mortgage,
    calculate_rent_subsidy,
    calculate_salary,
)


class CalculatorAccuracyTests(unittest.TestCase):
    def test_salary_2026_vs_2027_and_caps(self) -> None:
        r26 = calculate_salary(29500, year="2026", dependents=0, voluntary_pension_pct=0)
        self.assertEqual(r26["labor_bracket"], 29500)
        self.assertEqual(r26["labor_employee_fee"], round(29500 * 0.125 * 0.20))

        r27 = calculate_salary(29500, year="2027", dependents=0, voluntary_pension_pct=0)
        self.assertEqual(r27["labor_bracket"], 30900)
        # 2027 勞保費率合計 13%（普通事故 12%＋就保 1%）：30,900 級距自付 804 元
        self.assertEqual(calculate_salary(30900, year="2027")["labor_employee_fee"], 804)
        # 勞退分級表：2026 月薪 29,500 提繳工資 29,500、雇主 6% = 1,770
        self.assertEqual(r26["pension_bracket"], 29500)
        self.assertEqual(r26["employer_pension"], 1770)
        # 2027 月薪 30,900 提繳工資 30,900、雇主 6% = 1,854
        r27mw = calculate_salary(30900, year="2027")
        self.assertEqual(r27mw["pension_bracket"], 30900)
        self.assertEqual(r27mw["employer_pension"], 1854)

        # 勞保最高投保級距上限 45,800 元測試
        high = calculate_salary(90000, year="2026", dependents=0, voluntary_pension_pct=6, marginal_tax_rate_pct=12)
        self.assertEqual(high["labor_bracket"], 45800)
        self.assertGreater(high["nhi_bracket"], 90000)
        self.assertGreater(high["annual_tax_saved"], 7000)

    def test_nhi_max_three_dependents(self) -> None:
        d3 = calculate_salary(45000, year="2026", dependents=3)
        d5 = calculate_salary(45000, year="2026", dependents=5)
        self.assertEqual(d3["nhi_employee_fee"], d5["nhi_employee_fee"])

    def test_salary_2027_employment_insurance_split(self) -> None:
        r = calculate_salary(150000, year="2027")
        self.assertEqual(r["employment_insurance_bracket"], 50600)
        self.assertEqual(r["labor_employee_fee"], 1200)
        self.assertEqual(r["net_take_home"], 146473)

    def test_rent_composite_and_newborn_total_minors(self) -> None:
        r = calculate_rent_subsidy("taipei", 3, 90000, "newborn_2026_1", 25000,
                                   vulnerable_status="low_income", minor_children=1, newborn_children=1)
        self.assertEqual(r["monthly_subsidy"], 16000)
        r2 = calculate_rent_subsidy("taipei", 5, 150000, "newborn_2026_1", 25000,
                                    minor_children=3, newborn_children=1)
        self.assertEqual(r2["multiplier"], 3.0)
        # 逾 3 名子女：非新生兒類 4 人 1.8+0.2=2.0 倍；有新生兒 4 人 3.0+0.5=3.5 倍
        r3 = calculate_rent_subsidy("taipei", 6, 200000, "children_pre2026_3_plus", 30000, minor_children=4)
        self.assertEqual(r3["multiplier"], 2.0)
        r4 = calculate_rent_subsidy("taipei", 6, 200000, "newborn_2026_3_plus", 30000,
                                    minor_children=4, newborn_children=1)
        self.assertEqual(r4["multiplier"], 3.5)

    def test_rent_subsidy_eligibility_and_multipliers(self) -> None:
        # 台北未滿 40 歲單身：第3級 3,000 × 1.2 = 3,600
        tp_single = calculate_rent_subsidy(
            "taipei", household_members=1, household_monthly_income=45000, status_key="single_under_40", actual_rent=15000
        )
        self.assertTrue(tp_single["eligible"])
        self.assertEqual(tp_single["monthly_subsidy"], 3600)

        # 新北新婚 1.5 倍：第2級 4,000 × 1.5 = 6,000
        ntp_wed = calculate_rent_subsidy(
            "new-taipei", household_members=2, household_monthly_income=90000, status_key="newlywed_2yr", actual_rent=18000
        )
        self.assertTrue(ntp_wed["eligible"])
        self.assertEqual(ntp_wed["monthly_subsidy"], 6000)

        # 超過所得門檻不予補貼
        over = calculate_rent_subsidy(
            "taichung", household_members=1, household_monthly_income=75000, status_key="single_under_40", actual_rent=12000
        )
        self.assertFalse(over["eligible"])
        self.assertEqual(over["monthly_subsidy"], 0)

        # 第一級判定：3 孩家庭不自動第一級（臺北第2級 5,000×1.8=9,000）
        tp_3kids = calculate_rent_subsidy(
            "taipei", household_members=5, household_monthly_income=150000,
            status_key="children_pre2026_3_plus", actual_rent=25000,
        )
        self.assertEqual(tp_3kids["tier_used"], 2)
        self.assertEqual(tp_3kids["monthly_subsidy"], 9000)
        # 2 人中低收為第二級、3 人中低收才第一級
        self.assertEqual(calculate_rent_subsidy("taipei", 2, 60000, "mid_low_income", 20000)["tier_used"], 2)
        self.assertEqual(calculate_rent_subsidy("taipei", 3, 90000, "mid_low_income", 20000)["tier_used"], 1)
        # 四都非核心區級距：新北非核心單身青年 2,000×1.2=2,400
        ntp_rural = calculate_rent_subsidy(
            "new-taipei", household_members=1, household_monthly_income=30000,
            status_key="single_under_40", actual_rent=12000, district_group=1,
        )
        self.assertEqual(ntp_rural["monthly_subsidy"], 2400)
        # 月租超過上限不符合（臺北上限 55,000）
        over_rent = calculate_rent_subsidy("taipei", 1, 30000, "single_under_40", 80000)
        self.assertFalse(over_rent["eligible"])
        # 新生兒加碼擇高：2026 後新生兒 1 人 2.0 倍
        nb = calculate_rent_subsidy("taipei", 3, 120000, "newborn_2026_1", 25000)
        self.assertEqual(nb["monthly_subsidy"], 10000)

        # 實際房租低於補貼上限時，以實際房租為準
        capped = calculate_rent_subsidy(
            "taipei", household_members=2, household_monthly_income=80000, status_key="newlywed_with_1_child", actual_rent=5500
        )
        self.assertEqual(capped["monthly_subsidy"], 5500)

    def test_childcare_and_daily_parental_leave(self) -> None:
        cc = calculate_childcare(birth_order=2, care_mode="quasi_public", parent_salary=45800, leave_months=6, flexible_days=15)
        self.assertEqual(cc["selected_monthly_subsidy"], 14000)
        self.assertEqual(cc["parental_leave_monthly"], round(45800 * 0.8))
        self.assertEqual(cc["daily_leave_benefit"], round((45800 * 0.8 / 30) * 15))
        # 2027上限：每人最長9個月（6+3）、育兒假60日、月津貼最高40,480
        cc_cap = calculate_childcare(parent_salary=90000, leave_months=12, flexible_days=90)
        self.assertEqual(cc_cap["leave_months"], 9)
        self.assertEqual(cc_cap["flexible_days"], 60)
        self.assertEqual(cc_cap["parental_leave_monthly"], 40480)
        self.assertEqual(calculate_childcare(parent_salary=60000, flexible_days=10)["daily_leave_benefit"], 13493)
        # 弱勢加發：準公共第 1 胎低收 13,000+4,000=17,000
        cc_low = calculate_childcare(birth_order=1, care_mode="quasi_public", income_status="low")
        self.assertEqual(cc_low["selected_monthly_subsidy"], 17000)

    def test_mortgage_amortization_and_extra_pay(self) -> None:
        mg = calculate_mortgage(loan_wan=1000, years=30, annual_rate_pct=2.275, grace_years=0, extra_monthly_pay=3000)
        self.assertTrue(38000 <= mg["monthly_pay"] <= 38800)
        self.assertGreater(mg["interest_saved_by_extra"], 350000)
        self.assertGreater(mg["months_saved_by_extra"], 24)
        # 青安前3年 1.9%（2026-12-23起）：1,000 萬 30 年月付 36,464
        mg_youth = calculate_mortgage(loan_wan=1000, years=30, annual_rate_pct=1.9)
        self.assertEqual(mg_youth["monthly_pay"], 36464)


class FullBuildAndAutomationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp_dir = Path(tempfile.mkdtemp(prefix="suansuan_test_"))

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp_dir, ignore_errors=True)

    def test_full_build_ig_cards_and_broadcast(self) -> None:
        ig_manifest = generate_all_ig_packs(dist_dir=self.tmp_dir)
        self.assertGreaterEqual(ig_manifest["total_packs"], 4)
        first_svg = self.tmp_dir / "ig_cards" / "salary-2026-guide" / "slide-1.svg"
        self.assertTrue(first_svg.exists())
        svg_text = first_svg.read_text(encoding="utf-8")
        self.assertIn('width="1080" height="1350"', svg_text)

        stats = build_site(dist_dir=self.tmp_dir)
        self.assertGreaterEqual(stats["pseo_pages"], 135)
        self.assertTrue((self.tmp_dir / "index.html").exists())
        self.assertTrue((self.tmp_dir / "links" / "index.html").exists())
        self.assertTrue((self.tmp_dir / "guides" / "digital-banks" / "index.html").exists())
        self.assertTrue((self.tmp_dir / "guides" / "cashback-cards" / "index.html").exists())
        self.assertTrue((self.tmp_dir / "ig-studio" / "index.html").exists())

        sample_pseo = (self.tmp_dir / "salary" / "42000" / "index.html").read_text(encoding="utf-8")
        self.assertIn("application/ld+json", sample_pseo)
        self.assertIn("FAQPage", sample_pseo)
        self.assertIn("透明揭露聲明", sample_pseo)

        sitemap_xml = (self.tmp_dir / "sitemap.xml").read_text(encoding="utf-8")
        root = ET.fromstring(sitemap_xml)
        self.assertGreaterEqual(len(root.findall("{http://www.sitemaps.org/schemas/sitemap/0.9}url")), 140)

        # 檢查全站 HTML 內部連結與靜態資源零死鏈（自動相容 GitHub Pages 子路徑如 /suansuan-tw）
        import json
        import re
        from src.site_urls import resolve_site_urls

        persona_cfg = json.loads((Path(__file__).resolve().parent.parent / "data" / "persona_config.json").read_text(encoding="utf-8"))
        _, resolved_bp, _ = resolve_site_urls(persona_cfg)

        html_files = list(self.tmp_dir.rglob("*.html"))
        self.assertGreaterEqual(len(html_files), 144)
        for hf in html_files:
            text = hf.read_text(encoding="utf-8")
            for ref in re.findall(r'(?:href|src)="(/[^"#?]*)"', text):
                clean_ref = ref
                if resolved_bp and clean_ref.startswith(resolved_bp + "/"):
                    clean_ref = clean_ref[len(resolved_bp):]
                elif resolved_bp and clean_ref == resolved_bp:
                    clean_ref = "/"
                rel = clean_ref.lstrip("/")
                exists = (
                    rel == ""
                    or (self.tmp_dir / rel).exists()
                    or (self.tmp_dir / rel / "index.html").exists()
                )
                self.assertTrue(exists, f"Broken internal reference {ref} in {hf}")

        b_res = run_broadcast(dry_run=True, dist_dir=self.tmp_dir)
        self.assertTrue(Path(b_res["draft_file"]).exists())

    def test_rss_parser_and_dry_run_fetch(self) -> None:
        sample_rss = """<?xml version="1.0" encoding="UTF-8"?>
        <rss version="2.0"><channel>
          <item>
            <title>2026擴大租金補貼新婚育兒加碼公告</title>
            <link>https://pip.moi.gov.tw/news/1</link>
            <pubDate>2026-11-30</pubDate>
            <description>內政部宣布租金補貼新婚家庭加碼1.5倍。</description>
          </item>
        </channel></rss>""".encode("utf-8")
        parsed = parse_rss_xml(sample_rss, "測試來源")
        self.assertEqual(len(parsed), 1)
        self.assertEqual(parsed[0]["category"], "租屋補助")
        self.assertEqual(parsed[0]["manychat_keyword"], "補助")

        dry = fetch_latest_updates(dry_run=True)
        self.assertGreaterEqual(len(dry["items"]), 4)


if __name__ == "__main__":
    unittest.main()
