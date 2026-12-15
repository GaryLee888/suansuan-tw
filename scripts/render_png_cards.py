"""將 4 大精算主題直接渲染為 1080x1350 高清繁體中文 PNG 輪播圖卡（Windows 內建 System.Drawing 零依賴極速引擎）。"""

from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any

from src.calculators import calculate_mortgage, calculate_rent_subsidy, calculate_salary, load_rules

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
DIST_DIR = ROOT_DIR / "dist"


def fmt_nt(val: int | float) -> str:
    return f"{int(round(val)):,}"


def build_slides_spec() -> list[dict[str, Any]]:
    rules = load_rules()
    persona_cfg = json.loads((DATA_DIR / "persona_config.json").read_text(encoding="utf-8"))
    updates_cfg = json.loads((DATA_DIR / "latest_updates.json").read_text(encoding="utf-8"))
    handle = persona_cfg["social_accounts"]["instagram_handle"]
    latest = updates_cfg["items"][0]

    sal_rows = []
    for s in (30900, 36000, 42000, 50000, 60000, 75000):
        r = calculate_salary(s, year="2026", rules=rules)
        sal_rows.append([f"NT$ {fmt_nt(s)}", f"-${fmt_nt(r['total_deduction'])}", f"NT$ {fmt_nt(r['net_take_home'])}"])

    rent_rows = []
    for slug in ("taipei", "new-taipei", "taoyuan", "taichung", "tainan", "kaohsiung"):
        rw = calculate_rent_subsidy(slug, 2, 70000, "newlywed_2yr", 20000, rules=rules)
        rk = calculate_rent_subsidy(slug, 3, 80000, "newlywed_with_1_child", 22000, rules=rules)
        rent_rows.append([rw["county_name"], f"新婚 ${fmt_nt(rw['monthly_subsidy'])}", f"婚育 ${fmt_nt(rk['monthly_subsidy'])}"])

    mg_rows = []
    for w in (800, 1000, 1200, 1500, 1800, 2000):
        m30 = calculate_mortgage(loan_wan=w, years=30, annual_rate_pct=1.775, extra_monthly_pay=3000)
        mg_rows.append([f"{w:,} 萬房貸", f"${fmt_nt(m30['monthly_pay'])}/月", f"省息 ${fmt_nt(m30['interest_saved_by_extra'])}"])

    return [
        {
            "pack_id": "salary-2026-guide",
            "slides": [
                {"type": "cover", "tag": "2026-2027 最新精算", "lines": ["月薪 3萬 到 7萬5", "扣完勞健保", "實領多少錢？"], "sub": "附：一招把被扣的勞健保費靠活存利息賺回來！", "handle": handle},
                {"type": "table", "header": "單身無眷屬・每月實領速查表", "cols": ["約定月薪", "勞健保自付", "每月實領入帳"], "rows": sal_rows, "note": "2027 元旦起最低工資調升至 30,900 元！"},
                {"type": "tips", "title": "領薪水必檢查這 3 件事", "bullets": [
                    ["1. 檢查勞退 6% 有沒有被內扣", "雇主提撥的 6% 退休金依法必須外加，從本薪扣是違法的！"],
                    ["2. 超過 3 口眷屬健保免費", "同一位被保險人依附眷屬超過 3 人時，第 4 口起健保費 0 元！"],
                    ["3. 薪轉順手轉高利數位帳戶", "緊急預備金放 3.5% 高利活存，一年無腦多領 3,000 元買菜金。"],
                ]},
                {"type": "cta", "kw": "薪水", "tool": "2026-2027 薪資實領＆勞退節稅計算機", "bonus": "2026 高利活存數位帳戶開戶禮排行", "handle": handle},
            ],
        },
        {
            "pack_id": "rent-subsidy-2026",
            "slides": [
                {"type": "cover", "tag": "免房東同意・線上申請", "lines": ["雙薪家庭也能領！", "2026 租金補貼", "新婚育兒大加碼"], "sub": "最高一年幫家裡省下超過 8 萬元房租！", "handle": handle},
                {"type": "table", "header": "六都每月補貼（新婚 vs 新婚+1寶）", "cols": ["租屋縣市", "新婚 1.5 倍", "新婚＋1寶加碼"], "rows": rent_rows, "note": "全台 22 縣市完整資格可至阿算試算機一鍵查詢！"},
                {"type": "tips", "title": "2026 申請租屋補助 3 大關鍵", "bullets": [
                    ["1. 所得看『全家平均』不是看總額", "夫妻月收加總除以包含小孩人數，多數雙薪小家庭都合格！"],
                    ["2. 確認租屋處為『合法住宅』", "頂樓加蓋與違章建築不予補貼，簽約前先確認有合法稅籍。"],
                    ["3. 水電費順手綁高回饋信用卡", "領補助同時把台電水費改用行動支付扣款，再省 3.8%~5%！"],
                ]},
                {"type": "cta", "kw": "補助", "tool": "全台 22 縣市租金補貼＆資格試算機", "bonus": "水電瓦斯生活費最高 5% 回饋神卡清單", "handle": handle},
            ],
        },
        {
            "pack_id": "mortgage-interest-saver",
            "slides": [
                {"type": "cover", "tag": "屋主減壓必存表", "lines": ["房貸每月順手", "多還 3,000 元本金", "竟少繳幾十萬利息！"], "sub": "30 年期實測算給你看，提早好幾年無債一身輕", "handle": handle},
                {"type": "table", "header": "30年期(青安3.0前3年1.775%) 每月多還3千省息表", "cols": ["貸款總額", "原本月付金", "多還3千總省息"], "rows": mg_rows, "note": "越早開始定期定額多還本金，複利省息效果越驚人！"},
                {"type": "tips", "title": "小家庭房貸不踩雷 3 原則", "bullets": [
                    ["1. 月付金控制在家庭月收 1/3 內", "保留現金流應付育兒與醫療，別把寬限期當永久月付金！"],
                    ["2. 高利信貸／卡債優先整合降息", "若有超過 6% 的信貸或循環息，先比較低利轉貸方案減壓。"],
                    ["3. 五月房屋稅善用分期 0 利率卡", "大額稅單用繳稅卡分 6~12 期 0 利率，保護家庭現金流。"],
                ]},
                {"type": "cta", "kw": "房貸", "tool": "房貸 20/30/40 年期＆提前還款省息計算機", "bonus": "低利信貸整合與屋主繳稅神卡指南", "handle": handle},
            ],
        },
        {
            "pack_id": "latest-policy-alert",
            "slides": [
                {"type": "cover", "tag": f"最新情報｜{latest['category']}", "lines": [latest["title"][:12], latest["title"][12:24], latest["title"][24:36]], "sub": f"更新日期：{latest['date']}｜阿算重點整理", "handle": handle},
                {"type": "tips", "title": "這波新制跟你家的關係", "bullets": [
                    ["1. 新制核心重點", latest["summary"][:66]],
                    ["2. 誰最需要馬上檢查？", "雙薪上班族、租屋族與育兒小家庭建議花 30 秒重新試算額度。"],
                    ["3. 免費工具已同步更新", f"阿算已將最新規定寫入【{latest['related_tool_name']}】！"],
                ]},
                {"type": "cta", "kw": latest["manychat_keyword"], "tool": latest["related_tool_name"], "bonus": "阿算精選家庭高利活存與回饋卡排行", "handle": handle},
            ],
        },
    ]


PS_RENDER_SCRIPT = r"""
param([string]$SpecPath, [string]$OutRoot)
Add-Type -AssemblyName System.Drawing

$spec = Get-Content -Raw -Encoding UTF8 $SpecPath | ConvertFrom-Json
$fontName = "Microsoft JhengHei"

function New-BrushHex([string]$hex) {
    return New-Object System.Drawing.SolidBrush([System.Drawing.ColorTranslator]::FromHtml($hex))
}

foreach ($pack in $spec) {
    $packDir = Join-Path $OutRoot $pack.pack_id
    if (!(Test-Path $packDir)) { New-Item -ItemType Directory -Path $packDir -Force | Out-Null }
    $idx = 1
    foreach ($s in $pack.slides) {
        $bmp = New-Object System.Drawing.Bitmap(1080, 1350)
        $g = [System.Drawing.Graphics]::FromImage($bmp)
        $g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
        $g.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::AntiAliasGridFit

        $fTag   = New-Object System.Drawing.Font($fontName, 24, [System.Drawing.FontStyle]::Bold)
        $fHero  = New-Object System.Drawing.Font($fontName, 58, [System.Drawing.FontStyle]::Bold)
        $fH2    = New-Object System.Drawing.Font($fontName, 38, [System.Drawing.FontStyle]::Bold)
        $fSub   = New-Object System.Drawing.Font($fontName, 28, [System.Drawing.FontStyle]::Bold)
        $fBody  = New-Object System.Drawing.Font($fontName, 25, [System.Drawing.FontStyle]::Bold)
        $fSmall = New-Object System.Drawing.Font($fontName, 22, [System.Drawing.FontStyle]::Regular)
        $fGiant = New-Object System.Drawing.Font($fontName, 74, [System.Drawing.FontStyle]::Bold)

        $bDarkG = New-BrushHex "#114634"
        $bMidG  = New-BrushHex "#1B6B50"
        $bSoftG = New-BrushHex "#E6F4EE"
        $bCream = New-BrushHex "#FAF8F5"
        $bWhite = New-BrushHex "#FFFFFF"
        $bGold  = New-BrushHex "#FDE68A"
        $bAmber = New-BrushHex "#FEF3C7"
        $bBrwn  = New-BrushHex "#92400E"
        $bText  = New-BrushHex "#1F2937"
        $bMuted = New-BrushHex "#4B5563"
        $penBorder = New-Object System.Drawing.Pen([System.Drawing.ColorTranslator]::FromHtml("#D1FAE5"), 3)

        if ($s.type -eq "cover") {
            $g.FillRectangle($bDarkG, 0, 0, 1080, 1350)
            $g.FillRectangle($bMidG, 55, 55, 970, 1240)
            $g.FillRectangle($bAmber, 95, 130, 480, 68)
            $g.DrawString($s.tag, $fTag, $bBrwn, 118, 145)
            $y = 330
            foreach ($ln in $s.lines) {
                if ($ln) {
                    $g.DrawString($ln, $fHero, $bWhite, 95, $y)
                    $y += 125
                }
            }
            $g.DrawString($s.sub, $fSub, $bGold, (New-Object System.Drawing.RectangleF(95, ($y + 40), 890, 160)))
            $g.FillRectangle($bDarkG, 95, 1095, 890, 115)
            $g.DrawString("算算日子 SuanSuan｜阿算精算室", $fBody, $bWhite, 125, 1132)
            $g.DrawString("往左滑看實算 >>", $fBody, $bGold, 700, 1132)
        }
        elseif ($s.type -eq "table") {
            $g.FillRectangle($bCream, 0, 0, 1080, 1350)
            $g.FillRectangle($bWhite, 50, 50, 980, 1250)
            $g.DrawString("阿算幫你算好直接對照（先按右下角收藏！）", $fTag, $bBrwn, 90, 105)
            $g.DrawString($s.header, $fH2, $bDarkG, 90, 165)
            $g.FillRectangle($bSoftG, 85, 255, 910, 80)
            $cx = @(105, 415, 710)
            for ($c=0; $c -lt 3; $c++) {
                $g.DrawString($s.cols[$c], $fBody, $bDarkG, $cx[$c], 276)
            }
            $ry = 355
            for ($r=0; $r -lt $s.rows.Count; $r++) {
                $rowBg = if ($r % 2 -eq 0) { $bCream } else { $bWhite }
                $g.FillRectangle($rowBg, 85, $ry, 910, 112)
                $g.DrawRectangle($penBorder, 85, $ry, 910, 112)
                $row = $s.rows[$r]
                $g.DrawString($row[0], $fBody, $bText, $cx[0], ($ry + 34))
                $g.DrawString($row[1], $fBody, $bMuted, $cx[1], ($ry + 34))
                $g.DrawString($row[2], $fBody, $bMidG, $cx[2], ($ry + 34))
                $ry += 124
            }
            $g.FillRectangle($bAmber, 85, 1130, 910, 110)
            $g.DrawString("重點：" + $s.note, $fBody, $bBrwn, 115, 1165)
        }
        elseif ($s.type -eq "tips") {
            $g.FillRectangle($bCream, 0, 0, 1080, 1350)
            $g.DrawString("阿算實戰省錢筆記", $fTag, $bMidG, 90, 100)
            $g.DrawString($s.title, $fH2, $bDarkG, 90, 160)
            $by = 265
            foreach ($b in $s.bullets) {
                $g.FillRectangle($bWhite, 85, $by, 910, 275)
                $g.DrawRectangle($penBorder, 85, $by, 910, 275)
                $g.DrawString($b[0], $fSub, $bDarkG, 120, ($by + 38))
                $g.DrawString($b[1], $fBody, $bMuted, (New-Object System.Drawing.RectangleF(120, ($by + 115), 840, 140)))
                $by += 305
            }
            $g.DrawString("算算日子 SuanSuan｜把每分辛苦錢留在自己家", $fBody, $bMidG, 180, 1220)
        }
        elseif ($s.type -eq "cta") {
            $g.FillRectangle($bDarkG, 0, 0, 1080, 1350)
            $g.FillRectangle($bMidG, 65, 65, 950, 1220)
            $sf = New-Object System.Drawing.StringFormat
            $sf.Alignment = [System.Drawing.StringAlignment]::Center
            $g.DrawString("免翻表格！阿算把計算機寫好了", $fSub, $bGold, 540, 165, $sf)
            $g.DrawString("想輸入你家數字 1 秒算出結果嗎？", $fH2, $bWhite, 540, 260, $sf)
            $g.FillRectangle($bAmber, 140, 390, 800, 270)
            $g.DrawString("在底下留言這 2 個字：", $fSub, $bBrwn, 540, 425, $sf)
            $g.DrawString("【 " + $s.kw + " 】", $fGiant, $bDarkG, 540, 505, $sf)
            $g.DrawString("阿算自動傳送免費試算連結給你：", $fSub, $bWhite, 540, 725, $sf)
            $g.DrawString("✔ " + $s.tool, $fBody, $bGold, 540, 805, $sf)
            $g.DrawString("✔ 加碼：" + $s.bonus, $fBody, $bSoftG, 540, 875, $sf)
            $g.FillRectangle($bWhite, 150, 1020, 780, 120)
            $g.DrawString("追蹤 IG " + $s.handle + " 領最新家庭補助", $fSub, $bDarkG, 540, 1058, $sf)
        }

        $outFile = Join-Path $packDir ("slide-" + $idx + ".png")
        $bmp.Save($outFile, [System.Drawing.Imaging.ImageFormat]::Png)
        $g.Dispose()
        $bmp.Dispose()
        $idx++
    }
}
"""


def render_all_ig_pngs(dist_dir: Path = DIST_DIR) -> int:
    cards_dir = dist_dir / "ig_cards"
    cards_dir.mkdir(parents=True, exist_ok=True)

    # Linux 環境優先使用 rsvg-convert
    rsvg = shutil.which("rsvg-convert")
    if rsvg:
        count = 0
        for svg_file in sorted(cards_dir.glob("*/*.svg")):
            png_file = svg_file.with_suffix(".png")
            subprocess.run([rsvg, "-w", "1080", "-h", "1350", str(svg_file), "-o", str(png_file)], check=False)
            if png_file.exists():
                count += 1
        return count

    # Windows 環境使用內建 .NET System.Drawing 極速向量字體渲染（免網路、免 GPU、0.4秒全出圖）
    specs = build_slides_spec()
    with tempfile.TemporaryDirectory(prefix="suansuan_gdi_") as tmp:
        spec_file = Path(tmp) / "spec.json"
        ps1_file = Path(tmp) / "render.ps1"
        spec_file.write_text(json.dumps(specs, ensure_ascii=False), encoding="utf-8")
        ps1_file.write_text("\ufeff" + PS_RENDER_SCRIPT, encoding="utf-8")
        subprocess.run(
            [
                "powershell",
                "-NoProfile",
                "-ExecutionPolicy",
                "Bypass",
                "-File",
                str(ps1_file),
                "-SpecPath",
                str(spec_file),
                "-OutRoot",
                str(cards_dir),
            ],
            check=True,
            capture_output=True,
            timeout=30,
        )

    return len(list(cards_dir.glob("*/*.png")))


def main() -> None:
    count = render_all_ig_pngs(DIST_DIR)
    print(f"✅ 已極速生成 {count} 張 1080x1350 繁體中文高清 PNG 輪播圖卡！")


if __name__ == "__main__":
    main()
