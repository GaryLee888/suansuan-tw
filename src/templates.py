"""《算算日子 SuanSuan》HTML5 + Schema.org JSON-LD 靜態頁面模板系統。"""

from __future__ import annotations

import html
import json
from typing import Any


def esc(text: Any) -> str:
    return html.escape(str(text), quote=True)


def fmt_nt(val: int | float) -> str:
    return f"{int(round(val)):,}"


class SiteRenderer:
    def __init__(
        self,
        persona_cfg: dict[str, Any],
        monetization_cfg: dict[str, Any],
        rules_cfg: dict[str, Any],
        base_path: str = "",
    ) -> None:
        self.persona_cfg = persona_cfg
        self.monetization_cfg = monetization_cfg
        self.rules_cfg = rules_cfg
        self.base_path = base_path.rstrip("/")
        self.base_url = persona_cfg.get("base_url", "https://suansuan-tw.pages.dev").rstrip("/")

    def url(self, path: str) -> str:
        if path.startswith(("http://", "https://")):
            return path
        if not path.startswith("/"):
            path = "/" + path
        return f"{self.base_path}{path}"

    def full_url(self, path: str) -> str:
        if path.startswith(("http://", "https://")):
            return path
        if not path.startswith("/"):
            path = "/" + path
        return f"{self.base_url}{self.base_path}{path}"

    def render_json_ld(self, title: str, desc: str, page_path: str, faqs: list[dict[str, str]] | None = None) -> str:
        blocks: list[dict[str, Any]] = [
            {
                "@context": "https://schema.org",
                "@type": "WebApplication",
                "name": title,
                "description": desc,
                "url": self.full_url(page_path),
                "applicationCategory": "FinanceApplication",
                "operatingSystem": "All",
                "inLanguage": "zh-Hant-TW",
                "offers": {"@type": "Offer", "price": "0", "priceCurrency": "TWD"},
            }
        ]
        if faqs:
            blocks.append(
                {
                    "@context": "https://schema.org",
                    "@type": "FAQPage",
                    "mainEntity": [
                        {
                            "@type": "Question",
                            "name": f["q"],
                            "acceptedAnswer": {"@type": "Answer", "text": f["a"]},
                        }
                        for f in faqs
                    ],
                }
            )
        scripts = [
            f'<script type="application/ld+json">{json.dumps(b, ensure_ascii=False)}</script>'
            for b in blocks
        ]
        return "\n".join(scripts)

    def render_layout(
        self,
        title: str,
        description: str,
        page_path: str,
        body_html: str,
        faqs: list[dict[str, str]] | None = None,
        include_rules_js: bool = False,
        minimal_bio_mode: bool = False,
    ) -> str:
        site_name = self.persona_cfg["site_name"]
        full_title = title if site_name in title else f"{title}｜{site_name}"
        canonical = self.full_url(page_path)
        json_ld = self.render_json_ld(full_title, description, page_path, faqs)

        gsc = self.persona_cfg.get("seo", {}).get("google_site_verification", "")
        gsc_meta = f'<meta name="google-site-verification" content="{esc(gsc)}">' if gsc else ""

        ads = self.monetization_cfg.get("adsense", {})
        ads_script = ""
        if ads.get("enabled") and ads.get("client_id"):
            cid = esc(ads["client_id"])
            ads_script = (
                f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={cid}" '
                f'crossorigin="anonymous"></script>'
            )

        rules_script = ""
        if include_rules_js:
            rules_json = json.dumps(self.rules_cfg, ensure_ascii=False)
            rules_script = (
                f"<script>window.SUANSUAN_RULES = {rules_json};</script>\n"
                f'<script defer src="{self.url("/assets/app.js")}"></script>'
            )

        persona = self.persona_cfg["persona"]
        social = self.persona_cfg["social_accounts"]
        comp = self.monetization_cfg["compliance"]

        header_html = ""
        if not minimal_bio_mode:
            header_html = f"""
<header class="site-header">
  <div class="container nav-inner">
    <a href="{self.url('/')}" class="brand-logo">
      <span class="brand-badge">{esc(persona['avatar_emoji'])}</span>
      <span>
        {esc(site_name)}
        <small class="brand-sub">{esc(self.persona_cfg['site_tagline'])}</small>
      </span>
    </a>
    <nav class="nav-links" aria-label="主導覽列">
      <a href="{self.url('/tools/salary-calculator/')}">💰 薪資實領</a>
      <a href="{self.url('/tools/rent-subsidy/')}">🏠 租金補貼</a>
      <a href="{self.url('/tools/childcare-calculator/')}">👶 育兒津貼</a>
      <a href="{self.url('/tools/mortgage-calculator/')}">🏡 房貸省息</a>
      <a href="{self.url('/updates/')}">📢 新制情報</a>
      <a href="{self.url('/links/')}" class="nav-cta">IG 傳送門</a>
    </nav>
  </div>
</header>"""

        footer_html = f"""
<footer class="site-footer">
  <div class="container">
    <div class="compliance-box">
      <p style="margin:0 0 6px;">{esc(comp['affiliate_disclosure'])}</p>
      <p style="margin:0;">{esc(comp['financial_disclaimer'])}</p>
    </div>
    <div style="display:flex;justify-content:space-between;flex-wrap:wrap;gap:16px;align-items:center;">
      <div>
        <strong style="color:var(--primary-dark);">{esc(site_name)}｜{esc(persona['name'])}（{esc(persona['role'])}）</strong><br>
        <span>全站連結：<a href="{self.url('/directory/')}">135+ 精算索引總覽</a> ・ <a href="{self.url('/ig-studio/')}">IG 圖卡工作台</a> ・ <a href="{self.url('/sitemap.xml')}">Sitemap</a> ・ <a href="{self.url('/rss.xml')}">RSS 訂閱</a></span>
      </div>
      <div style="display:flex;gap:14px;font-weight:700;flex-wrap:wrap;">
        <a href="{esc(social.get('facebook_page_url', '#'))}" target="_blank" rel="noopener">📘 FB 粉絲專頁</a>
        <a href="{esc(social['instagram_url'])}" target="_blank" rel="noopener">📸 IG {esc(social['instagram_handle'])}</a>
        <a href="{esc(social['threads_url'])}" target="_blank" rel="noopener">💬 Threads {esc(social['threads_handle'])}</a>
      </div>
    </div>
  </div>
</footer>"""

        return f"""<!DOCTYPE html>
<html lang="zh-Hant-TW">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{esc(full_title)}</title>
  <meta name="description" content="{esc(description)}">
  <link rel="canonical" href="{esc(canonical)}">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="{esc(site_name)}">
  <meta property="og:title" content="{esc(full_title)}">
  <meta property="og:description" content="{esc(description)}">
  <meta property="og:url" content="{esc(canonical)}">
  <meta name="twitter:card" content="summary_large_image">
  {gsc_meta}
  <link rel="stylesheet" href="{self.url('/assets/styles.css')}">
  {json_ld}
  {ads_script}
</head>
<body>
{header_html}
<main>
{body_html}
</main>
{footer_html}
{rules_script}
</body>
</html>
"""

    def render_offers(self, category: str) -> str:
        offers = [
            o for o in self.monetization_cfg.get("offers", {}).get(category, [])
            if o.get("active", True)
        ]
        if not offers:
            return ""
        cards = []
        for o in offers:
            href = self.url(o["url"]) if o.get("is_internal") else o["url"]
            target_attr = "" if o.get("is_internal") else ' target="_blank" rel="sponsored noopener"'
            cards.append(f"""
  <div class="offer-card">
    <div>
      <span class="badge-amber">{esc(o['badge'])}</span>
      <h3>{esc(o['title'])}</h3>
      <p>{esc(o['description'])}</p>
      <div class="offer-highlight">✨ {esc(o['highlight'])}</div>
    </div>
    <div>
      <a href="{esc(href)}" class="btn-primary"{target_attr}>{esc(o['cta_text'])}</a>
    </div>
  </div>""")
        return f"""
<section class="offer-section" aria-label="阿算精選省錢方案">
  <h2 class="section-title">💡 阿算幫你配好的順手省錢＆加薪方案</h2>
  {''.join(cards)}
</section>"""

    def render_faqs(self, faqs: list[dict[str, str]]) -> str:
        if not faqs:
            return ""
        items = "".join(
            f'<div class="faq-item"><h3>Q：{esc(f["q"])}</h3><p>{esc(f["a"])}</p></div>'
            for f in faqs
        )
        return f'<section><h2 class="section-title">❓ 常見問題快速解答（FAQ）</h2>{items}</section>'

    def render_asuan_tip(self, tip_text: str, manychat_keyword: str = "補助") -> str:
        ig_url = self.persona_cfg["social_accounts"]["instagram_url"]
        ig_handle = self.persona_cfg["social_accounts"]["instagram_handle"]
        return f"""
<div class="asuan-tip">
  <div class="asuan-tip-icon">🧮</div>
  <div>
    <strong style="color:var(--primary-dark);">阿算精算筆記：</strong>
    <span>{esc(tip_text)}</span>
    <div style="margin-top:8px;font-size:0.86rem;color:var(--text-muted);">
      📲 追蹤阿算 IG <a href="{esc(ig_url)}" target="_blank" rel="noopener"><strong>{esc(ig_handle)}</strong></a>，在最新貼文留言「<strong>{esc(manychat_keyword)}</strong>」索取最新懶人包（私訊由阿算帳號發送，實際回覆時間依平台狀況）！
      <button type="button" class="btn-outline" style="margin-left:8px;padding:4px 10px;font-size:0.8rem;" data-copy-share>📤 複製結果傳給另一半</button>
    </div>
  </div>
</div>"""

    # ---- Interactive Calculator Widgets ----

    def widget_salary_calc(self, preset_salary: int = 42000) -> str:
        return f"""
<div class="calc-wrapper" id="salary-calc-app">
  <div class="card">
    <h2 style="margin-top:0;color:var(--primary-dark);">⚙️ 輸入薪資與家庭條件</h2>
    <div class="form-group">
      <label for="sal-year">適用法規年度</label>
      <select id="sal-year" class="form-control">
        <option value="2026">2026 標準（最低工資 29,500 元）</option>
        <option value="2027" selected>2027 現行標準（最低工資 30,900 元・勞保費率合計 13%・就保級距上限 50,600 元）</option>
      </select>
    </div>
    <div class="form-group">
      <label for="sal-amount"><span>每月約定薪資（月薪 NT$）</span></label>
      <input type="number" id="sal-amount" class="form-control" value="{preset_salary}" min="29500" max="320000" step="500">
      <input type="range" id="sal-range" value="{min(max(preset_salary, 29500), 320000)}" min="29500" max="320000" step="500">
    </div>
    <div class="form-group">
      <label for="sal-dep">依附健保眷屬人數（配偶／父母／子女）</label>
      <select id="sal-dep" class="form-control">
        <option value="0" selected>0 人（僅本人投保）</option>
        <option value="1">1 人（本人＋1 名眷屬）</option>
        <option value="2">2 人（本人＋2 名眷屬）</option>
        <option value="3">3 人以上（健保最多計收 3 口眷屬！）</option>
      </select>
    </div>
    <div class="form-group">
      <label for="sal-pen"><span>勞退自願提繳比例（節稅神器）</span><span id="sal-pen-label" style="color:var(--primary);">0%</span></label>
      <input type="range" id="sal-pen" value="0" min="0" max="6" step="0.5">
    </div>
    <div class="form-group" style="margin-bottom:0;">
      <label for="sal-tax">預估綜所稅邊際稅率（計算勞退自提省稅用）</label>
      <select id="sal-tax" class="form-control">
        <option value="5" selected>5%（一般小資與雙薪育兒家庭最常見）</option>
        <option value="12">12%（中高薪雙薪家庭）</option>
        <option value="20">20%（高薪主管／科技業）</option>
        <option value="30">30%</option>
        <option value="40">40%（最高級距）</option>
      </select>
    </div>
  </div>
  <div class="result-panel">
    <div class="result-highlight">
      <div class="label">扣除勞健保與自提後・每月入帳（未含所得稅預扣與補充保費）</div>
      <div class="big-num" id="res-sal-net">NT$ --</div>
      <div class="label" id="res-sal-annual">年實領約 NT$ --</div>
    </div>
    <div class="stat-row"><span>勞保自付額（含就保 1%）</span><span class="stat-val" id="res-sal-labor">--</span></div>
    <div class="stat-row"><span>健保自付額（本人＋眷屬）</span><span class="stat-val" id="res-sal-nhi">--</span></div>
    <div class="stat-row"><span>勞退個人自願提繳</span><span class="stat-val" id="res-sal-volpen">--</span></div>
    <div class="stat-row"><span>🎁 雇主依法額外幫你存 6% 勞退</span><span class="stat-val" style="color:var(--primary);" id="res-sal-emppen">--</span></div>
    <div class="stat-row"><span>💰 勞退自提每年預估省下綜所稅（約）</span><span class="stat-val" style="color:var(--amber);" id="res-sal-taxsaved">--</span></div>
  </div>
</div>"""

    def widget_rent_calc(self, preset_county: str = "new-taipei") -> str:
        options = []
        for c in self.rules_cfg["rent_subsidy"]["counties"]:
            sel = " selected" if c["slug"] == preset_county else ""
            options.append(f'<option value="{esc(c["slug"])}"{sel}>{esc(c["name"])}（一般3倍 ${fmt_nt(c["income_limit_3x"])}／婚育3.5倍 ${fmt_nt(c["income_limit_per_person"])}）</option>')

        return f"""
<div class="calc-wrapper" id="rent-calc-app">
  <div class="card">
    <h2 style="margin-top:0;color:var(--primary-dark);">🏠 輸入租屋縣市與家庭狀況</h2>
    <div class="form-group">
      <label for="rent-county">租屋所在縣市</label>
      <select id="rent-county" class="form-control">{''.join(options)}</select>
    </div>
    <div class="form-group">
      <label for="rent-district">租屋行政區分組（新北／臺中／臺南／高雄分核心與非核心區）</label>
      <select id="rent-district" class="form-control"><option value="0">核心區</option></select>
    </div>
    <div class="form-group">
      <label for="rent-status">申請人家庭與婚育加碼身分（多重身分加碼擇高、不疊加）</label>
      <select id="rent-status" class="form-control">
        <option value="single_under_40">單身青年（未滿 40 歲・加碼 1.2 倍）</option>
        <option value="newlywed_2026" selected>新婚家庭（審查基準日前 2 年內結婚、2026 年起登記・加碼 1.5 倍）</option>
        <option value="newlywed_before_2026">新婚家庭（審查基準日前 2 年內結婚、2025 年底前登記・加碼 1.3 倍，逾 2 年不適用）</option>
        <option value="children_pre2026_1">育有未成年子女 1 人（2026 年前出生・1.4 倍）</option>
        <option value="children_pre2026_2">育有未成年子女 2 人（2026 年前出生・1.6 倍）</option>
        <option value="children_pre2026_3_plus">育有未成年子女 3 人以上（2026 年前出生・1.8 倍）</option>
        <option value="newborn_2026_1">育有 2026 年起出生新生兒 1 人（2.0 倍）</option>
        <option value="newborn_2026_2">育有 2026 年起出生新生兒 2 人（2.5 倍）</option>
        <option value="newborn_2026_3_plus">育有 2026 年起出生新生兒 3 人以上（3.0 倍）</option>
        <option value="low_income">低收入戶（加碼 1.4 倍）</option>
        <option value="mid_low_income">中低收入戶（加碼 1.4 倍）</option>
        <option value="social_vulnerable">社會弱勢（身心障礙／原住民／65歲以上・1.2 倍）</option>
        <option value="none">一般已婚家庭／40 歲以上單身（1.0 倍）</option>
      </select>
    </div>
    <div class="form-group">
      <label for="rent-members">家庭成員人數（申請人＋配偶＋未成年子女含胎兒＋受監護人）</label>
      <input type="number" id="rent-members" class="form-control" value="2" min="1" max="10">
    </div>
    <div class="form-group">
      <label for="rent-income">家庭每月總所得（採計年度綜所稅各類所得總額÷12；系統再除以家庭人數算每人月均，勿填每人金額；NT$）</label>
      <input type="number" id="rent-income" class="form-control" value="85000" min="0" max="400000" step="1000">
    </div>
    <div class="form-group">
      <label for="rent-vulnerable">經濟／社會弱勢身分（與婚育加碼複合適用：第1級由此判定、倍數擇高）</label>
      <select id="rent-vulnerable" class="form-control">
        <option value="" selected>無</option>
        <option value="low_income">低收入戶（1.4 倍）</option>
        <option value="mid_low_income">中低收入戶（1.4 倍）</option>
        <option value="social_vulnerable">社會弱勢（身心障礙／原住民／65歲以上・1.2 倍）</option>
      </select>
    </div>
    <div class="form-group">
      <label for="rent-minor-children">未成年子女總人數（新生兒倍數以總人數計）</label>
      <input type="number" id="rent-minor-children" class="form-control" value="0" min="0" max="10">
    </div>
    <div class="form-group">
      <label for="rent-newborn-children">其中 2026 年起出生新生兒人數</label>
      <input type="number" id="rent-newborn-children" class="form-control" value="0" min="0" max="10">
    </div>
    <div class="form-group" style="margin-bottom:0;">
      <label for="rent-actual">契約實際每月房租金額（NT$）</label>
      <input type="number" id="rent-actual" class="form-control" value="16000" min="2000" max="80000" step="500"></div><div class="form-group" style="margin-bottom:0;"><label for="rent-same-address-area">同一地址稅籍面積（㎡，同址上限小試算）</label><input type="number" id="rent-same-address-area" class="form-control" value="41.28" min="0" step="0.01"><p id="rent-same-address-result" style="font-size:0.83rem;margin:0.4rem 0 0;">同址上限＝稅籍面積÷6.88，無條件捨去；例：41.28㎡÷6.88＝6 戶。</p>
    </div>
  </div>
  <div class="result-panel">
    <div class="result-highlight">
      <div class="label" id="res-rent-status">資格檢核中...</div>
      <div class="big-num" id="res-rent-monthly">NT$ -- /月</div>
      <div class="label" id="res-rent-annual">一年共補貼 NT$ --</div>
    </div>
    <div class="stat-row"><span>該縣市適用基礎級距額度</span><span class="stat-val" id="res-rent-base">--</span></div>
    <div class="stat-row"><span>身分加碼倍數</span><span class="stat-val" style="color:var(--amber);" id="res-rent-mult">--</span></div>
    <div class="stat-row"><span>折抵補貼後・實際自付房租</span><span class="stat-val" style="color:var(--primary);" id="res-rent-net">--</span></div>
    <p style="font-size:0.83rem;color:var(--text-muted);margin:14px 0 0;">
      📌 資格但書：須年滿 18 歲、國內設有戶籍、家庭成員均無自有房屋、未接受其他住宅協助、出租人非家庭成員或直系親屬，且租賃房屋須為合法住宅（具房屋稅籍＋已保存登記或合法證明＋住家用稅率或用途含住／農舍／套房／公寓／宿舍）。115 年度受理至 2026/12/31 17:00；116 年度受理期間：2027/1/1 09:00 至 2027/12/31 17:00，隨到隨辦，計畫戶數 74 萬戶；舊戶 115 年 8~12 月續領不適用新制、116 年起適用；2027 年新申請所得年度依公告（暫以 114 年度稅籍推估）；2027 年新制所得門檻已更新，並新增同一地址核定戶數上限（稅籍面積÷6.88，無條件捨去；例：41.28㎡÷6.88＝6 戶）。線上申請免房東同意。
    </p>
  </div>
</div>"""

    def widget_childcare_calc(self) -> str:
        return """
<div class="calc-wrapper" id="childcare-calc-app">
  <div class="card">
    <h2 style="margin-top:0;color:var(--primary-dark);">👶 輸入寶寶胎次與照顧方式</h2>
    <div class="form-group">
      <label for="cc-order">寶寶是家中第幾胎？</label>
      <select id="cc-order" class="form-control">
        <option value="1" selected>第 1 胎</option>
        <option value="2">第 2 胎（每月加發 1,000 元）</option>
        <option value="3">第 3 胎以上（每月加發 2,000 元）</option>
      </select>
    </div>
    <div class="form-group">
      <label for="cc-mode">照顧與送托方式（育兒津貼 0～未滿 6 歲；托育補助未滿 2 歲、延至未滿 3 歲）</label>
      <select id="cc-mode" class="form-control">
        <option value="self_care">自己帶／阿公阿嬤帶／一般私托（領育兒津貼）</option>
        <option value="public">公設民營托嬰中心／公共托育家園</option>
        <option value="quasi_public" selected>準公共化保母／準公共托嬰中心</option>
      </select>
    </div>
    <div class="form-group">
      <label for="cc-income-status">家庭身分（托育補助弱勢加發）</label>
      <select id="cc-income-status" class="form-control">
        <option value="none" selected>一般戶</option>
        <option value="mid_low">中低收入戶（托育補助每月加發 2,000 元）</option>
        <option value="low">低收入戶／弱勢家庭（托育補助每月加發 4,000 元）</option>
      </select>
    </div>
    <div class="form-group">
      <label for="cc-salary">請假父或母月薪（估算育嬰留停津貼：前 6 個月平均投保薪資 8 成，最高 40,480 元）</label>
      <input type="number" id="cc-salary" class="form-control" value="44000" min="29500" max="150000" step="1000">
    </div>
    <div class="form-group">
      <label for="cc-months">預計整月育嬰留停月數（雙親各領滿6個月再各加3個月、每人最長 9 個月，合計 18 個月）</label>
      <input type="number" id="cc-months" class="form-control" value="6" min="0" max="9">
    </div>
    <div class="form-group" style="margin-bottom:0;">
      <label for="cc-days">🆕 2027 育兒假「以日申請」天數（每名子女上限 60 日，屬同一津貼額度、與整月不另行疊加）</label>
      <input type="number" id="cc-days" class="form-control" value="10" min="0" max="60">
    </div>
  </div>
  <div class="result-panel">
    <div class="result-highlight">
      <div class="label">每月固定入帳育兒／托育補助</div>
      <div class="big-num" id="res-cc-monthly">NT$ -- /月</div>
      <div class="label" id="res-cc-annual">每年領取 NT$ --</div>
    </div>
    <div class="stat-row"><span>整月育嬰留停津貼（前6個月平均投保薪資 80%，最高 40,480；需就保年資合計滿6個月、子女未滿9歲，雙親各領滿6個月再各加3個月）</span><span class="stat-val" id="res-cc-leave-m">--</span></div>
    <div class="stat-row"><span>🆕 育兒假「以日請假」津貼試算</span><span class="stat-val" style="color:var(--amber);" id="res-cc-daily">--</span></div>
    <div class="stat-row"><span>自己帶育兒津貼對照</span><span class="stat-val">第1胎 $5,000 / 第2胎 $6,000 / 第3胎 $7,000</span></div>
    <div class="stat-row"><span>生育給付（2026 起）</span><span class="stat-val">每胎合計 10 萬元；產假 14 週（前8週強制、後6週可自願銷假）・陪產檢及陪產假合計 14 日・產檢假 7 日・育嬰留停至子女未滿9歲（總上限2年）</span></div>
    <div class="stat-row"><span>準公共保母／托嬰補助對照（一般戶）</span><span class="stat-val">第1胎 $13,000 / 第2胎 $14,000 / 第3胎 $15,000</span></div>
  </div>
</div>"""

    def widget_mortgage_calc(self, preset_wan: int = 1000) -> str:
        return f"""
<div class="calc-wrapper" id="mortgage-calc-app">
  <div class="card">
    <h2 style="margin-top:0;color:var(--primary-dark);">🏡 輸入房貸金額與還款計畫</h2>
    <div class="form-group">
      <label for="mg-wan">貸款總金額（單位：萬元）</label>
      <input type="number" id="mg-wan" class="form-control" value="{preset_wan}" min="50" max="10000" step="50">
    </div>
    <div class="form-group">
      <label for="mg-years">貸款年限</label>
      <select id="mg-years" class="form-control">
        <option value="20">20 年期（總利息最省）</option>
        <option value="30" selected>30 年期（主流首購標準）</option>
        <option value="40">40 年期（月付金最低・減輕現金流壓力）</option>
      </select>
    </div>
    <div class="form-group">
      <label for="mg-rate">房貸年利率（%）— 青安前3年補貼後 1.9%（2026-12-23起），第4-6年 2.025/2.15/2.275%，第7年起 2.4%（機動）</label>
      <input type="number" id="mg-rate" class="form-control" value="1.9" min="1.0" max="8.0" step="0.025">
    </div>
    <div class="form-group">
      <label for="mg-grace">只繳息不還本「寬限期」年數</label>
      <select id="mg-grace" class="form-control">
        <option value="0" selected>0 年（不使用寬限期）</option>
        <option value="2">2 年寬限期</option>
        <option value="3">3 年寬限期</option>
        <option value="5">5 年寬限期（新青安最高上限）</option>
      </select>
    </div>
    <div class="form-group" style="margin-bottom:0;">
      <label for="mg-extra">💡 模擬每月「順手多還本金」金額（NT$）</label>
      <input type="number" id="mg-extra" class="form-control" value="3000" min="0" max="100000" step="1000">
    </div>
  </div>
  <div class="result-panel">
    <div class="result-highlight">
      <div class="label" id="res-mg-grace">本息平均攤還月付金</div>
      <div class="big-num" id="res-mg-pmt">NT$ -- /月</div>
      <div class="label" id="res-mg-income">建議家庭月收 ≥ NT$ --</div>
    </div>
    <div class="stat-row"><span>整筆貸款期間總利息支出（以所選利率全程不變估算；青安補貼退場後實際總息將更高）</span><span class="stat-val" id="res-mg-interest">--</span></div>
    <p style="font-size:0.83rem;color:var(--text-muted);margin:14px 0 0;">📌 青安3.0（申辦期間 2026/8/1–2029/7/31）：額度一般最高 1,000 萬、新婚（申請日前 2 年內結婚登記）1,200 萬、育有未成年子女 1,500 萬；最高 8 成、年限最長 40 年、寬限期最長 5 年、一生限貸 1 次；申貸時未滿 50 歲且年齡＋年限 ≤80、本人年所得 200 萬以下、本人／配偶／未成年子女均無自有住宅；房價上限臺北 3,500 萬、新北與新竹縣市 2,500 萬、其他縣市 2,000 萬。⚠️ 輸入金額超過適用額度／成數／房價上限時，超出部分不能套青安利率，須搭一般房貸，本試算僅供金額示意。一般房貸對照利率為試算示意、非即時報價，實際依銀行核貸。提前還款模擬假設利率全程不變；實際可能有綁約違約金，請先確認合約。</p>
    <div class="stat-row"><span>✨ 每月多還本金幫你省下的利息</span><span class="stat-val" style="color:var(--primary);" id="res-mg-saved">--</span></div>
  </div>
</div>"""

    # ---- Full Page Renderers ----

    def render_home_page(
        self,
        updates: list[dict[str, Any]],
        pseo_pages: dict[str, list[dict[str, Any]]],
    ) -> str:
        persona = self.persona_cfg["persona"]
        updates_cards = "".join(
            f"""
    <article class="card">
      <span class="badge-green">{esc(u['category'])}</span>
      <small style="color:var(--text-muted);margin-left:8px;">{esc(u['date'])}</small>
      <h3 style="margin:10px 0 8px;font-size:1.08rem;color:var(--primary-dark);">{esc(u['title'])}</h3>
      <p style="font-size:0.92rem;color:var(--text-muted);margin:0 0 14px;">{esc(u['summary'])}</p>
      <a href="{self.url(u['related_tool_url'])}" class="btn-outline">👉 前往{esc(u['related_tool_name'])}</a>
    </article>"""
            for u in updates[:4]
        )

        sal_chips = "".join(
            f'<a class="chip" href="{self.url(p["url"])}">月薪 {fmt_nt(p["preset_salary"])} 實領</a>'
            for p in pseo_pages["salary"][::6][:10]
        )
        rent_chips = "".join(
            f'<a class="chip" href="{self.url(p["url"])}">{esc(p["county"]["name"])}租屋補助</a>'
            for p in pseo_pages["rent"][:10]
        )
        mg_chips = "".join(
            f'<a class="chip" href="{self.url(p["url"])}">房貸 {p["loan_wan"]} 萬月繳</a>'
            for p in pseo_pages["mortgage"][::5][:9]
        )

        body = f"""
<section class="hero">
  <div class="container">
    <div class="hero-card">
      <div>
        <span class="hero-tag">✨ 2026-2027 台灣最新法規同步更新</span>
        <h1>別讓複雜公文吃掉你的家庭預算，阿算幫你一鍵算清楚！</h1>
        <p>{esc(self.persona_cfg['site_subtitle'])}</p>
        <div style="display:flex;gap:12px;flex-wrap:wrap;">
          <a href="{self.url('/tools/salary-calculator/')}" class="btn-primary" style="background:#FDE68A;color:#114634 !important;">🧮 立即算薪資實領</a>
          <a href="{self.url('/tools/rent-subsidy/')}" class="btn-primary" style="background:rgba(255,255,255,0.18);">🏠 30 秒查租屋補助</a>
        </div>
      </div>
      <div class="persona-box">
        <div class="persona-header">
          <div class="persona-avatar">{esc(persona['avatar_emoji'])}</div>
          <div>
            <strong>關於站長「{esc(persona['name'])}」</strong>
            <div style="font-size:0.82rem;opacity:0.85;">{esc(persona['role'])}</div>
          </div>
        </div>
        <p style="font-size:0.88rem;margin:0;line-height:1.55;">{esc(persona['bio_short'])}</p>
      </div>
    </div>

    <h2 class="section-title">🛠️ 四大台灣家庭必備精算工具</h2>
    <div class="grid-2">
      <a href="{self.url('/tools/salary-calculator/')}" class="card tool-card">
        <div>
          <span class="badge-amber">2026 / 2027 雙模式</span>
          <h3 style="margin:10px 0 8px;color:var(--primary-dark);">💰 薪資實領＆勞健保勞退節稅精算機</h3>
          <p style="color:var(--text-muted);font-size:0.93rem;">自動對照最新 29,500／30,900 元級距表，一秒算出勞健保自付額、眷屬健保上限，以及勞退自提 6% 幫你少繳多少所得稅。</p>
        </div>
        <span style="font-weight:700;color:var(--primary);">開始試算薪水 →</span>
      </a>
      <a href="{self.url('/tools/rent-subsidy/')}" class="card tool-card">
        <div>
          <span class="badge-green">婚育加碼擇高・最高 3 倍</span>
          <h3 style="margin:10px 0 8px;color:var(--primary-dark);">🏠 300 億中央擴大租金補貼資格試算機</h3>
          <p style="color:var(--text-muted);font-size:0.93rem;">收錄全台 22 縣市一般 3 倍／婚育 3.5 倍所得門檻與分級表！免房東同意，雙薪與育兒小家庭 30 秒確認每月可領多少補助。</p>
        </div>
        <span style="font-weight:700;color:var(--primary);">檢查縣市補助金額 →</span>
      </a>
      <a href="{self.url('/tools/childcare-calculator/')}" class="card tool-card">
        <div>
          <span class="badge-green">2027 育兒新制</span>
          <h3 style="margin:10px 0 8px;color:var(--primary-dark);">👶 0-6 歲育兒津貼・托育補助・育嬰留停試算</h3>
          <p style="color:var(--text-muted);font-size:0.93rem;">一次比對自己帶（5,000~7,000）、公托與準公共保母（一般戶最高 15,000，弱勢另有加發）補助，以及 2027 育兒假60日、留停至未滿9歲的 8 成薪津貼（最高40,480）。</p>
        </div>
        <span style="font-weight:700;color:var(--primary);">試算育兒補助 →</span>
      </a>
      <a href="{self.url('/tools/mortgage-calculator/')}" class="card tool-card">
        <div>
          <span class="badge-amber">買房＆轉貸減壓</span>
          <h3 style="margin:10px 0 8px;color:var(--primary-dark);">🏡 房貸月付金・新青安 vs 提前還款省息試算</h3>
          <p style="color:var(--text-muted);font-size:0.93rem;">完整試算 20/30/40 年期月繳金額、寬限期結束後跳升幅度，以及每個月順手多還 3,000 元能幫家庭省下幾十萬利息。</p>
        </div>
        <span style="font-weight:700;color:var(--primary);">試算房貸月付金 →</span>
      </a>
    </div>

    <h2 class="section-title">📢 阿算定期整理：最新補助與省錢情報</h2>
    <div class="grid-2">{updates_cards}</div>

    {self.render_offers('salary')}

    <h2 class="section-title">🔎 熱門快速查詢索引（點選直接看試算表）</h2>
    <h3 style="font-size:1rem;margin:10px 0 6px;">各月薪實領與勞健保速查</h3>
    <div class="chip-list">{sal_chips}<a class="chip" href="{self.url('/directory/#salary')}">查看全部 67 個月薪級距 →</a></div>
    <h3 style="font-size:1rem;margin:10px 0 6px;">全台 22 縣市租金補貼速查</h3>
    <div class="chip-list">{rent_chips}<a class="chip" href="{self.url('/directory/#rent')}">查看全部 22 縣市 →</a></div>
    <h3 style="font-size:1rem;margin:10px 0 6px;">各總價房貸月付金速查</h3>
    <div class="chip-list">{mg_chips}<a class="chip" href="{self.url('/directory/#mortgage')}">查看全部 46 種房貸金額 →</a></div>
  </div>
</section>"""
        return self.render_layout(
            title=f"{self.persona_cfg['site_name']}｜{self.persona_cfg['site_tagline']}",
            description=self.persona_cfg["site_subtitle"],
            page_path="/",
            body_html=body,
        )

    def render_hub_tool_page(self, tool_key: str, pseo_pages: dict[str, list[dict[str, Any]]]) -> tuple[str, str]:
        configs = {
            "salary": {
                "path": "/tools/salary-calculator/",
                "title": "2026-2027 台灣薪資實領計算機｜勞保・健保眷屬・勞退自提 6% 節稅一鍵精算",
                "desc": "輸入月薪立即算出 2026（29,500）與 2027（30,900）扣除勞健保後實領薪水、雇主 6% 勞退提撥與自提省稅金額。",
                "h1": "💰 2026-2027 薪資實領＆勞健保勞退節稅精算機",
                "widget": self.widget_salary_calc(42000),
                "tip": "如果你的綜所稅率在 12% 以上，拉動上方「勞退自願提繳」滑桿到 6%，系統會直接算出你明年五月少繳多少稅！",
                "kw": "薪水",
                "chips": [
                    (f"月薪 {fmt_nt(p['preset_salary'])} 實領", p["url"])
                    for p in pseo_pages["salary"]
                ],
                "faqs": pseo_pages["salary"][10]["faqs"],
            },
            "rent": {
                "path": "/tools/rent-subsidy/",
                "title": "2027 租金補貼試算機｜300 億擴大租屋補助・全台 22 縣市門檻與新婚育兒加碼",
                "desc": "30 秒試算你能領多少租屋補助！內建全台 22 縣市最新 3.5 倍所得門檻、單身 1.2 倍、新婚最高 1.5 倍與新生兒最高 3 倍加碼（擇高不疊加）。",
                "h1": "🏠 2027 全台 22 縣市租金補貼＆新婚育兒加碼試算機",
                "widget": self.widget_rent_calc("new-taipei"),
                "tip": "雙薪夫妻跟育兒家庭千萬別自己放棄資格！把家庭總月收除以家庭人數後，所得以最近一年度綜所稅總額除以家庭人數除以 12 計算，低於門檻只是第一關，還須符合無自有房屋、合法住宅等條件；申請不用房東同意。116 年度受理期間：2027/1/1 09:00 至 2027/12/31 17:00，隨到隨辦，計畫戶數 74 萬戶。",
                "kw": "補助",
                "chips": [
                    (f"{p['county']['name']}租金補貼", p["url"])
                    for p in pseo_pages["rent"]
                ],
                "faqs": pseo_pages["rent"][1]["faqs"],
            },
            "childcare": {
                "path": "/tools/childcare-calculator/",
                "title": "2027 育兒津貼・托育補助・育兒假60日育嬰留停津貼試算機",
                "desc": "完整比較 0-6 歲自己帶育兒津貼、公托、準公共保母補助金額，並試算 80% 投保薪資育嬰留停（最高40,480、雙親合計18個月）與育兒假60日津貼。",
                "h1": "👶 0-6 歲育兒津貼・托育補助＆以日育嬰留停精算機",
                "widget": self.widget_childcare_calc(),
                "tip": "2027 起產假14週、陪產檢及陪產假合計14日，育兒假每名子女60日可單日申請，育嬰留停至子女未滿9歲；雙親各領滿6個月津貼再各加3個月，就保年資合計滿6個月即可，照領8成投保薪資（最高40,480）。",
                "kw": "育兒",
                "chips": [
                    (f"月薪 {fmt_nt(p['preset_salary'])} 勞保級距", p["url"])
                    for p in pseo_pages["salary"][:16]
                ],
                "faqs": [
                    {
                        "q": "育兒津貼跟托育補助可以同時領嗎？",
                        "a": "兩者採擇一請領：送托「公托」或「準公共化保母／托嬰中心」領取托育補助（第一胎公托 7,000 元、準公共 13,000 元）；若自己帶、親友帶或送未簽約私托，則領取每月 5,000～7,000 元育兒津貼。",
                    },
                    {
                        "q": "父母請育嬰留職停薪期間，還可以繼續領育兒津貼或托育補助嗎？",
                        "a": "育兒津貼在育嬰留停期間「可以同時繼續領取」！托育補助自 2024 年起已取消不得與育嬰留停津貼同時領取的限制，符合送托條件（未滿 2 歲、延至未滿 3 歲）者可併領；但同一兒童育兒津貼與托育補助仍二擇一。",
                    },
                ],
            },
            "mortgage": {
                "path": "/tools/mortgage-calculator/",
                "title": "2027 房貸月付金試算機｜青安1.9% 40 年期・寬限期跳升・提前還款省息精算",
                "desc": "輸入貸款萬數立即試算 20/30/40 年期每月應繳本息、寬限期前後月付差距，以及每月多還幾千元本金能省下多少總利息。",
                "h1": "🏡 房貸月付金・新青安 vs 一般房貸＆提前還款省息精算機",
                "widget": self.widget_mortgage_calc(1000),
                "tip": "寬限期雖然前幾年輕鬆，但本金完全沒減少！建議拉動上方「模擬每月順手多還本金」輸入 3,000～5,000 元，看看能幫你少付幾十萬利息。",
                "kw": "房貸",
                "chips": [
                    (f"房貸 {p['loan_wan']} 萬月繳試算", p["url"])
                    for p in pseo_pages["mortgage"]
                ],
                "faqs": pseo_pages["mortgage"][12]["faqs"],
            },
        }
        cfg = configs[tool_key]
        chips_html = "".join(
            f'<a class="chip" href="{self.url(u)}">{esc(lbl)}</a>' for lbl, u in cfg["chips"]
        )
        body = f"""
<div class="container" style="padding-top:28px;">
  <nav style="font-size:0.86rem;color:var(--text-muted);margin-bottom:10px;">
    <a href="{self.url('/')}">首頁</a> › <span>{esc(cfg['h1'])}</span>
  </nav>
  <h1 style="margin:0 0 8px;color:var(--primary-dark);">{esc(cfg['h1'])}</h1>
  <p style="margin:0 0 16px;color:var(--text-muted);">{esc(cfg['desc'])}</p>
  {cfg['widget']}
  {self.render_asuan_tip(cfg['tip'], cfg['kw'])}
  {self.render_offers(tool_key)}
  {self.render_faqs(cfg['faqs'])}
  <section>
    <h2 class="section-title">📊 各金額／各縣市一鍵速查表</h2>
    <div class="chip-list">{chips_html}</div>
  </section>
</div>"""
        html_out = self.render_layout(
            title=cfg["title"],
            description=cfg["desc"],
            page_path=cfg["path"],
            body_html=body,
            faqs=cfg["faqs"],
            include_rules_js=True,
        )
        return cfg["path"], html_out

    def render_pseo_page(self, page: dict[str, Any]) -> str:
        cluster = page["cluster"]
        neighbors_html = "".join(
            f'<a class="chip" href="{self.url(n["url"])}">{esc(n["label"])}</a>'
            for n in page["neighbors"]
        )

        if cluster == "salary":
            r26 = page["res_2026"]
            r27 = page["res_2027"]
            dep_rows_html = "".join(
                f"<tr><td>本人＋{d['dependents']} 名眷屬</td>"
                f"<td>NT$ {fmt_nt(d['labor_employee_fee'])}</td>"
                f"<td>NT$ {fmt_nt(d['nhi_employee_fee'])}</td>"
                f"<td><strong>NT$ {fmt_nt(d['net_take_home'])}</strong></td></tr>"
                for d in page["dep_rows"]
            )
            detail_html = f"""
  <h2 class="section-title">📋 月薪 {fmt_nt(page['preset_salary'])} 元：2026 vs 2027 勞健保扣除對照表</h2>
  <div class="table-wrap">
    <table>
      <thead><tr><th>項目</th><th>2026 標準</th><th>2027 現行標準</th></tr></thead>
      <tbody>
        <tr><td>約定月薪</td><td>NT$ {fmt_nt(r26['monthly_salary'])}</td><td>NT$ {fmt_nt(r27['monthly_salary'])}</td></tr>
        <tr><td>對應勞保投保級距（自付額）</td><td>{fmt_nt(r26['labor_bracket'])}（扣 NT$ {fmt_nt(r26['labor_employee_fee'])}）</td><td>{fmt_nt(r27['labor_bracket'])}（扣 NT$ {fmt_nt(r27['labor_employee_fee'])}）</td></tr>
        <tr><td>對應健保投保級距（單身自付額）</td><td>{fmt_nt(r26['nhi_bracket'])}（扣 NT$ {fmt_nt(r26['nhi_employee_fee'])}）</td><td>{fmt_nt(r27['nhi_bracket'])}（扣 NT$ {fmt_nt(r27['nhi_employee_fee'])}）</td></tr>
        <tr><td>雇主依法額外提撥 6% 勞退金</td><td>+ NT$ {fmt_nt(r26['employer_pension'])} /月</td><td>+ NT$ {fmt_nt(r27['employer_pension'])} /月</td></tr>
        <tr><td><strong>每月入帳薪資（單身未自提・未含所得稅預扣）</strong></td><td><strong style="color:var(--primary);">NT$ {fmt_nt(r26['net_take_home'])}</strong></td><td><strong style="color:var(--primary);">NT$ {fmt_nt(r27['net_take_home'])}</strong></td></tr>
      </tbody>
    </table>
  </div>
  <h2 class="section-title">👨‍👩‍👧 依附眷屬人數對實領薪資之影響（2027 標準）</h2>
  <div class="table-wrap">
    <table>
      <thead><tr><th>投保人數狀況</th><th>勞保自付額</th><th>健保自付總額</th><th>每月實領入帳</th></tr></thead>
      <tbody>{dep_rows_html}</tbody>
    </table>
  </div>"""
            widget_html = self.widget_salary_calc(page["preset_salary"])
            hub_link = ("💰 薪資實領總計算機", "/tools/salary-calculator/")

        elif cluster == "rent":
            c = page["county"]
            scen_rows = "".join(
                f"<tr><td>{esc(s['label'])}</td><td>第 {s['tier_used']} 級（${fmt_nt(s['base_subsidy'])}）</td>"
                f"<td>{s['multiplier']} 倍</td>"
                f"<td><strong style='color:var(--primary);'>NT$ {fmt_nt(s['monthly_subsidy'])} /月</strong></td>"
                f"<td>NT$ {fmt_nt(s['annual_subsidy'])} /年</td></tr>"
                for s in page["scenarios"]
            )
            ceil_rows = "".join(
                f"<tr><td>家庭成員 {fc['members']} 人</td>"
                f"<td>全家月收 &lt; NT$ {fmt_nt(fc['max_3x'])} 元</td>"
                f"<td><strong style='color:var(--primary);'>全家月收 &lt; NT$ {fmt_nt(fc['max_total_income'])} 元</strong></td></tr>"
                for fc in page["family_income_ceilings"]
            )
            detail_html = f"""
  <h2 class="section-title">📋 {esc(c['name'])}各類家庭與婚育加碼實領金額表（核心市區標準）</h2>
  <div class="table-wrap">
    <table>
      <thead><tr><th>申請身分情境</th><th>適用基礎級距</th><th>加碼倍數</th><th>每月可領補貼</th><th>全年總補貼</th></tr></thead>
      <tbody>{scen_rows}</tbody>
    </table>
  </div>
  <h2 class="section-title">✅ {esc(c['name'])}家庭總月收合格門檻對照（一般 3 倍 vs 婚育放寬 3.5 倍）</h2>
  <div class="table-wrap">
    <table>
      <thead><tr><th>家庭人數</th><th>一般／單身戶上限（3倍）</th><th>新婚／育兒家庭放寬上限（3.5倍）</th></tr></thead>
      <tbody>{ceil_rows}</tbody>
    </table>
  </div>"""
            widget_html = self.widget_rent_calc(c["slug"])
            hub_link = ("🏠 全台租金補貼總計算機", "/tools/rent-subsidy/")

        else:  # mortgage
            wan = page["loan_wan"]
            m_rows = "".join(
                f"<tr><td><strong>{r['years']} 年期（{r['years']*12} 期）</strong></td>"
                f"<td><strong style='color:var(--primary);'>NT$ {fmt_nt(r['youth']['monthly_pay'])}</strong><br><small>總息 ${fmt_nt(r['youth']['total_interest'])}</small></td>"
                f"<td>NT$ {fmt_nt(r['bank']['monthly_pay'])}<br><small>總息 ${fmt_nt(r['bank']['total_interest'])}</small></td>"
                f"<td>NT$ {fmt_nt(r['stress']['monthly_pay'])}<br><small>建議家庭月收 ≥ ${fmt_nt(r['youth']['recommended_family_income'])}</small></td></tr>"
                for r in page["matrix_rows"]
            )
            detail_html = f"""
  <h2 class="section-title">📋 房貸 {wan:,} 萬元：20／30／40 年期月付金與總利息對照表</h2>
  <div class="table-wrap">
    <table>
      <thead>
        <tr>
          <th>貸款年限</th>
          <th>青安3.0前3年利率 {page['youth_rate']}% 月繳</th>
          <th>一般利率 {page['bank_rate']}% 月繳</th>
          <th>升息壓力測試 2.75% 月繳</th>
        </tr>
      </thead>
      <tbody>{m_rows}</tbody>
    </table>
  </div>"""
            widget_html = self.widget_mortgage_calc(wan)
            hub_link = ("🏡 房貸省息總計算機", "/tools/mortgage-calculator/")

        body = f"""
<div class="container" style="padding-top:28px;">
  <nav style="font-size:0.86rem;color:var(--text-muted);margin-bottom:10px;">
    <a href="{self.url('/')}">首頁</a> › <a href="{self.url(hub_link[1])}">{esc(hub_link[0])}</a> › <span>{esc(page['h1'])}</span>
  </nav>
  <h1 style="margin:0 0 8px;color:var(--primary-dark);">{esc(page['h1'])}</h1>
  <p style="margin:0 0 14px;color:var(--text-muted);">{esc(page['meta_description'])}</p>
  {self.render_asuan_tip(page['asuan_tip'], page['manychat_keyword'])}
  {widget_html}
  {detail_html}
  {self.render_offers(page['offer_category'])}
  {self.render_faqs(page['faqs'])}
  <section>
    <h2 class="section-title">🔗 相鄰級距／縣市快速比較</h2>
    <div class="chip-list">{neighbors_html}</div>
  </section>
</div>"""

        return self.render_layout(
            title=page["title"],
            description=page["meta_description"],
            page_path=page["url"],
            body_html=body,
            faqs=page["faqs"],
            include_rules_js=True,
        )

    def render_updates_page(self, updates: list[dict[str, Any]]) -> str:
        items_html = "".join(
            f"""
  <article class="card" style="margin-bottom:18px;">
    <div style="margin-bottom:8px;">
      <span class="badge-green">{esc(u['category'])}</span>
      <small style="color:var(--text-muted);margin-left:8px;">更新日期：{esc(u['date'])}｜來源：{esc(u.get('source_name', '官方公告整理'))}</small>
    </div>
    <h2 style="margin:0 0 10px;font-size:1.25rem;color:var(--primary-dark);">{esc(u['title'])}</h2>
    <p style="margin:0 0 16px;color:var(--text-main);">{esc(u['summary'])}</p>
    <div style="display:flex;gap:12px;flex-wrap:wrap;">
      <a href="{self.url(u['related_tool_url'])}" class="btn-primary">🧮 立即使用：{esc(u['related_tool_name'])}</a>
      <a href="{esc(u.get('source_url', '#'))}" class="btn-outline" target="_blank" rel="noopener">查看主管機關網站 ↗</a>
    </div>
  </article>"""
            for u in updates
        )
        body = f"""
<div class="container" style="padding-top:28px;">
  <h1 style="color:var(--primary-dark);margin:0 0 8px;">📢 台灣家庭補助・勞健保・節稅新制情報室</h1>
  <p style="color:var(--text-muted);margin:0 0 24px;">由阿算定期整理勞動部、國土署與財稅公開資訊，不錯過任何一筆家庭該領的錢！</p>
  {items_html}
  {self.render_offers('rent')}
</div>"""
        return self.render_layout(
            title="最新家庭補助與勞健保新制情報整理",
            description="定期整理台灣最新最低工資、勞健保、300億租金補貼與育兒留停新制懶人包。",
            page_path="/updates/",
            body_html=body,
        )

    def render_directory_page(self, pseo_pages: dict[str, list[dict[str, Any]]]) -> str:
        sal = "".join(f'<a class="chip" href="{self.url(p["url"])}">月薪 {fmt_nt(p["preset_salary"])}</a>' for p in pseo_pages["salary"])
        rent = "".join(f'<a class="chip" href="{self.url(p["url"])}">{esc(p["county"]["name"])}</a>' for p in pseo_pages["rent"])
        mg = "".join(f'<a class="chip" href="{self.url(p["url"])}">房貸 {p["loan_wan"]} 萬</a>' for p in pseo_pages["mortgage"])
        body = f"""
<div class="container" style="padding-top:28px;">
  <h1 style="color:var(--primary-dark);">📚 全站 135+ 家庭精算速查總目錄</h1>
  <p style="color:var(--text-muted);">點選任一月薪級距、縣市或房貸額度，即可直接開啟專屬預計算明細表與互動計算機：</p>
  <h2 class="section-title" id="salary">💰 各月薪實領與勞健保明細（共 {len(pseo_pages['salary'])} 頁）</h2>
  <div class="chip-list">{sal}</div>
  <h2 class="section-title" id="rent">🏠 全台 22 縣市租金補貼與新婚育兒加碼（共 {len(pseo_pages['rent'])} 頁）</h2>
  <div class="chip-list">{rent}</div>
  <h2 class="section-title" id="mortgage">🏡 各總價房貸 20/30/40 年期月付金（共 {len(pseo_pages['mortgage'])} 頁）</h2>
  <div class="chip-list">{mg}</div>
</div>"""
        return self.render_layout(
            title="全站 135+ 薪資・租屋補助・房貸試算速查總目錄",
            description="《算算日子 SuanSuan》全站月薪實領、22縣市租金補貼與房貸月付金速查總整理。",
            page_path="/directory/",
            body_html=body,
        )

    def render_bio_links_page(self) -> str:
        """生成 IG / Threads 個人簡介專屬免費高轉換導購頁 (/links/)。"""
        persona = self.persona_cfg["persona"]
        links = self.monetization_cfg.get("featured_bio_links", [])
        btns = []
        for item in links:
            href = self.url(item["url"]) if item.get("is_internal") else item["url"]
            rel = "" if item.get("is_internal") else ' target="_blank" rel="sponsored noopener"'
            btns.append(f"""
    <a href="{esc(href)}" class="bio-link-btn"{rel}>
      <span class="bio-emoji">{esc(item['emoji'])}</span>
      <span style="flex:1;">
        <span class="badge-amber" style="margin-bottom:4px;">{esc(item['badge'])}</span>
        <span class="bio-link-title">{esc(item['title'])}</span>
        <span class="bio-link-sub">{esc(item['subtitle'])}</span>
      </span>
    </a>""")

        kw_pills = "".join(
            f'<span class="badge-green" style="margin:3px;">留言「{esc(v["keyword"])}」</span>'
            for v in self.persona_cfg.get("manychat_keywords", {}).values()
        )

        body = f"""
<div class="bio-page">
  <div class="bio-profile">
    <div class="bio-avatar">{esc(persona['avatar_emoji'])}</div>
    <h1 style="margin:0 0 4px;font-size:1.38rem;color:var(--primary-dark);">{esc(self.persona_cfg['site_name'])}</h1>
    <div style="font-weight:700;color:var(--primary);font-size:0.9rem;margin-bottom:8px;">{esc(persona['name'])}｜{esc(persona['role'])}</div>
    <p style="font-size:0.86rem;color:var(--text-muted);margin:0 0 12px;">
      幫台灣小家庭把勞健保、租屋育兒補助、房貸省息一塊一塊算清楚！👇 點下方免費試算：
    </p>
    <div>{kw_pills}</div>
  </div>
  {''.join(btns)}
  <div style="text-align:center;margin-top:20px;">
    <a href="{self.url('/')}" class="btn-outline">🏠 進入《算算日子》完整網站首頁</a>
  </div>
</div>"""
        return self.render_layout(
            title=f"{self.persona_cfg['site_name']}｜IG 試算工具與精選優惠傳送門",
            description="阿算幫大家整理好的四大免費家庭精算機與高利活存、省錢信用卡懶人包傳送門。",
            page_path="/links/",
            body_html=body,
            minimal_bio_mode=True,
        )

    def render_ig_studio_page(self, card_packs: list[dict[str, Any]]) -> str:
        """IG 1080x1350 輪播圖卡預覽與一鍵轉存高清 PNG 工作台 (/ig-studio/)。"""
        packs_html = []
        for p in card_packs:
            slides_html = "".join(
                f"""
      <div class="card" style="padding:14px;text-align:center;">
        <img src="{self.url(s['web_path'])}" alt="{esc(s['label'])}" style="width:100%;border-radius:10px;border:1px solid var(--border);" data-svg-slide="{esc(p['pack_id'])}-{s['index']}">
        <div style="margin-top:10px;display:flex;justify-content:space-between;align-items:center;">
          <small style="font-weight:700;">第 {s['index']} 頁：{esc(s['label'])}</small>
          <button type="button" class="btn-outline" style="padding:5px 10px;font-size:0.8rem;" onclick="downloadSvgAsPng('{self.url(s['web_path'])}', '{esc(p['pack_id'])}-slide-{s['index']}.png')">⬇️ 下載 PNG</button>
        </div>
      </div>"""
                for s in p["slides"]
            )
            packs_html.append(f"""
  <section class="card" style="margin-bottom:28px;">
    <span class="badge-amber">ManyChat 觸發關鍵字：{esc(p['keyword'])}</span>
    <h2 style="margin:8px 0 12px;color:var(--primary-dark);">{esc(p['title'])}</h2>
    <div class="grid-2" style="grid-template-columns:repeat(auto-fit, minmax(220px, 1fr));">{slides_html}</div>
    <div style="margin-top:18px;">
      <label style="font-weight:700;display:block;margin-bottom:6px;">📝 自動產出之 IG 貼文文案（含 ManyChat 留言導購引導語）：</label>
      <textarea class="form-control" rows="6" readonly onclick="this.select()">{esc(p['caption'])}</textarea>
    </div>
  </section>""")

        converter_js = """
<script>
function downloadSvgAsPng(svgUrl, filename) {
  fetch(svgUrl)
    .then(function(r) { return r.text(); })
    .then(function(svgText) {
      var blob = new Blob([svgText], {type: 'image/svg+xml;charset=utf-8'});
      var url = URL.createObjectURL(blob);
      var img = new Image();
      img.onload = function() {
        var canvas = document.createElement('canvas');
        canvas.width = 1080;
        canvas.height = 1350;
        var ctx = canvas.getContext('2d');
        ctx.drawImage(img, 0, 0, 1080, 1350);
        URL.revokeObjectURL(url);
        var a = document.createElement('a');
        a.download = filename;
        a.href = canvas.toDataURL('image/png');
        a.click();
      };
      img.src = url;
    });
}
</script>"""

        body = f"""
<div class="container" style="padding-top:28px;">
  <h1 style="color:var(--primary-dark);margin:0 0 8px;">📸 《算算日子》IG 1080×1350 輪播圖卡自動化工作台</h1>
  <p style="color:var(--text-muted);margin:0 0 24px;">
    系統已自動依阿算人設排好 4:5 滿版比例知識圖卡與 ManyChat 導購文案！點擊「下載 PNG」即可一鍵存成 1080×1350 高清圖檔發 IG，或由 <code>scripts/broadcast.py</code> 自動透過 Instagram Graph API 排程發布。
  </p>
  {''.join(packs_html) if packs_html else '<p>尚未生成圖卡，請執行 <code>python scripts/generate_ig_cards.py</code>。</p>'}
</div>
{converter_js}"""
        return self.render_layout(
            title="IG 1080x1350 圖卡工作台與自動文案預覽",
            description="《算算日子 SuanSuan》Instagram 自動化輪播圖卡與導購文案中心。",
            page_path="/ig-studio/",
            body_html=body,
        )

    def render_guide_page(self, guide: dict[str, Any]) -> str:
        """生成站內高轉換排行榜與省錢懶人包專頁 (/guides/...)。"""
        items_html = []
        for item in guide.get("items", []):
            items_html.append(f"""
  <div class="offer-card" style="margin-bottom:18px;">
    <div>
      <span class="badge-green">{esc(item['rank'])}</span>
      <h2 style="margin:8px 0 6px;font-size:1.25rem;color:var(--primary-dark);">{esc(item['name'])}</h2>
      <div class="offer-highlight" style="margin-bottom:8px;">✨ {esc(item['highlight'])}</div>
      <p style="margin:0;">👨‍👩‍👧 <strong>適合誰：</strong>{esc(item['fit_for'])}</p>
    </div>
    <div>
      <a href="{esc(item['url'])}" class="btn-primary" target="_blank" rel="sponsored noopener">{esc(item['cta_text'])}</a>
    </div>
  </div>""")

        body = f"""
<div class="container" style="padding-top:28px;">
  <nav style="font-size:0.86rem;color:var(--text-muted);margin-bottom:10px;">
    <a href="{self.url('/')}">首頁</a> › <a href="{self.url('/links/')}">IG 精選傳送門</a> › <span>{esc(guide['title'])}</span>
  </nav>
  <span class="badge-amber">{esc(guide['badge'])}</span>
  <h1 style="margin:8px 0 8px;color:var(--primary-dark);">{esc(guide['title'])}</h1>
  <p style="margin:0 0 6px;font-size:1.05rem;color:var(--text-muted);">{esc(guide['subtitle'])}</p>
  <p style="margin:0 0 18px;font-size:0.85rem;color:var(--text-muted);">整理更新日期：2027-01-01｜排序依阿算設定的家庭用途（開戶禮條件、活儲上限與期限、跨轉免手續費次數、分帳便利性）主觀整理，非官方評比；各銀行活動金額、利率與期限以官方公告為準。</p>
  {self.render_asuan_tip(guide['intro'], '補助')}
  <section style="margin-top:24px;">
    {''.join(items_html)}
  </section>
  <div style="margin-top:28px;display:flex;gap:12px;flex-wrap:wrap;">
    <a href="{self.url('/tools/salary-calculator/')}" class="btn-outline">💰 回去算薪資實領</a>
    <a href="{self.url('/tools/rent-subsidy/')}" class="btn-outline">🏠 回去算租金補貼</a>
    <a href="{self.url('/links/')}" class="btn-outline">📲 返回 IG 傳送門總覽</a>
  </div>
</div>"""
        return self.render_layout(
            title=guide["title"],
            description=guide["subtitle"],
            page_path=guide["path"],
            body_html=body,
        )

    def render_404_page(self) -> str:
        body = f"""
<div class="container" style="padding:60px 20px;text-align:center;">
  <div style="font-size:3.5rem;">🧮</div>
  <h1 style="color:var(--primary-dark);">這頁算式搬家囉！讓阿算帶你回精算室</h1>
  <p style="color:var(--text-muted);margin-bottom:24px;">請點選下方最受歡迎的家庭免費試算工具：</p>
  <div style="display:flex;gap:12px;justify-content:center;flex-wrap:wrap;">
    <a href="{self.url('/tools/salary-calculator/')}" class="btn-primary">💰 薪資實領計算機</a>
    <a href="{self.url('/tools/rent-subsidy/')}" class="btn-primary">🏠 租金補貼試算機</a>
    <a href="{self.url('/links/')}" class="btn-outline">📲 IG 熱門連結傳送門</a>
  </div>
</div>"""
        return self.render_layout(
            title="找不到頁面｜算算日子 SuanSuan",
            description="返回算算日子首頁使用免費家庭理財與補助試算工具。",
            page_path="/404.html",
            body_html=body,
        )
