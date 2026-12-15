#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
《算算日子｜阿算》全自動社群爆款內容・4頁輪播美編・三平台演算法導流・門面健檢一體機 v4.0
(檔案名稱：suansuan_auto_studio-v3.py)
================================================================================
v4.0 核心升級重點：
1. 【徹底消滅空洞感：兩階段「真實數據查證 ＋ 五大爆款鉤子劇本」寫作引擎】
   - 整合 RSS 摘要擷取、Gemini Google Search 即時查證與「2026-2027 台灣民生精算硬數據庫」。
   - 內建五大高停留爆款鉤子（虧錢警世、A/B算式對照、夫妻對話情境、破除迷思、30秒速查表），嚴禁無效寒暄開場白！
2. 【升級 4 頁式高收藏「多圖懶人包輪播美編引擎」＋ 四大品牌色系 ＋ 排版瑕疵清零】
   - 一次產出「封面爆點卡 ＋ 結構化算式對照表 ＋ 3步避坑清單 ＋ 行動呼籲尾卡」4 張 1080x1350 高解析輪播圖。
   - 徹底修復微軟正黑體缺字方框 (▯)、金額小數點斷行 (1. / 1萬)、孤字換行與頁尾貼邊問題。
3. 【三平台原生差異化發佈與演算法友善導流（品牌帳號：@suansuan_life）】
   - IG 支援原生多圖輪播 (CAROUSEL) 發佈、修正右下角收藏與主頁 Bio 連結指引。
   - FB 支援多圖貼文發佈 ＋ 自動搶「一樓留言」放專屬試算深層連結（避免主文外連降觸及）。
   - Threads 預設發佈「純真人脆體對話主文」＋ 自動搶「一樓回覆」補上試算機直達連結與算式對照圖。
   - 全域攔截舊版 404 裸根網域 (garylee888.github.io/)，精準路由至各主題專屬試算機子網址！
4. 【背景「關鍵字留言自動巡檢回覆 ＋ IG/FB 私訊導流」＆「三平台門面圖檔一鍵生成中心」】
   - 自動偵測【薪水】【補助】【育兒】【房貸】【活存】留言，優先嘗試官方私訊 API 並溫暖公開回覆。
   - 一鍵生成 FB 粉專封面橫幅 (1640x624)、柴犬阿算高辨識度頭像 (800x800)、IG 精選限動封面與導覽圖 (1080x1920) 及新版置頂導覽文！
"""

import sys
import os
import io
import html
import contextlib
import subprocess
import importlib.util

# ==============================================================================
# 第一步：啟動前自動檢查電腦環境與必要套件，缺少即自動安裝
# ==============================================================================
REQUIRED_PACKAGES = [
    ("requests", "requests"),
    ("PIL", "Pillow"),
    ("customtkinter", "customtkinter"),
]


def check_and_install_environment() -> None:
    print("=" * 68)
    print("【算算日子全自動工作台 v4.0】正在檢查本機執行環境...")
    print(f"Python 版本: {sys.version.split()[0]} ({sys.executable})")

    try:
        subprocess.run(
            [sys.executable, "-m", "pip", "--version"],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    except Exception:
        print("[環境修復] 偵測到缺少 pip，正在嘗試自動啟用 ensurepip...")
        subprocess.check_call([sys.executable, "-m", "ensurepip", "--upgrade"])

    missing = [
        (imp, pip_name)
        for imp, pip_name in REQUIRED_PACKAGES
        if importlib.util.find_spec(imp) is None
    ]
    if missing:
        print(f"[自動安裝] 偵測到缺少 {len(missing)} 個必要套件，開始安裝...")
        for imp, pip_name in missing:
            print(f"  -> 正在安裝 {pip_name} ...")
            try:
                subprocess.check_call(
                    [sys.executable, "-m", "pip", "install", "--upgrade", pip_name]
                )
                print(f"  [成功] {pip_name} 已安裝完成！")
            except subprocess.CalledProcessError as e:
                print(f"  [警告] {pip_name} 安裝失敗 ({e})")
                if imp != "customtkinter":
                    sys.exit(1)
    else:
        print("[檢查通過] 所有必要套件皆已齊全，零異常啟動中！")

    if importlib.util.find_spec("tkinter") is None:
        print("[錯誤] 本機缺少 tkinter 圖形介面模組，請重新安裝官方 Python 並勾選 tcl/tk。")
        sys.exit(1)
    print("=" * 68)


if os.environ.get("SUANSUAN_SKIP_ENV_CHECK") != "1":
    check_and_install_environment()

# ==============================================================================
# 匯入標準庫與第三方套件（靜默攔截 CustomTkinter Windows 字型初始化雜訊）
# ==============================================================================
import re
import math
import json
import time
import uuid
import base64
import random
import webbrowser
import urllib.parse
import threading
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any, Tuple, List

import requests
from PIL import Image, ImageDraw, ImageFont, ImageTk
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext

try:
    _ctk_buf = io.StringIO()
    with contextlib.redirect_stderr(_ctk_buf), contextlib.redirect_stdout(_ctk_buf):
        import customtkinter as ctk
    try:
        from customtkinter.windows.widgets.core_rendering import DrawEngine
        DrawEngine.preferred_drawing_method = "polygon_shapes"
    except Exception:
        pass
    USE_CTK = True
except ImportError:
    USE_CTK = False

# ==============================================================================
# 路徑、深層試算網址路由、爆款鉤子公式、配色系統與 10 大內容面相定義
# ==============================================================================
APP_DIR = Path(__file__).resolve().parent
CONFIG_FILE = APP_DIR / "suansuan_config.json"
HISTORY_FILE = APP_DIR / "suansuan_history.json"
USAGE_FILE = APP_DIR / "suansuan_usage.json"
REPLIED_COMMENTS_FILE = APP_DIR / "suansuan_replied_comments.json"
OUTPUT_DIR = APP_DIR / "generated_assets"
PROFILE_KIT_DIR = OUTPUT_DIR / "profile_kit"
OUTPUT_DIR.mkdir(exist_ok=True)
PROFILE_KIT_DIR.mkdir(exist_ok=True)

SITE_BASE_URL = "https://garylee888.github.io/suansuan-tw"
OFFICIAL_PORTAL_URL = f"{SITE_BASE_URL}/links/"
DEFAULT_SOCIAL_HANDLE = "@suansuan_life"

TOOL_DEEP_LINKS: Dict[str, str] = {
    "portal": f"{SITE_BASE_URL}/links/",
    "home": f"{SITE_BASE_URL}/",
    "directory": f"{SITE_BASE_URL}/directory/",
    "salary": f"{SITE_BASE_URL}/tools/salary-calculator/",
    "rent": f"{SITE_BASE_URL}/tools/rent-subsidy/",
    "childcare": f"{SITE_BASE_URL}/tools/childcare-calculator/",
    "mortgage": f"{SITE_BASE_URL}/tools/mortgage-calculator/",
    "digital_banks": f"{SITE_BASE_URL}/guides/digital-banks/",
}

# 台灣常見常駐官方活動／補助／超商通路／各縣市觀光直達入口（官方主站權威保底清單）
KNOWN_OFFICIAL_EVENT_URLS: List[Tuple[Tuple[str, ...], str, str]] = [
    # 政府補助與常駐抽獎
    (("出國登錄", "領事事務局", "領務局"), "外交部領務局官方 LINE 出國登錄抽獎", "https://line.me/R/ti/p/@boca.tw"),
    (("節能家電", "汰舊換新", "冷氣補助", "冰箱補助"), "經濟部住宅家電汰舊換新節能補助官網", "https://save3000.moeaea.gov.tw/"),
    (("貨物稅退稅", "購買節能電器退還減徵貨物稅"), "財政部購買節能電器退稅線上申辦", "https://www.etax.nat.gov.tw/etwmain/etw113w1/ban/51"),
    (("300億", "租金補貼", "租屋補助"), "內政部 300 億元中央擴大租金補貼專區", "https://pip.moi.gov.tw/V3/B/SCRB0102.aspx"),
    (("文化幣", "成年禮金"), "文化部文化幣官網領取專區", "https://twcp.moc.gov.tw/"),
    (("雲端發票", "統一發票", "載具歸戶", "發票中獎"), "財政部電子發票整合服務平台", "https://www.einvoice.nat.gov.tw/"),
    (("育兒津貼", "托育補助", "準公共"), "衛福部育兒津貼及托育準公共線上申辦", "https://twbaby.sfaa.gov.tw/"),
    (("勞保局", "投保薪資", "勞退自提", "勞退專戶", "育嬰留停", "留職停薪"), "勞保局 e 化服務系統線上查詢", "https://edesk.bli.gov.tw/"),
    (("汽燃費", "牌照稅", "機車駕訓", "監理服務"), "交通部公路局監理服務網", "https://www.mvdis.gov.tw/"),
    (("零違規", "機車常用族", "交通安全月抽獎", "公路局抽獎", "公路局"), "交通部公路局官網（活動與公告專區）", "https://www.thb.gov.tw/"),
    # 四大超商與大型零售通路官方優惠頁
    (("7-11", "7-eleven", "小七", "統一超商", "city cafe", "openpoint"), "7-ELEVEN 統一超商官方活動優惠網", "https://www.7-11.com.tw/"),
    (("全家", "familymart", "fami", "let's cafe", "霜淇淋"), "全家便利商店官方活動優惠專區", "https://www.family.com.tw/Marketing/zh"),
    (("萊爾富", "hi-life"), "萊爾富超商官方活動優惠專區", "https://www.hilife.com.tw/"),
    (("ok超商", "okmart"), "OKmart 官方活動優惠專區", "https://www.okmart.com.tw/"),
    (("超商優惠", "超商咖啡", "四大超商", "超商買一送一"), "7-ELEVEN 官方活動專區（超商優惠入口）", "https://www.7-11.com.tw/"),
    (("全聯", "pxmart", "福利中心", "pxpay"), "全聯福利中心官方優惠活動網", "https://www.pxmart.com.tw/"),
    (("好市多", "costco"), "好市多 Costco 台灣官網特惠專區", "https://www.costco.com.tw/"),
    (("家樂福", "carrefour"), "家樂福台灣官網優惠活動專區", "https://www.carrefour.com.tw/"),
    (("星巴克", "starbucks"), "台灣星巴克官方活動公告專區", "https://www.starbucks.com.tw/stores/allevent/stores_allevent.jspx"),
    # 台灣各縣市觀光旅遊＆住宿補助／購物節官方網站
    (("住台中", "台中", "臺中", "台中購物節", "臺中購物節", "台中住宿", "台中旅遊"), "台中市政府觀光旅遊網（最新活動與住宿優惠）", "https://travel.taichung.gov.tw/"),
    (("住台北", "台北", "臺北", "台北旅遊", "臺北旅遊"), "台北市政府台北旅遊網官方活動專區", "https://www.travel.taipei/"),
    (("住新北", "新北", "新北旅遊", "新北耶誕城"), "新北市觀光旅遊網官方活動專區", "https://newtaipei.travel/"),
    (("住桃園", "桃園", "桃園旅遊"), "桃園市政府觀光導覽網官方活動專區", "https://travel.tycg.gov.tw/"),
    (("住台南", "台南", "臺南", "台南購物節", "台南旅遊"), "台南市政府台南旅遊網官方活動專區", "https://www.twtainan.net/"),
    (("住高雄", "高雄", "高雄旅遊"), "高雄市政府高雄旅遊網官方活動專區", "https://khh.travel/"),
    (("住花蓮", "花蓮", "花蓮補助", "花蓮旅遊"), "花蓮縣政府花蓮觀光資訊網官方專區", "https://tour-hualien.hl.gov.tw/"),
    (("住宜蘭", "宜蘭", "宜蘭旅遊"), "宜蘭縣政府宜蘭勁好玩官方旅遊網", "https://travel.yilan.tw/"),
    (("住台東", "台東", "臺東", "台東旅遊"), "台東縣政府台東觀光旅遊網官方專區", "https://tour.taitung.gov.tw/"),
    (("國旅補助", "旅遊補助", "住宿補助", "台灣好行", "觀光署"), "交通部觀光署台灣觀光資訊網", "https://www.taiwan.net.tw/"),
]

# 判斷本篇是否為「讀者需要點官方連結參加／查詢」的活動型話題
EVENT_TOPIC_KEYWORDS: Tuple[str, ...] = (
    "抽獎", "中獎", "得獎", "名單", "開獎", "活動", "報名", "登記", "登錄", "申請", "申辦",
    "領取", "補助", "補貼", "津貼", "退稅", "文化幣", "消費券", "普發", "優惠", "好康",
    "開跑", "截止", "資格", "獎金", "禮券", "抵用",
)


def is_event_topic(*texts: str) -> bool:
    joined = " ".join(t for t in texts if t)
    return any(k in joined for k in EVENT_TOPIC_KEYWORDS)


_SELF_SITE_URL_RE = re.compile(r"(?:https?://)?garylee888\.github\.io[^\s)）】」]*", re.IGNORECASE)


def strip_self_site_links(text: str, replacement: str = "") -> str:
    """活動型貼文：移除（或替換為官方活動網址）所有自家網站連結，避免讀者點進沒有該活動資訊的頁面。"""
    if not text:
        return ""
    out_lines: List[str] = []
    for ln in text.split("\n"):
        if _SELF_SITE_URL_RE.search(ln):
            if replacement:
                ln = _SELF_SITE_URL_RE.sub(replacement, ln)
            else:
                ln = _SELF_SITE_URL_RE.sub("", ln).rstrip(" ：:👉🔗🧮→-")
                if not re.search(r"[\u4e00-\u9fffA-Za-z0-9]", ln) or ln.endswith(("這裡", "這邊", "點", "如下", "在此", "傳送門", "請點")):
                    continue
        out_lines.append(ln)
    cleaned = "\n".join(out_lines)
    return re.sub(r"\n{3,}", "\n\n", cleaned).strip()

# 五大爆款高停留鉤子公式（拒絕無效自我介紹開場）
HOOK_ARCHETYPES: List[Dict[str, str]] = [
    {
        "id": "auto",
        "label": "🎯 智能配對最高停留爆款鉤子（依主題自動輪替）",
        "rule": "自動挑選最具痛點反差或數字衝擊的開場方式。",
    },
    {
        "id": "loss_aversion",
        "label": "💸 虧錢警世型（直接點出沒注意白白少領／多繳幾千元）",
        "rule": "第一句直接拋出『多數人沒注意正在默默虧掉的具體金額』，製造強烈警覺感，例如：『月薪 4 萬 5 如果沒對薪水單這一格，一年等於白白少存 $11,160！』",
    },
    {
        "id": "ab_contrast",
        "label": "⚖️ A/B 算式對照型（同樣收入／消費，兩種作法差幾千）",
        "rule": "第一句直接對比『A 作法 vs B 作法』的真實台幣差額，讓讀者一眼看出精算威力，例如：『同樣手邊放 10 萬緊急預備金，放一般薪轉戶領 $700，換個口袋一年領 $3,500！』",
    },
    {
        "id": "micro_story",
        "label": "💬 夫妻／同事對話情境型（從生活真實瞬間切入・零說教）",
        "rule": "第一句從具體生活場景或家人朋友對話切入（如昨晚幫另一半對帳、發薪日同事問的一句話、結帳排隊發現的價差），像真人在分享親身發現。",
    },
    {
        "id": "myth_buster",
        "label": "💡 破除迷思型（打破『以為領不到／以為沒差』的盲點）",
        "rule": "第一句直接點破台灣家庭最常見的錯誤迷思，例如：『誰說雙薪家庭一定領不到 300 億租屋補助？算完門檻超多小家庭其實都過關！』",
    },
    {
        "id": "cheat_sheet",
        "label": "📋 30秒速查懶人包型（直接亮出級距數字・逼人先按收藏）",
        "rule": "第一句直接點出『這張表先存起來！幫大家把不同月薪／家庭狀況能領多少全算好了』，主打極高資訊密度與實用收藏價值。",
    },
]
HOOK_LABEL_TO_ID = {h["label"]: h["id"] for h in HOOK_ARCHETYPES}
HOOK_ID_TO_LABEL = {h["id"]: h["label"] for h in HOOK_ARCHETYPES}
HOOK_BY_ID = {h["id"]: h for h in HOOK_ARCHETYPES}

# 四套高質感品牌延伸配色（讓 IG 九宮格豐富有層次又不失品牌一致性）
CARD_THEMES: Dict[str, Dict[str, Any]] = {
    "emerald": {
        "label": "🌲 經典精算深綠（專業穩重・薪資／房貸／全能）",
        "dark": (20, 62, 48),
        "accent": (31, 92, 72),
        "cream": (250, 248, 242),
        "highlight": (244, 185, 66),
        "amber_bg": (255, 244, 214),
        "text_dark": (24, 44, 37),
        "muted": (196, 224, 212),
        "bad_bg": (254, 226, 226),
        "bad_fg": (153, 27, 27),
        "good_bg": (209, 250, 229),
        "good_fg": (6, 95, 70),
    },
    "terracotta": {
        "label": "🍊 優惠好康暖磚紅（吸睛搶眼・超商特價／抽獎／時事）",
        "dark": (96, 36, 26),
        "accent": (128, 50, 36),
        "cream": (255, 249, 245),
        "highlight": (245, 176, 56),
        "amber_bg": (254, 243, 199),
        "text_dark": (54, 25, 20),
        "muted": (245, 214, 204),
        "bad_bg": (243, 244, 246),
        "bad_fg": (75, 85, 99),
        "good_bg": (254, 243, 199),
        "good_fg": (146, 64, 14),
    },
    "navy": {
        "label": "🌊 財經穩健深海藍（高信賴感・高利活存／台股／報稅）",
        "dark": (21, 44, 78),
        "accent": (32, 65, 112),
        "cream": (248, 250, 252),
        "highlight": (251, 191, 36),
        "amber_bg": (254, 243, 199),
        "text_dark": (23, 37, 62),
        "muted": (199, 218, 242),
        "bad_bg": (254, 226, 226),
        "bad_fg": (153, 27, 27),
        "good_bg": (219, 234, 254),
        "good_fg": (30, 64, 175),
    },
    "sage": {
        "label": "🏡 居家溫馨鼠尾草綠（柔和親切・租屋補助／育兒家庭）",
        "dark": (38, 72, 60),
        "accent": (54, 98, 82),
        "cream": (252, 249, 243),
        "highlight": (242, 182, 61),
        "amber_bg": (254, 246, 218),
        "text_dark": (32, 50, 43),
        "muted": (208, 230, 220),
        "bad_bg": (254, 226, 226),
        "bad_fg": (153, 27, 27),
        "good_bg": (209, 250, 229),
        "good_fg": (6, 95, 70),
    },
}
THEME_OPTIONS: List[Dict[str, str]] = [{"id": "auto", "label": "🎨 自動依主題切換品牌色系"}] + [
    {"id": k, "label": v["label"]} for k, v in CARD_THEMES.items()
]
THEME_LABEL_TO_ID = {t["label"]: t["id"] for t in THEME_OPTIONS}
THEME_ID_TO_LABEL = {t["id"]: t["label"] for t in THEME_OPTIONS}

MODEL_CATALOG: List[Dict[str, Any]] = [
    {
        "id": "gemini-3.5-flash",
        "label": "gemini-3.5-flash 【免費/付費｜推薦主力寫手・極速穩定】",
        "free_available": True,
        "paid_in": 0.30,
        "paid_out": 2.50,
    },
    {
        "id": "gemini-4-hydrogen",
        "label": "gemini-4-hydrogen 【免費/付費｜4代主力（忙線自動切備援）】",
        "free_available": True,
        "paid_in": 1.50,
        "paid_out": 7.50,
    },
    {
        "id": "gemini-3.5-flash-lite",
        "label": "gemini-3.5-flash-lite 【免費/付費｜極速輕量備援】",
        "free_available": True,
        "paid_in": 0.25,
        "paid_out": 2.00,
    },
    {
        "id": "gemini-3-flash-preview",
        "label": "gemini-3-flash-preview 【免費/付費｜3代備援寫手】",
        "free_available": True,
        "paid_in": 0.40,
        "paid_out": 2.50,
    },
    {
        "id": "gemini-3.1-flash-lite",
        "label": "gemini-3.1-flash-lite 【免費/付費｜超低負載備援】",
        "free_available": True,
        "paid_in": 0.15,
        "paid_out": 0.60,
    },
    {
        "id": "gemini-3.7-flash",
        "label": "gemini-3.7-flash 【免費/付費｜細膩爆款文筆進階版】",
        "free_available": True,
        "paid_in": 0.60,
        "paid_out": 3.50,
    },
    {
        "id": "gemini-2.5-flash",
        "label": "gemini-2.5-flash 【舊版相容備援】",
        "free_available": True,
        "paid_in": 0.30,
        "paid_out": 2.50,
    },
    {
        "id": "gemini-4-neon",
        "label": "gemini-4-neon 【僅付費｜4代旗艦爆款寫手 $3/$15】",
        "free_available": False,
        "paid_in": 3.00,
        "paid_out": 15.00,
    },
    {
        "id": "gemini-4-argon",
        "label": "gemini-4-argon 【僅付費｜4代高效推理 $4/$20】",
        "free_available": False,
        "paid_in": 4.00,
        "paid_out": 20.00,
    },
    {
        "id": "gemini-4-carbon",
        "label": "gemini-4-carbon 【僅付費｜4代最強推理 $4/$20】",
        "free_available": False,
        "paid_in": 4.00,
        "paid_out": 20.00,
    },
]

MODEL_BY_ID: Dict[str, Dict[str, Any]] = {m["id"]: m for m in MODEL_CATALOG}
MODEL_LABEL_TO_ID: Dict[str, str] = {m["label"]: m["id"] for m in MODEL_CATALOG}

# 8 款可愛插圖吉祥物目錄
MASCOT_STYLES: List[Dict[str, str]] = [
    {"id": "auto", "label": "🎨 自動依主題配對最萌插圖"},
    {"id": "shiba_calc", "label": "🐶 柴犬阿算抱計算機（薪資／精算）"},
    {"id": "lucky_cat", "label": "🐱 招財貓咪開大紅包（時事／普發／退稅）"},
    {"id": "bear_cart", "label": "🐻 小熊推省錢購物車（好市多／全聯／超商）"},
    {"id": "warm_umbrella", "label": "☔ 暖心小熊撐傘守護（股市大跌安慰／預備金）"},
    {"id": "gift_lottery", "label": "🎁 驚喜彩帶抽獎禮盒（官方抽獎／限時活動）"},
    {"id": "pink_piggy", "label": "🐷 紅撲撲招財小豬撲滿（高利活存／存錢）"},
    {"id": "cozy_house", "label": "🏡 愛心煙囪溫馨小木屋（租屋補助／買房房貸）"},
    {"id": "chick_baby", "label": "🐣 皇冠破殼小雞寶寶（育兒津貼／家庭補助）"},
]
MASCOT_LABEL_TO_ID = {m["label"]: m["id"] for m in MASCOT_STYLES}
MASCOT_ID_TO_LABEL = {m["id"]: m["label"] for m in MASCOT_STYLES}

# 10 大漲粉與變現內容面相（綁定專屬深層試算網址、硬數據包、配色與關鍵字！）
CONTENT_ASPECTS: List[Dict[str, Any]] = [
    {
        "id": "auto_mix",
        "label": "🎯 智能交錯推薦（自動輪替時事・優惠・共鳴・精算）",
        "badge": "每日精選必看",
        "mascot": "shiba_calc",
        "theme": "emerald",
        "keyword": "試算",
        "deep_link": TOOL_DEEP_LINKS["portal"],
        "queries": [
            "台灣 普發現金 OR 政府補助 OR 新制",
            "台灣 好市多 特價 OR 全聯 買一送一 OR 超商優惠",
            "台灣 台股 ETF 配息 OR 小資存錢",
        ],
        "fact_pack": (
            "【台灣家庭精算基準數據】最低工資 29,500 元（2027 新制調至 30,900 元）；"
            "數位帳戶高利活存最高約 3.5%（10萬元年息 $3,500 vs 一般活存 0.7% 年息 $700，差 $2,800），"
            "新戶禮台新 Richart 綁定領 $300、永豐 DAWHO 最高 $200。"
        ),
        "directive": (
            "請從新聞中挑選最容易引發『轉傳給另一半/家人』或『按下收藏』的高熱度話題，"
            "必須列出真實台幣金額對照（Before vs After），自然引導使用免費試算機或高利活存排行。"
        ),
    },
    {
        "id": "hot_news",
        "label": "🔥 全民時事熱話（普發現金進度／報稅退稅／防詐懶人包）",
        "badge": "全民時事焦點",
        "mascot": "lucky_cat",
        "theme": "terracotta",
        "keyword": "省錢",
        "deep_link": TOOL_DEEP_LINKS["portal"],
        "queries": [
            "台灣 普發現金 OR 普發2萬 OR 普發1萬 最新進度",
            "台灣 報稅 新制 OR 退稅 OR 政府發錢",
            "台灣 勞保 新制 OR 最低工資 調漲",
        ],
        "fact_pack": (
            "【民生政策對照基準】綜所稅免稅額與標準扣除額調高後，單身租屋族年收約 62.6 萬內免繳稅、雙薪頂客族約 107.2 萬內免稅、"
            "雙薪育有兩名 6 歲以下幼兒家庭年收約 164.1 萬內免繳稅！防詐鐵律：政府發錢絕不會傳簡訊附短網址要求輸入網銀帳密；"
            "等政策發錢不如先拿穩的：台新 Richart 新戶 $300＋永豐大戶 $200 現領 $500 開戶禮。"
        ),
        "directive": (
            "幫讀者拆解新聞背後的『真實法規進度、誰符合資格、具體差幾元、防釣魚詐騙辨識點』，"
            "拒絕空泛口號！若新聞尚在研議階段，請誠實點出『目前進度 vs 現在馬上能領到的確定補助/開戶現金禮』對比。"
        ),
    },
    {
        "id": "retail_deals",
        "label": "🛒 超商量販優惠（好市多黑五／全聯買一送一／超商寄杯）",
        "badge": "生活省錢情報",
        "mascot": "bear_cart",
        "theme": "terracotta",
        "keyword": "好康",
        "deep_link": TOOL_DEEP_LINKS["portal"],
        "queries": [
            "好市多 特價 OR Costco 優惠 必買",
            "全聯 買一送一 OR 家樂福 優惠",
            "7-11 買一送一 OR 全家 咖啡 優惠 OR 萊爾富 買一送一",
        ],
        "fact_pack": (
            "【日常通路精算範例】上班族每天一杯 $55 拿鐵，原價一年(250個上班日)花 $13,750；"
            "趁超商買一送一或寄杯 55 折~65 折囤貨（單杯約 $30~$35），一年立省 $5,000~$6,250！"
            "好市多/全聯大包裝換算『每 100g / 每抽單價』才不會掉入促銷陷阱。"
        ),
        "directive": (
            "整理具體商品原價、特價後單價、折數與活動期限，算出『一個月或一年幫家裡省下多少買菜/咖啡錢』，"
            "做成結帳前必對照的實用清單，讓讀者忍不住按收藏並標記家人去補貨！"
        ),
    },
    {
        "id": "stock_mood",
        "label": "📈 股市心靈共鳴（台股/ETF震盪心態／存股與緊急預備金）",
        "badge": "家計暖心共鳴",
        "mascot": "warm_umbrella",
        "theme": "navy",
        "keyword": "活存",
        "deep_link": TOOL_DEEP_LINKS["digital_banks"],
        "queries": [
            "台股 大跌 OR 台股 震盪 OR 台股 創高",
            "0050 OR 00878 OR 00919 配息 存股",
            "定期定額 存股 心態 緊急預備金",
        ],
        "fact_pack": (
            "【家庭資產安全墊算式】小家庭建議保留 6 個月基本開銷（約 15~30 萬元）作為緊急預備金，絕不拿去追高或開槓桿；"
            "把 20 萬緊急預備金從一般銀行活存(約 0.7%，年息 $1,400)搬到高利數位帳戶組合(如 Richart 10萬 3.5% + 大戶/王道，年息約 $5,500~$7,000)，"
            "零風險一年多領 $4,000+ 買菜金，股市大跌時晚上照樣睡得著覺。"
        ),
        "directive": (
            "結合近期台股或熱門 ETF 市場情緒，用溫暖理性的工程師視角算出『有留預備金 vs 滿倉沒留現金』的心態與現金流差距，"
            "點出把緊急預備金停泊在 3.5% 高利數位帳戶（再拿 $300+$200 開戶禮）才是存股族最強護城河。"
        ),
    },
    {
        "id": "gov_lottery",
        "label": "🎁 官方抽獎與好康（出國登錄抽獎／文化幣／國旅節能補助）",
        "badge": "官方好康快報",
        "mascot": "gift_lottery",
        "theme": "terracotta",
        "keyword": "好康",
        "deep_link": TOOL_DEEP_LINKS["portal"],
        "queries": [
            "台灣 官方 抽獎 OR 出國登錄 抽獎 OR 統一發票 雲端發票",
            "文化幣 領取 OR 國旅補助 住宿優惠",
            "節能家電 補助 退稅 5000",
        ],
        "fact_pack": (
            "【官方確定好康實算】1. 汰舊換新購買一級能效冷氣/冰箱：經濟部補助 $3,000 + 財政部貨物稅退稅最高 $2,000 = 每台現省 $5,000；"
            "2. 財政部雲端發票專屬獎：每期加開百萬獎、$2,000 獎與數十萬組 $500/$800 雲端專屬獎（載具歸戶中獎率遠高於紙本）；"
            "3. 外交部領務局 LINE 官方帳號『出國登錄』：出國前或旅途中登錄聯絡資訊，享急難救助並可抽 $5,000 Benefit Xpress 福利即享券/機票好禮（次月公告得獎）。"
        ),
        "directive": (
            "拒絕只寫『有好康快去抽』的空話！必須清楚列出『獎項金額／補助幾元、誰有資格、哪裡申請、截止或開獎時程』，"
            "並把幾項能疊加的官方羊毛一起算給讀者看，讓粉絲覺得追蹤阿算每篇都賺到真金白銀！"
        ),
    },
    {
        "id": "salary_tax",
        "label": "💰 薪資勞健保精算（實領核對／防高薪低報／勞退自提節稅）",
        "badge": "薪資權益精算",
        "mascot": "shiba_calc",
        "theme": "emerald",
        "keyword": "薪水",
        "deep_link": TOOL_DEEP_LINKS["salary"],
        "queries": [
            "勞保 投保薪資 級距 勞退自提 節稅",
            "基本工資 29500 30900 勞健保 自付額",
            "上班族 薪資單 高薪低報 勞退6%",
        ],
        "fact_pack": (
            "【薪資單與勞退實算表】1. 勞退 6% 必須由雇主全額外加提繳，若從員工本薪內扣屬違法！"
            "2. 高薪低報虧損：實領 45,800 元若被低報為 30,300 元級距，雇主 6% 勞退每月少 $930，一年白白少存 $11,160（且生育/失業/傷病給付同步縮水）！"
            "3. 勞退自提 6% 節稅威力（鎖在個人專戶不怕勞保破產）：以月薪 50,000 元（級距 50,600 元）自提 6% 年存 $36,432，"
            "5% 稅率族年省稅 $1,822、12% 稅率族年省稅 $4,372、20% 稅率族年省稅 $7,286！"
        ),
        "directive": (
            "用具體月薪級距（如 3.6 萬、4.5 萬、5 萬以上）算出實領扣款、高薪低報隱形損失與勞退自提 6% 省稅金額，"
            "引導讀者核對薪資單並使用阿算的『5 秒薪資實領＆節稅試算機』。"
        ),
    },
    {
        "id": "rent_subsidy",
        "label": "🏠 租屋補助攻略（300億租金補貼／雙薪3.5倍放寬門檻）",
        "badge": "租屋省錢攻略",
        "mascot": "cozy_house",
        "theme": "sage",
        "keyword": "補助",
        "deep_link": TOOL_DEEP_LINKS["rent"],
        "queries": [
            "300億 租金補貼 申請 資格 新婚 加碼",
            "租屋補助 免房東同意 所得門檻",
        ],
        "fact_pack": (
            "【300億擴大租金補貼實算】1. 強制規定『免房東同意、免附房東身分證字號』即可線上申請，房東自動成公益出租人享綜所稅每屋每月 1.5 萬免稅額！"
            "2. 基礎補貼每月 $2,000~$8,000（依縣市與身分），再乘上加碼倍數：單身未滿40歲 1.2 倍、新婚兩年內 1.3 倍、"
            "育有未成年子女 1 人 1.4 倍 / 2 人 1.6 倍 / 3 人 1.8 倍（例：北市家庭基礎 $5,000~$8,000 乘 1.4~1.8 倍，一年可領超過 8萬~12萬元）！"
        ),
        "directive": (
            "徹底打破『雙薪家庭領不到、怕房東漲租不敢申請』兩大迷思！列出單身、新婚、育兒加碼倍數算式與一年總領金額，"
            "引導使用『全台 22 縣市租金補貼 30 秒試算機』。"
        ),
    },
    {
        "id": "child_family",
        "label": "🐣 育兒津貼與留停（公托準公共比較／單日彈性育嬰留停）",
        "badge": "爸媽神隊友精算",
        "mascot": "chick_baby",
        "theme": "sage",
        "keyword": "育兒",
        "deep_link": TOOL_DEEP_LINKS["childcare"],
        "queries": [
            "育兒津貼 托育補助 準公共 保母 2026",
            "育嬰留職停薪 以日申請 8成薪 生育補助",
        ],
        "fact_pack": (
            "【0~6歲育兒補助與留停實算】1. 自己或阿公阿嬤帶（未滿5歲育兒津貼）：第1胎 $5,000/月、第2胎 $6,000/月、第3胎+ $7,000/月（無排富）！"
            "2. 送托嬰/保母（未滿2歲托育補助）：送公托每月補助 $7,000（第2胎 $8,000、第3胎 $9,000）；送準公共保母/托嬰每月補助 $13,000（第2胎 $14,000、第3胎 $15,000）！"
            "3. 育嬰留職停薪津貼：父母可同時或分別請領前 6 個月『投保薪資 8 成薪』（最高級距 45,800 元每月領 $36,640），且支援彈性短期/單日調配！"
        ),
        "directive": (
            "幫新手爸媽用一張清晰表格對比『自己帶 vs 送公托 vs 送準公共』實付差額，以及夫妻雙領育嬰留停 8 成薪的現金流算式，"
            "引導使用『育兒補助＆留停試算機』。"
        ),
    },
    {
        "id": "bank_saving",
        "label": "🐷 高利活存與開戶禮（台新Richart／永豐大戶／王道評比）",
        "badge": "無腦加薪攻略",
        "mascot": "pink_piggy",
        "theme": "navy",
        "keyword": "活存",
        "deep_link": TOOL_DEEP_LINKS["digital_banks"],
        "queries": [
            "台灣 數位帳戶 高利活存 2026 Richart DAWHO 王道",
            "跨行轉帳 免手續費 緊急預備金 存錢法",
        ],
        "fact_pack": (
            "【高利數位帳戶實算排行】一般薪轉活存利率僅約 0.7%（存 10 萬一年利息僅 $700，跨轉提款被扣 5 次手續費 $75 就吐回去）；"
            "改用數位帳戶組合：1. 台新 Richart：新戶專屬連結綁定首登直接領 NT$300 現金＋新戶優利最高 3.5%（10萬年息約 $3,500）；"
            "2. 永豐 DAWHO 大戶：新戶最高領 NT$200＋優利活儲＋每月 20 次跨轉提免手續費；"
            "3. 王道銀行 O-Bank：新戶高利階梯活儲與簽帳卡回饋。光開戶禮加首年利差，無腦幫家裡多賺 $3,300+ 買菜金！"
        ),
        "directive": (
            "用『10 萬預備金放傳統銀行 vs 放高利數位帳戶』一年差出近 $3,300（含開戶現金禮 $300+$200 與免跨轉手續費）做強烈對比，"
            "清楚整理三家銀行適合誰，引導點擊傳送門領取專屬新戶禮（提醒實際利率與名額依銀行最新公告為準）。"
        ),
    },
    {
        "id": "mortgage_home",
        "label": "🏡 買房房貸減壓（新青安20/30/40年／每月多還3千省息）",
        "badge": "買房減壓筆記",
        "mascot": "cozy_house",
        "theme": "emerald",
        "keyword": "房貸",
        "deep_link": TOOL_DEEP_LINKS["mortgage"],
        "queries": [
            "房貸 新青安 寬限期 30年 40年 月付金",
            "房貸 提前還款 省利息 房屋稅 自住 1%",
        ],
        "fact_pack": (
            "【千萬房貸月付與省息實算】以貸款 1,000 萬、年利率 2.2% 本息均攤為例："
            "1. 30 年期：月付約 $37,970，總利息約 $367 萬；若用 5 年寬限期，前5年月繳僅 $18,333，但第 6 年起跳升至約 $43,367（月增 $2.5 萬現金流衝擊）！"
            "2. 提前還本金神技：1,000 萬 30 年房貸，只要每個月順手多還 $3,000 本金，不僅能提早約 3 年半還完，總利息直接少繳約 $45萬~$50萬元！"
            "3. 房屋稅 2.0 新制：全國單一自住設籍享 1.0% 優惠稅率，記得於每年 3 月 22 日前完成戶籍遷入申報，否則變非自住最高差 3~4 倍稅金！"
        ),
        "directive": (
            "試算 1,000 萬房貸『寬限期前後月付跳升金額』或『每月多還 $3,000 本金現省近 50 萬利息』的震撼算式，"
            "引導使用阿算的『房貸月付＆提前還款省息試算機』。"
        ),
    },
]

ASPECT_BY_ID: Dict[str, Dict[str, Any]] = {a["id"]: a for a in CONTENT_ASPECTS}
ASPECT_LABEL_TO_ID: Dict[str, str] = {a["label"]: a["id"] for a in CONTENT_ASPECTS}

DEFAULT_CONFIG: Dict[str, Any] = {
    "v4_upgraded": True,
    "gemini_api_key": "",
    "billing_mode": "free",
    "gemini_model": "gemini-2.5-flash",
    "enable_search_grounding": True,
    "preferred_hook": "auto",
    "preferred_theme": "auto",
    "carousel_mode": True,
    "direct_link_in_post": True,
    "fb_link_in_first_comment": True,
    "threads_native_reply_mode": True,
    "auto_reply_patrol_enabled": True,
    "social_handle": DEFAULT_SOCIAL_HANDLE,
    "auto_fallback": True,
    "auto_popup_preview": True,
    "monthly_credit_usd": 10.0,
    "usd_to_twd": 32.5,
    "stop_on_budget_exceeded": True,
    "graph_api_version": "v21.0",
    "meta_user_token": "",
    "fb_page_id": "",
    "fb_page_access_token": "",
    "ig_user_id": "",
    "ig_access_token": "",
    "threads_user_id": "",
    "threads_access_token": "",
    "imgbb_api_key": "",
    "brand_name": "算算日子｜阿算精算室",
    "website_url": OFFICIAL_PORTAL_URL,
    "preferred_aspect": "auto_mix",
    "preferred_mascot": "auto",
    "auto_schedule_enabled": False,
    "morning_time": "09:00",
    "evening_time": "20:00",
    "schedule_dry_run": False,
    "post_to_fb": True,
    "post_to_ig": True,
    "post_to_threads": True,
}

STATUS_LABELS = {
    "published": "已發佈",
    "hidden": "已隱藏/典藏",
    "deleted": "已刪除",
    "dry_run": "測試演練",
    "failed": "發佈失敗",
    "skipped": "未發佈",
}


def normalize_social_handle(raw: str) -> str:
    h = (raw or "").strip()
    if not h:
        return DEFAULT_SOCIAL_HANDLE
    return h if h.startswith("@") else f"@{h}"


def load_config() -> Dict[str, Any]:
    cfg = DEFAULT_CONFIG.copy()
    file_data: Dict[str, Any] = {}
    dirty = False
    if CONFIG_FILE.exists():
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                file_data = json.load(f)
                cfg.update(file_data)
        except Exception:
            pass

    if not file_data.get("v4_upgraded"):
        if file_data.get("gemini_model") in (None, "", "gemini-3.5-flash-lite"):
            cfg["gemini_model"] = "gemini-2.5-flash"
        if file_data.get("social_handle") in (None, "", "@piking988", "piking988"):
            cfg["social_handle"] = DEFAULT_SOCIAL_HANDLE
        cfg["v4_upgraded"] = True
        dirty = True

    if cfg.get("gemini_model") not in MODEL_BY_ID:
        cfg["gemini_model"] = "gemini-2.5-flash"
        dirty = True

    cfg["social_handle"] = normalize_social_handle(cfg.get("social_handle", DEFAULT_SOCIAL_HANDLE))

    raw_web = (cfg.get("website_url") or "").strip().rstrip("/")
    if raw_web in ("", "garylee888.github.io", "https://garylee888.github.io", "http://garylee888.github.io"):
        cfg["website_url"] = OFFICIAL_PORTAL_URL
        dirty = True

    if dirty:
        save_config(cfg)
    return cfg


def save_config(cfg: Dict[str, Any]) -> None:
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)


def load_replied_comment_ids() -> set:
    if REPLIED_COMMENTS_FILE.exists():
        try:
            with open(REPLIED_COMMENTS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, list):
                    return set(str(x) for x in data)
        except Exception:
            pass
    return set()


def mark_comment_id_replied(comment_id: str) -> None:
    s = load_replied_comment_ids()
    s.add(str(comment_id))
    trimmed = sorted(s)[-1500:]
    with open(REPLIED_COMMENTS_FILE, "w", encoding="utf-8") as f:
        json.dump(trimmed, f, ensure_ascii=False, indent=2)


# ==============================================================================
# 歷史備份與管理模組（向下相容舊紀錄，支援多張輪播圖片與一樓留言備份）
# ==============================================================================
def _parse_legacy_platform_str(raw: Any) -> Dict[str, Any]:
    if isinstance(raw, dict):
        return {
            "status": raw.get("status", "skipped"),
            "post_id": str(raw.get("post_id", "") or ""),
            "photo_id": str(raw.get("photo_id", "") or ""),
            "permalink": str(raw.get("permalink", "") or ""),
            "message": str(raw.get("message", "") or ""),
        }
    s = str(raw or "略過")
    if s.startswith("成功(") and s.endswith(")"):
        pid = s[3:-1]
        if pid == "DRY_RUN_OK":
            return {"status": "dry_run", "post_id": "", "photo_id": "", "permalink": "", "message": "測試演練成功"}
        return {"status": "published", "post_id": pid, "photo_id": "", "permalink": "", "message": f"貼文 ID: {pid}"}
    if s.startswith("失敗("):
        return {"status": "failed", "post_id": "", "photo_id": "", "permalink": "", "message": s[3:-1]}
    return {"status": "skipped", "post_id": "", "photo_id": "", "permalink": "", "message": s}


def normalize_history_record(rec: Dict[str, Any]) -> Dict[str, Any]:
    norm = dict(rec)
    if not norm.get("record_id"):
        norm["record_id"] = uuid.uuid4().hex[:10]
    norm["platforms"] = norm.get("platforms") or {
        "fb": _parse_legacy_platform_str(norm.get("fb")),
        "ig": _parse_legacy_platform_str(norm.get("ig")),
        "threads": _parse_legacy_platform_str(norm.get("threads")),
    }
    for k in ("fb", "ig", "threads"):
        norm["platforms"][k] = _parse_legacy_platform_str(norm["platforms"].get(k))
    norm.setdefault("texts", {"fb": "", "ig": "", "threads": "", "fb_first_comment": "", "threads_first_reply": ""})
    if not norm.get("aspect_badge"):
        old_slot = str(norm.get("slot", ""))
        norm["aspect_badge"] = "精選專欄" if old_slot in ("早班", "晚班", "") else old_slot.replace("✦", "").strip()
    else:
        norm["aspect_badge"] = str(norm["aspect_badge"]).replace("✦", "").strip()
    if not norm.get("image_path") and norm.get("image"):
        candidate = OUTPUT_DIR / str(norm["image"])
        norm["image_path"] = str(candidate) if candidate.exists() else ""
    if not norm.get("slide_paths"):
        norm["slide_paths"] = [norm["image_path"]] if norm.get("image_path") else []
    norm.setdefault("event_url", "")
    norm.setdefault("event_label", "")
    return norm


def load_history() -> List[Dict[str, Any]]:
    if HISTORY_FILE.exists():
        try:
            with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                raw_list = json.load(f)
                return [normalize_history_record(r) for r in raw_list if isinstance(r, dict)]
        except Exception:
            pass
    return []


def save_history_list(hist: List[Dict[str, Any]]) -> None:
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(hist[:300], f, ensure_ascii=False, indent=2)


def append_history(record: Dict[str, Any]) -> Dict[str, Any]:
    hist = load_history()
    norm = normalize_history_record(record)
    hist.insert(0, norm)
    save_history_list(hist)
    return norm


def update_history_platform(record_id: str, platform: str, updates: Dict[str, Any]) -> bool:
    hist = load_history()
    changed = False
    for rec in hist:
        if rec.get("record_id") == record_id:
            rec["platforms"][platform].update(updates)
            changed = True
            break
    if changed:
        save_history_list(hist)
    return changed


def delete_history_record_local(record_id: str) -> bool:
    hist = load_history()
    new_hist = [r for r in hist if r.get("record_id") != record_id]
    if len(new_hist) != len(hist):
        save_history_list(new_hist)
        return True
    return False


# ==============================================================================
# 費用與額度帳本模組
# ==============================================================================
def _current_month_key() -> str:
    return datetime.now().strftime("%Y-%m")


def load_usage_ledger() -> Dict[str, Any]:
    if USAGE_FILE.exists():
        try:
            with open(USAGE_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {"months": {}}


def save_usage_ledger(ledger: Dict[str, Any]) -> None:
    with open(USAGE_FILE, "w", encoding="utf-8") as f:
        json.dump(ledger, f, ensure_ascii=False, indent=2)


def get_month_usage(month_key: Optional[str] = None) -> Dict[str, Any]:
    mk = month_key or _current_month_key()
    ledger = load_usage_ledger()
    return ledger.get("months", {}).get(
        mk,
        {
            "requests": 0,
            "input_tokens": 0,
            "output_tokens": 0,
            "thinking_tokens": 0,
            "spent_usd": 0.0,
            "last_cost_usd": 0.0,
            "last_model": "",
            "last_tokens": {"in": 0, "out": 0, "think": 0},
        },
    )


def calculate_request_cost_usd(
    model_id: str,
    billing_mode: str,
    prompt_tokens: int,
    output_tokens: int,
    thinking_tokens: int = 0,
) -> float:
    if billing_mode == "free":
        return 0.0
    info = MODEL_BY_ID.get(model_id, {"paid_in": 0.30, "paid_out": 2.50})
    billed_out = output_tokens + thinking_tokens
    cost = (prompt_tokens / 1_000_000.0) * info["paid_in"] + (billed_out / 1_000_000.0) * info["paid_out"]
    return round(cost, 6)


def record_usage(
    model_id: str,
    billing_mode: str,
    prompt_tokens: int,
    output_tokens: int,
    thinking_tokens: int,
) -> Tuple[float, Dict[str, Any]]:
    cost_usd = calculate_request_cost_usd(model_id, billing_mode, prompt_tokens, output_tokens, thinking_tokens)
    mk = _current_month_key()
    ledger = load_usage_ledger()
    months = ledger.setdefault("months", {})
    m = months.setdefault(
        mk,
        {
            "requests": 0,
            "input_tokens": 0,
            "output_tokens": 0,
            "thinking_tokens": 0,
            "spent_usd": 0.0,
            "last_cost_usd": 0.0,
            "last_model": "",
            "last_tokens": {"in": 0, "out": 0, "think": 0},
        },
    )
    m["requests"] += 1
    m["input_tokens"] += prompt_tokens
    m["output_tokens"] += output_tokens
    m["thinking_tokens"] += thinking_tokens
    m["spent_usd"] = round(float(m["spent_usd"]) + cost_usd, 6)
    m["last_cost_usd"] = cost_usd
    m["last_model"] = model_id
    m["last_tokens"] = {"in": prompt_tokens, "out": output_tokens, "think": thinking_tokens}
    save_usage_ledger(ledger)
    return cost_usd, m


def reset_current_month_usage() -> None:
    mk = _current_month_key()
    ledger = load_usage_ledger()
    if mk in ledger.get("months", {}):
        del ledger["months"][mk]
    save_usage_ledger(ledger)


def get_allowed_models(billing_mode: str) -> List[Dict[str, Any]]:
    if billing_mode == "free":
        return [m for m in MODEL_CATALOG if m["free_available"]]
    return list(MODEL_CATALOG)


def build_fallback_order(primary_model: str, billing_mode: str, auto_fallback: bool) -> List[str]:
    allowed_ids = [m["id"] for m in get_allowed_models(billing_mode)]
    if primary_model not in allowed_ids:
        primary_model = allowed_ids[0]
    if not auto_fallback:
        return [primary_model]

    preferred_backups = (
        ["gemini-3.5-flash", "gemini-3.5-flash-lite", "gemini-3-flash-preview", "gemini-3.1-flash-lite", "gemini-4-hydrogen"]
        if billing_mode == "free"
        else [
            "gemini-4-neon",
            "gemini-4-hydrogen",
            "gemini-3.5-flash",
            "gemini-3.7-flash",
            "gemini-3.5-flash-lite",
            "gemini-3.1-flash-lite",
        ]
    )
    order = [primary_model]
    for m_id in preferred_backups:
        if m_id in allowed_ids and m_id not in order:
            order.append(m_id)
    return order


# ==============================================================================
# 模組 1：即時流量熱搜排行雷達（強化擷取新聞摘要，不只看標題！）
# ==============================================================================
TREND_RADAR_CATEGORIES: Dict[str, Dict[str, Any]] = {
    "google_trends": {
        "label": "🔥 Google 台灣即時熱搜總榜",
        "default_aspect": "hot_news",
        "mode": "trends_rss",
    },
    "policy_money": {
        "label": "🧧 全民發錢・普發・補助熱榜",
        "default_aspect": "hot_news",
        "mode": "news_rss",
        "queries": [
            "台灣 普發現金 OR 普發2萬 OR 普發1萬",
            "台灣 政府補助 OR 育兒津貼 OR 租金補貼 OR 退稅",
        ],
    },
    "retail_deals": {
        "label": "🛒 好市多・全聯・超商優惠榜",
        "default_aspect": "retail_deals",
        "mode": "news_rss",
        "queries": [
            "好市多 特價 OR Costco 優惠 必買",
            "全聯 買一送一 OR 7-11 買一送一 OR 全家 咖啡 優惠",
        ],
    },
    "stock_finance": {
        "label": "📈 台股漲跌・ETF 配息・財經榜",
        "default_aspect": "stock_mood",
        "mode": "news_rss",
        "queries": [
            "台股 大跌 OR 台股 大漲 OR 加權指數",
            "0050 OR 00878 OR 00919 配息 存股",
        ],
    },
    "lottery_events": {
        "label": "🎁 官方抽獎・發票・旅遊節能榜",
        "default_aspect": "gov_lottery",
        "mode": "news_rss",
        "queries": [
            "台灣 抽獎 活動 OR 出國登錄 抽獎 OR 統一發票",
            "文化幣 OR 旅遊補助 OR 節能補助 退稅",
        ],
    },
}


def _strip_html_snippet(raw_html: str) -> str:
    if not raw_html:
        return ""
    txt = html.unescape(re.sub(r"<[^>]+>", " ", raw_html))
    txt = re.sub(r"\s+", " ", txt).strip()
    return txt[:160]


def _parse_traffic_score(raw: str) -> int:
    nums = re.sub(r"[^\d]", "", raw or "")
    return int(nums) if nums else 0


def guess_best_aspect(text: str) -> str:
    t = text.lower()
    if any(k in t for k in ("好市多", "costco", "全聯", "7-11", "全家", "萊爾富", "買一送一", "特價", "黑五", "麥當勞", "星巴克")):
        return "retail_deals"
    if any(k in t for k in ("台股", "股市", "大跌", "崩盤", "etf", "0050", "00878", "00919", "配息", "套牢", "存股")):
        return "stock_mood"
    if any(k in t for k in ("抽獎", "發票", "文化幣", "旅遊補助", "國旅", "節能", "禮券")):
        return "gov_lottery"
    if any(k in t for k in ("普發", "發現金", "退稅", "報稅", "新制", "立院", "政院")):
        return "hot_news"
    if any(k in t for k in ("租屋", "租金", "房東")):
        return "rent_subsidy"
    if any(k in t for k in ("育兒", "托育", "保母", "生育", "留停")):
        return "child_family"
    if any(k in t for k in ("房貸", "青安", "買房", "央行", "升息")):
        return "mortgage_home"
    if any(k in t for k in ("勞保", "健保", "勞退", "基本工資", "最低工資", "薪水", "月薪")):
        return "salary_tax"
    if any(k in t for k in ("活存", "數位帳戶", "richart", "dawho", "王道")):
        return "bank_saving"
    return "hot_news"


def fetch_traffic_rankings(category_key: str, log_cb=None) -> List[Dict[str, Any]]:
    """抓取即時熱搜排行或分類熱門新聞（含關聯標題與摘要），供使用者一鍵蹭流量！"""
    cat = TREND_RADAR_CATEGORIES.get(category_key, TREND_RADAR_CATEGORIES["google_trends"])
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
    results: List[Dict[str, Any]] = []

    if cat["mode"] == "trends_rss":
        try:
            r = requests.get("https://trends.google.com/trending/rss?geo=TW", headers=headers, timeout=15)
            if r.status_code == 200:
                root = ET.fromstring(r.content)
                ns = {"ht": "https://trends.google.com/trending/rss"}
                for item in root.findall(".//item"):
                    kw = (item.findtext("title") or "").strip()
                    traffic = (item.findtext("ht:approx_traffic", namespaces=ns) or "熱門").strip()
                    pub = (item.findtext("pubDate") or "")[:16]
                    news_titles = [
                        (el.text or "").strip()
                        for el in item.findall(".//ht:news_item_title", namespaces=ns)
                        if el.text
                    ]
                    snippets = [
                        _strip_html_snippet(el.text or "")
                        for el in item.findall(".//ht:news_item_snippet", namespaces=ns)
                        if el.text
                    ]
                    news_urls = [
                        (el.text or "").strip()
                        for el in item.findall(".//ht:news_item_url", namespaces=ns)
                        if el.text
                    ]
                    headline = " / ".join(news_titles[:2]) if news_titles else ""
                    snippet = snippets[0] if snippets else ""
                    item_url = news_urls[0] if news_urls else ""
                    if kw:
                        results.append({
                            "keyword": kw,
                            "heat": f"🔥 {traffic} 搜尋",
                            "score": _parse_traffic_score(traffic),
                            "headline": headline,
                            "snippet": snippet,
                            "url": item_url,
                            "source": "Google 熱搜即時榜",
                            "date": pub,
                            "suggested_aspect": guess_best_aspect(f"{kw} {headline}"),
                            "prompt_topic": (
                                f"熱門時事「{kw}」（相關新聞：{headline}；摘要：{snippet}）"
                                if headline
                                else kw
                            ),
                        })
                results.sort(key=lambda x: x["score"], reverse=True)
        except Exception as e:
            if log_cb:
                log_cb(f"[熱搜榜提醒] Google Trends 連線略過: {e}")

    else:
        seen = set()
        for q in cat.get("queries", []):
            encoded = urllib.parse.quote(q)
            url = f"https://news.google.com/rss/search?q={encoded}&hl=zh-TW&gl=TW&ceid=TW:zh-Hant"
            try:
                r = requests.get(url, headers=headers, timeout=15)
                if r.status_code != 200:
                    continue
                root = ET.fromstring(r.content)
                for idx, item in enumerate(root.findall(".//item")[:10], start=1):
                    title = (item.findtext("title") or "").strip()
                    clean_title = re.sub(r"\s*-\s*[^-]+$", "", title).strip()
                    desc = _strip_html_snippet(item.findtext("description") or "")
                    link_u = (item.findtext("link") or "").strip()
                    src_el = item.find("source")
                    src = src_el.text.strip() if (src_el is not None and src_el.text) else "新聞焦點"
                    pub = (item.findtext("pubDate") or "")[:16]
                    if clean_title and clean_title not in seen:
                        seen.add(clean_title)
                        results.append({
                            "keyword": clean_title[:28],
                            "heat": f"TOP {len(results) + 1} 熱議",
                            "score": 100 - idx,
                            "headline": clean_title,
                            "snippet": desc,
                            "url": link_u,
                            "source": src,
                            "date": pub,
                            "suggested_aspect": cat["default_aspect"],
                            "prompt_topic": f"{clean_title}（新聞重點：{desc[:90]}）" if desc else clean_title,
                        })
            except Exception as e:
                if log_cb:
                    log_cb(f"[新聞榜提醒] {e}")

    return results[:20]


def resolve_effective_aspect(aspect_id: str) -> Dict[str, Any]:
    if aspect_id != "auto_mix" and aspect_id in ASPECT_BY_ID:
        return ASPECT_BY_ID[aspect_id]
    rotation_pool = [
        "salary_tax",
        "retail_deals",
        "rent_subsidy",
        "bank_saving",
        "hot_news",
        "child_family",
        "stock_mood",
        "mortgage_home",
        "gov_lottery",
    ]
    hist = load_history()
    recent_badges = [h.get("aspect_badge", "").replace("✦", "").strip() for h in hist[:4]]
    candidates = [
        ASPECT_BY_ID[aid]
        for aid in rotation_pool
        if ASPECT_BY_ID[aid]["badge"] not in recent_badges
    ]
    return random.choice(candidates or [ASPECT_BY_ID["salary_tax"]])


def resolve_effective_hook(preferred_hook: str, aspect_id: str) -> Dict[str, str]:
    if preferred_hook != "auto" and preferred_hook in HOOK_BY_ID:
        return HOOK_BY_ID[preferred_hook]
    default_map = {
        "salary_tax": ["loss_aversion", "cheat_sheet", "ab_contrast"],
        "rent_subsidy": ["myth_buster", "micro_story", "cheat_sheet"],
        "child_family": ["ab_contrast", "cheat_sheet", "micro_story"],
        "bank_saving": ["ab_contrast", "loss_aversion", "micro_story"],
        "mortgage_home": ["loss_aversion", "ab_contrast", "micro_story"],
        "retail_deals": ["cheat_sheet", "ab_contrast", "micro_story"],
        "stock_mood": ["micro_story", "ab_contrast", "loss_aversion"],
        "gov_lottery": ["loss_aversion", "cheat_sheet", "myth_buster"],
        "hot_news": ["myth_buster", "ab_contrast", "loss_aversion"],
    }
    pool = default_map.get(aspect_id, ["loss_aversion", "ab_contrast", "micro_story", "myth_buster", "cheat_sheet"])
    hist = load_history()
    recent_hooks = [str(h.get("hook_used", "")) for h in hist[:2]]
    filtered = [hid for hid in pool if hid not in recent_hooks] or pool
    return HOOK_BY_ID[random.choice(filtered)]


def fetch_aspect_news(aspect: Dict[str, Any], log_cb) -> List[Dict[str, str]]:
    queries = aspect.get("queries") or ["台灣 省錢 優惠 補助"]
    picked = random.sample(queries, k=min(2, len(queries)))
    items: List[Dict[str, str]] = []
    seen = set()

    for q in picked:
        encoded = urllib.parse.quote(q)
        rss_url = f"https://news.google.com/rss/search?q={encoded}&hl=zh-TW&gl=TW&ceid=TW:zh-Hant"
        try:
            resp = requests.get(
                rss_url,
                headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"},
                timeout=15,
            )
            if resp.status_code != 200:
                continue
            root = ET.fromstring(resp.content)
            for item in root.findall(".//item")[:6]:
                title = (item.findtext("title") or "").strip()
                clean_title = re.sub(r"\s*-\s*[^-]+$", "", title).strip()
                desc = _strip_html_snippet(item.findtext("description") or "")
                link_u = (item.findtext("link") or "").strip()
                src_el = item.find("source")
                source = src_el.text.strip() if (src_el is not None and src_el.text) else ""
                if clean_title and clean_title not in seen:
                    seen.add(clean_title)
                    items.append({"title": clean_title, "snippet": desc, "source": source, "url": link_u})
        except Exception:
            pass

    log_cb(f"[情報雷達] 已蒐集 {len(items)} 則「{aspect['badge']}」最新台灣話題與摘要。")
    return items[:10]

# ==============================================================================
# 模組 2：兩階段「真實數據查證 ＋ 五大爆款鉤子劇本」AI 寫作引擎與網址守門員
# ==============================================================================
def get_recent_topics(limit: int = 10) -> List[str]:
    hist = load_history()
    return [h.get("topic", "") for h in hist[:limit] if h.get("topic")]


def sanitize_social_text(
    text: str,
    platform: str = "generic",
    fallback_url: str = OFFICIAL_PORTAL_URL,
    strip_opening_greeting: bool = True,
) -> str:
    """全域消毒守門員：攔截 404 裸根網域、移除無效寒暄開場白、修正各平台 UI 與互動指引錯誤。"""
    if not text:
        return ""
    s = str(text).strip()
    s = s.replace("早班", "").replace("晚班", "")

    # 1. 強制將任何未帶 /suansuan-tw 的裸根網域 garylee888.github.io 替換為有效深層連結（避免 404！）
    clean_fb_url = (fallback_url or OFFICIAL_PORTAL_URL).strip()
    s = re.sub(
        r"(?:https?://)?garylee888\.github\.io(?!/suansuan-tw)(?:/[^\s)）】」]*)?",
        clean_fb_url,
        s,
        flags=re.IGNORECASE,
    )

    # 2. 修正舊帳號代號為新品牌代號
    s = s.replace("@piking988", DEFAULT_SOCIAL_HANDLE)

    # 3. 修正 IG / 通用錯誤 UI 位置與不存在的「精選限動」說法
    s = s.replace("右上角收藏", "右下角收藏")
    s = re.sub(r"主頁精選限動(?:連結)?", "主頁個人檔案連結（Bio 傳送門）", s)
    s = re.sub(r"精選限動連結", "主頁個人檔案連結", s)

    # 4. Threads 不支援留言自動私訊，避免給出假承諾
    if platform == "threads":
        s = re.sub(r"自動私訊(?:試算機|連結)?給你", "放一樓留言給你（也可點主頁連結）", s)
        s = s.replace("私訊傳給你", "放一樓留言給你").replace("自動私訊", "一樓留言直達")

    # 5. 移除第一行拖垮停留率的機器人寒暄開場（「嗨大家好我是阿算！」等）
    if strip_opening_greeting:
        s = re.sub(
            r"^(?:嗨嗨|嗨大家(?:好)?|哈囉大家(?:好)?|大家早安|大家晚安|大家午安|早安|晚安|午安)[～~！!，,\s]*"
            r"(?:我是(?:你們的)?[^。！!\n]{0,18}阿算[🧮✨👋～~。！!，,\s]*)?",
            "",
            s,
        ).strip()
        s = re.sub(
            r"^我是(?:你們的)?(?:鄰居|居家)?工程師阿算[🧮✨👋～~。！!，,\s]*",
            "",
            s,
        ).strip()

    return s


def _safe_extract_json(raw_text: str) -> Dict[str, Any]:
    cleaned = re.sub(r"^```(?:json)?\s*", "", raw_text.strip(), flags=re.IGNORECASE)
    cleaned = re.sub(r"\s*```$", "", cleaned).strip()
    start_b = cleaned.find("{")
    end_b = cleaned.rfind("}")
    if start_b != -1 and end_b != -1:
        cleaned = cleaned[start_b : end_b + 1]
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        fixed = re.sub(r",\s*([}\]])", r"\1", cleaned)
        fixed = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", fixed)
        return json.loads(fixed)


def call_gemini_with_resilience(
    cfg: Dict[str, Any],
    prompt: str,
    log_cb,
    expect_json: bool = True,
    max_retries_per_model: int = 2,
    use_google_search: bool = False,
    temperature: float = 0.72,
    out_grounding: Optional[List[Dict[str, str]]] = None,
) -> Tuple[str, str, Dict[str, int], float]:
    api_key = cfg.get("gemini_api_key", "").strip()
    if not api_key:
        raise ValueError("尚未設定 Gemini API Key！請至「⚙️ 帳號與模型設定」填入 API Key。")

    billing_mode = cfg.get("billing_mode", "free")
    primary_model = cfg.get("gemini_model", "gemini-2.5-flash").strip() or "gemini-2.5-flash"
    auto_fallback = bool(cfg.get("auto_fallback", True))

    if billing_mode == "paid" and bool(cfg.get("stop_on_budget_exceeded", True)):
        budget = float(cfg.get("monthly_credit_usd", 10.0) or 0.0)
        spent = float(get_month_usage().get("spent_usd", 0.0))
        if budget > 0 and spent >= budget:
            raise RuntimeError(f"已達本月自訂預算上限 (${spent:.4f} / ${budget:.2f} USD)，已自動暫停呼叫。")

    if billing_mode == "free":
        m_info = MODEL_BY_ID.get(primary_model)
        if not m_info or not m_info["free_available"]:
            primary_model = "gemini-2.5-flash"

    model_queue = build_fallback_order(primary_model, billing_mode, auto_fallback)
    last_error_detail = ""
    search_tool_blocked = False

    for m_idx, model_id in enumerate(model_queue):
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_id}:generateContent?key={api_key}"
        enable_search_this_model = bool(use_google_search and not expect_json and not search_tool_blocked)

        for attempt in range(1, max_retries_per_model + 1):
            gen_config: Dict[str, Any] = {"temperature": temperature}
            if expect_json:
                gen_config["responseMimeType"] = "application/json"

            payload: Dict[str, Any] = {
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": gen_config,
            }
            if enable_search_this_model:
                payload["tools"] = [{"google_search": {}}]

            tag = "即時聯網查證數據與官方網址" if enable_search_this_model else "撰寫爆款腳本"
            log_cb(f"[AI 運算] 使用 {model_id} {tag}中...")
            try:
                resp = requests.post(url, json=payload, timeout=60)
                status = resp.status_code
                try:
                    data = resp.json()
                except Exception:
                    data = {"raw": resp.text[:200]}

                if status == 200:
                    candidates = data.get("candidates") or []
                    if not candidates:
                        raise RuntimeError("模型未回傳內容，請重試。")
                    cand0 = candidates[0]
                    parts = cand0.get("content", {}).get("parts", [])
                    text_parts = [p.get("text", "") for p in parts if not p.get("thought") and "text" in p]
                    raw_text = "".join(text_parts).strip() or "".join(p.get("text", "") for p in parts if "text" in p).strip()

                    if out_grounding is not None:
                        g_meta = cand0.get("groundingMetadata") or {}
                        for ch_obj in g_meta.get("groundingChunks") or []:
                            web_obj = ch_obj.get("web") or {}
                            u_str = (web_obj.get("uri") or "").strip()
                            t_str = (web_obj.get("title") or "").strip()
                            if u_str:
                                out_grounding.append({"uri": u_str, "title": t_str})

                    usage = data.get("usageMetadata") or {}
                    in_tok = int(usage.get("promptTokenCount", 0) or 0)
                    out_tok = int(usage.get("candidatesTokenCount", 0) or 0)
                    think_tok = int(usage.get("thoughtsTokenCount", 0) or 0)

                    cost_usd, _ = record_usage(model_id, billing_mode, in_tok, out_tok, think_tok)
                    tokens_dict = {"in": in_tok, "out": out_tok, "think": think_tok}
                    if billing_mode == "free":
                        log_cb(f"[AI 完成] {model_id} 完成（免費 $0｜輸入 {in_tok} / 輸出 {out_tok} tokens）")
                    else:
                        twd = cost_usd * float(cfg.get("usd_to_twd", 32.5) or 32.5)
                        log_cb(f"[AI 完成] {model_id} 完成（花費 ${cost_usd:.5f} USD ≈ NT${twd:.2f}）")
                    return raw_text, model_id, tokens_dict, cost_usd

                err_msg = data.get("error", {}).get("message", f"HTTP {status}")
                last_error_detail = f"{model_id}: {err_msg[:120]}"

                # 若該模型不支援 google_search 工具 (400) 或免費版搜尋工具達額度上限 (429)，自動關閉搜尋工具重試，改由 AI 官方網址推理＋即時 HTTP 驗證！
                if enable_search_this_model and status in (400, 429):
                    reason_s = "不支援聯網工具" if status == 400 else "免費版 Google 搜尋工具額度受限"
                    log_cb(f"  [查證自動降級] {model_id} {reason_s}，立即改用「AI 官方網址推理＋即時連線驗證」模式...")
                    enable_search_this_model = False
                    if status == 429:
                        search_tool_blocked = True
                    # 原地以無搜尋工具再呼叫一次（不受 max_retries_per_model=1 限制！）
                    retry_payload = {
                        "contents": [{"parts": [{"text": prompt}]}],
                        "generationConfig": gen_config,
                    }
                    try:
                        r2 = requests.post(url, json=retry_payload, timeout=35)
                        if r2.status_code == 200:
                            d2 = r2.json()
                            c2 = (d2.get("candidates") or [None])[0]
                            if c2:
                                p2 = c2.get("content", {}).get("parts", [])
                                tp2 = [p.get("text", "") for p in p2 if not p.get("thought") and "text" in p]
                                rt2 = "".join(tp2).strip() or "".join(p.get("text", "") for p in p2 if "text" in p).strip()
                                u2 = d2.get("usageMetadata") or {}
                                in2, out2, th2 = int(u2.get("promptTokenCount", 0) or 0), int(u2.get("candidatesTokenCount", 0) or 0), int(u2.get("thoughtsTokenCount", 0) or 0)
                                c_usd2, _ = record_usage(model_id, billing_mode, in2, out2, th2)
                                log_cb(f"[AI 完成] {model_id} 降級查證完成（輸入 {in2} / 輸出 {out2} tokens）")
                                return rt2, model_id, {"in": in2, "out": out2, "think": th2}, c_usd2
                    except Exception:
                        pass
                    if m_idx + 1 < len(model_queue):
                        break
                    continue

                if status in (503, 500, 504, 429, 404):
                    if m_idx + 1 < len(model_queue):
                        nxt = model_queue[m_idx + 1]
                        log_cb(f"  [自動無縫切換] {model_id} 尖峰忙碌，立即切換至 {nxt}...")
                        break
                    elif attempt < max_retries_per_model:
                        time.sleep(2.0)
                        continue
                raise RuntimeError(last_error_detail)

            except requests.exceptions.RequestException:
                last_error_detail = f"連線逾時或網路波動 ({model_id})"
                if m_idx + 1 < len(model_queue):
                    log_cb(f"  [自動無縫切換] {last_error_detail}，切換備援模型 {model_queue[m_idx + 1]}...")
                    break
                if attempt < max_retries_per_model:
                    time.sleep(2.0)
                    continue

    raise RuntimeError(f"所有可用模型皆暫時忙碌，請稍後再試。（{last_error_detail}）")


_SKIP_EVENT_DOMAINS = (
    "garylee888.github.io",
    "facebook.com",
    "instagram.com",
    "threads.net",
    "threads.com",
    "youtube.com",
    "youtu.be",
    "wikipedia.org",
    "google.com/search",
)


_NEWS_DOMAINS = (
    "cna.com.tw", "udn.com", "ltn.com.tw", "ettoday.net", "tvbs.com.tw", "chinatimes.com",
    "storm.mg", "yahoo.com", "setn.com", "nownews.com", "cmoney.tw", "teepr.com", "neww.tw",
    "mirrormedia.mg", "businesstoday.com.tw", "bnext.com.tw", "pts.org.tw", "ftvnews.com.tw",
    "news.ebc.net.tw", "msn.com", "line.me/zh-hant/article", "today.line.me",
)
_UA_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
    "Accept-Language": "zh-TW,zh;q=0.9,en;q=0.8",
}


def _unwrap_google_redirect(u: str) -> str:
    """Google Grounding 回傳的 vertexaisearch 轉址：直接讀取 302 Location 標頭取得真實網址（不必真的連到目標站）。"""
    if "vertexaisearch.cloud.google.com" not in u.lower():
        return u
    try:
        r = requests.get(u, headers=_UA_HEADERS, timeout=8, allow_redirects=False)
        loc = (r.headers.get("Location") or r.headers.get("location") or "").strip()
        r.close()
        if loc.startswith(("http://", "https://")):
            return loc
    except Exception:
        pass
    return ""


def _resolve_single_candidate_url(raw_url: str, from_grounding: bool = False) -> Optional[str]:
    """解析並驗證候選網址。
    - 修正：若深層活動子路徑回傳 404，對台灣官方網域（.gov.tw / .org.tw / .com.tw）自動驗證該主辦單位官方首頁作為保底。
    - 修正：避免部分台灣官網（如 taiwan.net.tw）因無 cookie 被跳轉至 eng. 英文版。
    """
    u = (raw_url or "").strip().rstrip(".,;:)）】」'\"`*")
    if not u.startswith(("http://", "https://")):
        return None
    u = _unwrap_google_redirect(u)
    if not u:
        return None
    low_init = u.lower()
    if any(bad in low_init for bad in _SKIP_EVENT_DOMAINS):
        return None

    def _try_fetch(target_u: str) -> Tuple[Optional[int], str, Optional[str]]:
        try:
            r = requests.get(target_u, headers=_UA_HEADERS, timeout=8, allow_redirects=True, stream=True)
            final_u = (r.url or target_u).strip()
            code = r.status_code
            r.close()
            # 防止台灣中文官網被自動跳轉到 eng. 英文首頁
            if "eng." in final_u.lower() and "eng." not in target_u.lower():
                final_u = target_u
            return code, final_u, None
        except Exception as exc:
            return None, target_u, str(exc).lower()

    code, final_u, err_msg = _try_fetch(u)
    if err_msg is not None:
        if any(dns_e in err_msg for dns_e in ("name or service not known", "getaddrinfo failed", "nodename nor servname")):
            return None
        return u if from_grounding else None

    low_f = final_u.lower()
    if any(bad in low_f for bad in _SKIP_EVENT_DOMAINS) or "news.google.com/rss/" in low_f:
        return None

    # 攔截台灣網站常見的「軟 404 / 錯誤導向頁」（例如全家 Error/Busy.html?aspxerrorpath=... 回傳 HTTP 200）
    if any(err_pat in low_f for err_pat in ("/error/", "aspxerrorpath=", "/404", "notfound", "error.html", "error.aspx", "page-not-found")):
        code = 404

    if code is not None and code < 400:
        return final_u

    # 深層路徑 404/410 時：若網域是可信台灣官方網域（非新聞站），嘗試驗證其官方首頁！
    if code in (404, 410):
        parsed = urllib.parse.urlparse(u)
        host = (parsed.netloc or "").lower()
        if parsed.path and parsed.path not in ("/", "") and not any(nd in host for nd in _NEWS_DOMAINS):
            if any(host.endswith(suf) for suf in (".gov.tw", ".org.tw", ".com.tw", ".edu.tw", ".tw")):
                root_u = f"{parsed.scheme}://{parsed.netloc}/"
                rc, rfinal, rerr = _try_fetch(root_u)
                if rerr is None and rc is not None and (rc < 400 or (from_grounding and rc in (401, 403))):
                    return rfinal
        return None

    # 403/401/405/429/5xx：多為台灣官網（如萊爾富、部分政府站）擋爬蟲，在瀏覽器皆可正常開啟
    if from_grounding or any(k in low_f for k in (".gov.tw", ".org.tw", ".com.tw", "line.me/")):
        return final_u
    return None


def _score_event_candidate(resolved: str, title: str, kw_tokens: List[str], base_bonus: int) -> int:
    low_u = resolved.lower()
    score = base_bonus
    if ".gov.tw" in low_u:
        score += 150
    elif ".org.tw" in low_u or "line.me/r/ti/p/" in low_u:
        score += 100
    elif any(news_d in low_u for news_d in _NEWS_DOMAINS):
        score -= 40  # 新聞報導不是官方活動頁，只在完全找不到官方網址時才備援
    elif any(ev_k in low_u for ev_k in ("event", "activity", "lottery", "subsidy", "apply", "campaign", "award", "winner", "promo")):
        score += 70
    else:
        score += 40  # 非新聞的獨立活動網域（如 xxx-lottery.tw、品牌活動站）
    # 首頁型網址（只有網域）略扣分，活動專頁優先
    path_part = re.sub(r"^https?://[^/]+", "", resolved).strip("/")
    if not path_part:
        score -= 10
    combined_meta = f"{title} {resolved}".lower()
    for kt in kw_tokens:
        if kt.lower() in combined_meta:
            score += 15
    return score


def resolve_and_verify_event_url(
    topic_context: str,
    grounding_chunks: List[Dict[str, str]],
    ai_memo: str,
    news_items: List[Dict[str, str]],
    manual_url: str,
    log_cb,
) -> Tuple[str, str]:
    """從手動輸入、AI 標註的 OFFICIAL_URL、Google Grounding、官方白名單中，選出『該活動的官方網址』（絕不使用自家網站）。"""
    if manual_url and manual_url.strip():
        mu = manual_url.strip()
        if not mu.startswith(("http://", "https://")):
            mu = "https://" + mu
        return mu, "本篇活動／查詢官方頁面"

    candidates: List[Tuple[str, str, bool, int]] = []  # (raw_url, title, trusted, bonus)

    # 1. 擷取 AI 標註的 OFFICIAL_URL（同時相容純網址與 Markdown [名稱](https://...) 格式！）
    for m in re.finditer(r"OFFICIAL_URL[\*\s]*[:：][^\n]*?(https?://[^\s)）】」\]\"'>`]+)", ai_memo or "", flags=re.IGNORECASE):
        candidates.append((m.group(1), "官方活動／公告專頁", True, 120))

    # 2. 擷取查證筆記中的其他網址（亦相容 Markdown）
    for m in re.finditer(r"(https?://[^\s)）】」\]\"'>`]+)", ai_memo or ""):
        u_found = m.group(1)
        if not any(u_found == c[0] for c in candidates):
            candidates.append((u_found, "主辦單位官方頁面", True, 50))

    # 3. 比對台灣官方政府／超商／縣市觀光權威入口白名單（命中關鍵字越長分數越高）
    ctx_low = (topic_context or "").lower()
    for kws, label_kn, url_kn in KNOWN_OFFICIAL_EVENT_URLS:
        matched_kws = [k for k in kws if k.lower() in ctx_low]
        if matched_kws:
            kw_bonus = 60 + min(30, max(len(k) for k in matched_kws) * 5)
            candidates.append((url_kn, label_kn, True, kw_bonus))

    # 4. Google Search Grounding 真實來源
    for ch in grounding_chunks[:10]:
        candidates.append((ch.get("uri", ""), ch.get("title", ""), True, 45))

    # 5. 新聞來源連結保底
    for n in news_items[:3]:
        nu = (n.get("url") or "").strip()
        if nu and "news.google.com/rss/" not in nu:
            candidates.append((nu, n.get("title", "完整新聞與辦法詳情"), False, 0))

    kw_tokens = [w for w in re.findall(r"[\u4e00-\u9fff]{2,4}|[A-Za-z0-9]{3,}", topic_context or "") if len(w) >= 2][:12]

    best_url, best_title, best_score = "", "", -999
    seen_raw = set()
    seen_resolved = set()
    for raw_u, raw_t, trusted, base_bonus in candidates[:24]:
        if not raw_u or raw_u in seen_raw:
            continue
        seen_raw.add(raw_u)
        resolved = _resolve_single_candidate_url(raw_u, from_grounding=trusted)
        if not resolved or resolved in seen_resolved:
            continue
        seen_resolved.add(resolved)
        score = _score_event_candidate(resolved, raw_t, kw_tokens, base_bonus)
        if score > best_score:
            best_score = score
            best_url = resolved
            best_title = raw_t.strip() or ("官方活動／申辦專區" if ".gov.tw" in resolved.lower() else "本篇活動官方頁面")

    if best_url:
        low_b = best_url.lower()
        if any(nd in low_b for nd in _NEWS_DOMAINS):
            log_cb(f"[直達連結提醒] 未找到官方頁面，暫以新聞報導網址備援：{best_url}（建議手動貼上官方網址）")
        else:
            log_cb(f"[直達連結鎖定] 已鎖定官方活動網址：{best_url}")
    return best_url, best_title


def find_official_url_second_pass(cfg: Dict[str, Any], topic: str, log_cb) -> Tuple[str, str]:
    """第二輪專門搜尋：只請 AI 找出『該活動主辦單位的官方網址』。"""
    prompt = f"""請用 Google 搜尋找出以下台灣活動／補助／抽獎的「主辦單位官方活動網頁或報名／查詢網址」：
{topic}

規則：
- 只要官方主辦單位的網址（例如 .gov.tw 政府網站、主辦單位專屬活動網站、官方 LINE 帳號），不要新聞媒體報導網址。
- 只輸出兩行，格式固定：
OFFICIAL_URL: https://...
NAME: 官方頁面名稱"""
    chunks: List[Dict[str, str]] = []
    try:
        memo, _, _, _ = call_gemini_with_resilience(
            cfg, prompt, log_cb, expect_json=False, max_retries_per_model=1,
            use_google_search=True, temperature=0.0, out_grounding=chunks,
        )
    except Exception as e:
        log_cb(f"[官方網址第二輪搜尋失敗] {e}")
        return "", ""
    name_m = re.search(r"NAME\s*[:：]\s*(.+)", memo or "")
    u, t = resolve_and_verify_event_url(topic, chunks, memo, [], "", log_cb)
    if u and name_m and not any(nd in u.lower() for nd in _NEWS_DOMAINS):
        t = name_m.group(1).strip()[:40]
    return u, t


def research_facts_with_grounding(
    cfg: Dict[str, Any],
    aspect: Dict[str, Any],
    news_items: List[Dict[str, str]],
    custom_topic: str,
    manual_event_url: str,
    log_cb,
) -> Tuple[str, float, str, str]:
    """階段 1：聯網查證新聞事件的確切金額、資格、步驟與『官方活動／查詢直達網址』，嚴禁硬湊無關補助！"""
    base_facts = aspect.get("fact_pack", "")
    topic_ctx = custom_topic.strip() or " ".join(n["title"] for n in news_items[:3]) or aspect["label"]

    if not bool(cfg.get("enable_search_grounding", True)):
        ev_u, ev_t = resolve_and_verify_event_url(topic_ctx, [], "", news_items, manual_event_url, log_cb)
        memo = base_facts if not custom_topic.strip() else f"【聚焦指定話題】：{custom_topic}"
        return memo, 0.0, ev_u, ev_t

    news_lines = "\n".join(
        f"- {n['title']}" + (f"｜摘要：{n['snippet']}" if n.get("snippet") else "")
        for n in news_items[:6]
    ) or "（請聚焦台灣最新民生省錢／補助／理財規定）"

    target_desc = (
        f"指定核心話題：{custom_topic.strip()}（⚠️ 請 100% 聚焦查證此單一活動／新聞本身的官方規則，切勿混入其他不相關補助！）"
        if custom_topic.strip()
        else f"請從以下近期台灣話題中，選出『最有省錢或抽獎好康價值、且讀者最想直接點連結參加/查詢』的一題深入查證：\n{news_lines}"
    )

    research_prompt = f"""請擔任台灣民生與官方活動查核員，利用 Google 搜尋針對以下目標查出最新、最準確的資訊：

【調查目標】：{target_desc}

請用繁體中文輸出：
1. 第一行請務必給出該活動／補助／中獎名單查詢的官方網址（若無獨立官網則給出最完整權威的公告頁網址），格式固定為：
   OFFICIAL_URL: https://...
2. 條列 4～6 點「該活動／話題本身的硬核事實與具體台幣數字」：
   - 主辦單位與活動名稱
   - 誰符合資格（人數或條件門檻）
   - 確切獎項價值、補助金額、折數或省下多少錢
   - 民眾要怎麼參加／怎麼查詢中獎名單／截止日期（一步一步寫清楚）
⚠️ 嚴格禁止把跟本話題無關的其他補助（例如在機車抽獎文裡硬塞冷氣退稅或租屋補助）混進來！"""

    grounding_chunks: List[Dict[str, str]] = []
    try:
        fact_memo, _, _, cost = call_gemini_with_resilience(
            cfg,
            research_prompt,
            log_cb,
            expect_json=False,
            max_retries_per_model=1,
            use_google_search=True,
            temperature=0.15,
            out_grounding=grounding_chunks,
        )
        ev_u, ev_t = resolve_and_verify_event_url(
            f"{topic_ctx} {fact_memo[:120]}", grounding_chunks, fact_memo, news_items, manual_event_url, log_cb
        )
        # 活動型話題若仍找不到官方網址（或只找到新聞報導），再進行一次「只找官方網址」的專門搜尋
        if (not manual_event_url) and is_event_topic(topic_ctx, fact_memo[:200]) and (
            not ev_u or any(nd in ev_u.lower() for nd in _NEWS_DOMAINS)
        ):
            log_cb("[官方網址] 第一輪未鎖定官方頁面，啟動第二輪專門搜尋主辦單位官網...")
            u2, t2 = find_official_url_second_pass(cfg, topic_ctx, log_cb)
            if u2 and not any(nd in u2.lower() for nd in _NEWS_DOMAINS):
                ev_u, ev_t = u2, t2
            elif u2 and not ev_u:
                ev_u, ev_t = u2, t2
        # 唯有當沒有指定特定新聞話題時，才附上常駐知識庫作為補充參考，徹底杜絕「機車抽獎硬湊冷氣補助」！
        if custom_topic.strip():
            combined = f"【即時查證活動硬數據】\n{fact_memo.strip()}"
        else:
            combined = f"【即時查證活動硬數據】\n{fact_memo.strip()}\n\n【同領域參考基準（僅在直接相關時引用）】\n{base_facts}"
        return combined, cost, ev_u, ev_t
    except Exception as e:
        log_cb(f"[數據查證提醒] 改用基礎知識庫 ({e})")
        ev_u, ev_t = resolve_and_verify_event_url(topic_ctx, [], "", news_items, manual_event_url, log_cb)
        return (f"【指定話題】：{custom_topic}" if custom_topic.strip() else base_facts), 0.0, ev_u, ev_t


def apply_lazy_reader_links_to_texts(
    fb_post: str,
    fb_first_comment: str,
    ig_post: str,
    threads_post: str,
    threads_first_reply: str,
    event_url: str,
    event_label: str,
    deep_link: str,
    portal_url: str,
    handle: str,
    kw: str,
    direct_in_post: bool = True,
    event_mode: bool = False,
) -> Dict[str, str]:
    """【懶人零搜尋保證器】
    - 有官方活動網址：三平台只附『該活動的官方網址』，並把文中所有自家網站連結替換成官方網址。
    - 活動型話題但找不到官方網址：移除所有自家網站連結（不誤導讀者），由主程式提醒手動補上官方網址。
    - 一般試算型話題：才附上阿算免費試算工具連結。
    """
    ev_u = (event_url or "").strip()
    ev_lbl = (event_label or "本篇活動官方頁面").strip()

    def _insert_before_tail(body: str, block: str) -> str:
        m_tail = re.search(r"\n+(?=[#※（(](?:算算日子|實際|溫馨提醒|註[:：]|相關活動|免責))|\n+#[^\s#]+|\n+免責聲明", body)
        if m_tail:
            pos = m_tail.start()
            return body[:pos].rstrip() + block + "\n\n" + body[pos:].lstrip()
        return body + block

    # ===== 情境 A：已鎖定官方活動網址 =====
    if ev_u:
        fb_clean = strip_self_site_links(fb_post.strip(), replacement=ev_u)
        th_clean = strip_self_site_links(threads_post.strip(), replacement=ev_u)
        ig_clean = strip_self_site_links(ig_post.strip())

        if direct_in_post and ev_u not in fb_clean:
            fb_clean = _insert_before_tail(
                fb_clean, f"\n\n👇 懶人免自己查！官方活動／查詢頁面直接點：\n🔗 {ev_lbl}：{ev_u}"
            )
        fb_fc_clean = (
            f"🔗 懶得往上滑？【{ev_lbl}】官方連結放這，直接點不用自己搜尋 👇\n👉 {ev_u}\n\n"
            f"⚠️ 請認明官方網址，勿點陌生簡訊或私訊連結，避免詐騙！"
        )

        if direct_in_post and ev_u not in th_clean:
            suffix_line = f"\n\n🔗 官方連結直接點：{ev_u}"
            max_body = 492 - len(suffix_line)
            if len(th_clean) > max_body:
                th_clean = th_clean[: max(120, max_body - 3)].rstrip() + "..."
            th_clean = th_clean + suffix_line
        elif len(th_clean) > 492:
            th_clean = th_clean[:489] + "..."
        th_fr_clean = f"🔗 補上【{ev_lbl[:24]}】官方連結，直接點不用自己 Google 👇\n{ev_u}"[:490]

        if "留言【連結】" not in ig_clean:
            ig_cta_line = (
                f"\n\n💬 懶得自己上網查？直接在底下留言【連結】，"
                f"阿算把「本篇官方活動／查詢網址」直接傳給你！"
            )
            m_ig_hash = re.search(r"\n+#[^\s#]+", ig_clean)
            if m_ig_hash:
                pos = m_ig_hash.start()
                ig_clean = ig_clean[:pos].rstrip() + ig_cta_line + "\n\n" + ig_clean[pos:].lstrip()
            else:
                ig_clean = ig_clean + ig_cta_line

    # ===== 情境 B：活動型話題，但尚未找到官方網址 → 絕不放自家網站冒充活動連結 =====
    elif event_mode:
        fb_clean = strip_self_site_links(fb_post.strip())
        th_clean = strip_self_site_links(threads_post.strip())[:492]
        ig_clean = strip_self_site_links(ig_post.strip())
        fb_fc_clean = ""
        th_fr_clean = ""

    # ===== 情境 C：一般試算／理財型話題 → 附阿算免費試算工具 =====
    else:
        fb_clean = fb_post.strip()
        if direct_in_post and deep_link and deep_link not in fb_clean:
            fb_clean = _insert_before_tail(
                fb_clean, f"\n\n👇 懶人免翻表格！直接點下方連結拉滑桿 5 秒試算：\n🧮 免費線上試算機直達：{deep_link}"
            )
        fb_fc_clean = fb_first_comment.strip()
        if deep_link not in fb_fc_clean:
            fb_fc_clean = f"🧮 阿算幫大家準備好的免費 5 秒試算機在這邊（免註冊直接拉滑桿）：\n👉 {deep_link}\n📂 全部工具總覽：{portal_url}"

        th_clean = threads_post.strip()
        if direct_in_post and deep_link and deep_link not in th_clean:
            suffix_line = f"\n\n🔗 免費試算直接點：{deep_link}"
            max_body = 492 - len(suffix_line)
            if len(th_clean) > max_body:
                th_clean = th_clean[: max(120, max_body - 3)].rstrip() + "..."
            th_clean = th_clean + suffix_line
        elif len(th_clean) > 492:
            th_clean = th_clean[:489] + "..."
        th_fr_clean = threads_first_reply.strip()
        if deep_link not in th_fr_clean:
            th_fr_clean = f"補上阿算寫的免費 5 秒試算機傳送門，直接點拉滑桿就能算 👇\n{deep_link}"
        th_fr_clean = th_fr_clean[:490]
        ig_clean = ig_post.strip()

    return {
        "fb_post": fb_clean,
        "fb_first_comment": fb_fc_clean,
        "ig_post": ig_clean,
        "threads_post": th_clean,
        "threads_first_reply": th_fr_clean,
    }


def _ensure_valid_carousel_structure(
    raw_res: Dict[str, Any],
    aspect: Dict[str, Any],
    deep_link: str,
    portal_url: str,
    event_url: str = "",
    event_label: str = "",
) -> Dict[str, Any]:
    """確保 4 頁輪播圖卡與向下相容單卡資料皆完整飽滿、無懸空冒號、無空泛口號，且活動文自動對應直達入口。"""
    carousel = raw_res.get("carousel") if isinstance(raw_res.get("carousel"), dict) else {}
    theme = str(carousel.get("theme") or aspect.get("theme") or "emerald").strip()
    if theme not in CARD_THEMES:
        theme = aspect.get("theme", "emerald")

    kw = aspect.get("keyword", "試算")
    ev_u = (event_url or "").strip()
    ev_lbl = (event_label or "官方活動／查詢入口").strip()

    cover = carousel.get("cover") if isinstance(carousel.get("cover"), dict) else {}
    cover_tag = str(cover.get("tag") or raw_res.get("card_tag") or f"台灣家庭必收｜{aspect['badge']}").strip()
    cover_title = str(cover.get("title") or raw_res.get("card_title") or "沒算過真的虧大了！這張對照表先存起來").strip()
    shock_stat = str(cover.get("shock_stat") or raw_res.get("card_highlight") or "一年最高差 $5,000+").strip()
    sub_hook = str(cover.get("sub_hook") or "90% 的人沒注意到的細節，往左滑 30 秒看實算差距").strip()

    tbl = carousel.get("table_slide") if isinstance(carousel.get("table_slide"), dict) else {}
    tbl_title = str(tbl.get("title") or "真實數據對照表｜兩種作法差多少？").strip()
    headers = tbl.get("headers") if isinstance(tbl.get("headers"), list) and len(tbl.get("headers")) >= 3 else ["對照項目", "一般沒注意", "內行精算作法"]
    headers = [str(x).strip()[:10] for x in headers[:3]]
    raw_rows = tbl.get("rows") if isinstance(tbl.get("rows"), list) else []
    clean_rows: List[List[str]] = []
    for r in raw_rows[:4]:
        if isinstance(r, list) and len(r) >= 3:
            clean_rows.append([str(r[0]).strip(), str(r[1]).strip(), str(r[2]).strip()])
    if len(clean_rows) < 3:
        clean_rows = [
            ["日常預設作法", "漏看資格或忘記登錄期限", "直接錯失抽獎與補助回饋"],
            ["花 30 秒核對", "點貼文直達連結確認資格", "符合門檻立即領取或對獎"],
            ["搭配阿算工具", "免自己到處搜尋公文表格", "一鍵直達官方入口與試算機"],
        ]
    takeaway = str(tbl.get("takeaway") or "結論：不用到處搜尋，點本篇附上的直達連結 30 秒就能確認資格！").strip()

    st_slide = carousel.get("steps_slide") if isinstance(carousel.get("steps_slide"), dict) else {}
    st_title = str(st_slide.get("title") or "照著做不吃虧｜3 步實戰檢核清單").strip()
    raw_steps = st_slide.get("steps") if isinstance(st_slide.get("steps"), list) else []
    clean_steps: List[Dict[str, str]] = []
    for idx, s_item in enumerate(raw_steps[:3], start=1):
        if isinstance(s_item, dict):
            h = str(s_item.get("head") or f"關鍵檢查 {idx}").strip()
            d = str(s_item.get("desc") or "").strip()
            if d:
                clean_steps.append({"head": h, "desc": d})
        elif isinstance(s_item, str) and s_item.strip():
            clean_steps.append({"head": f"實戰重點 {idx}", "desc": s_item.strip()})

    fallback_bullets = raw_res.get("card_bullets") if isinstance(raw_res.get("card_bullets"), list) else []
    while len(clean_steps) < 3:
        idx = len(clean_steps) + 1
        default_step = "直接點貼文附上的官方活動連結查詢資格" if ev_u else "打開阿算免費試算機，5 秒對照自家最新數字"
        fb_b = str(fallback_bullets[idx - 1]).strip() if idx - 1 < len(fallback_bullets) else default_step
        clean_steps.append({"head": f"必看重點 {idx}", "desc": fb_b})

    cta_s = carousel.get("cta_slide") if isinstance(carousel.get("cta_slide"), dict) else {}
    if ev_u:
        cta_title = str(cta_s.get("title") or "懶人免自己查！官方直達連結幫你放好了").strip().rstrip("：:")
        if "試算機寫好了" in cta_title or "計算機寫好了" in cta_title:
            cta_title = "懶人免自己查！官方直達連結幫你放好了"
        ev_short_lbl = ev_lbl if len(ev_lbl) <= 16 else (ev_lbl[:15].rstrip("・- ") + "…")
        cta_benefit = f"免自己 Google・一點直達【{ev_short_lbl}】"
        act_1 = str(cta_s.get("action_primary") or "先按貼文右下角【收藏】對獎或申辦前不怕找不到").strip().rstrip("：:")
        act_2 = "FB／脆直接點內文連結！IG 底下留言【連結】秒傳官方網址給你"
    else:
        cta_title = str(cta_s.get("title") or "免翻公文！阿算把免費計算機寫好了").strip().rstrip("：:")
        cta_benefit = str(cta_s.get("benefit") or "免註冊・零廣告・拉動滑桿 5 秒算出你家能省多少錢").strip().rstrip("：:")
        act_1 = str(cta_s.get("action_primary") or "先按貼文右下角【收藏】發薪日或申辦前隨時拿出來對照").strip().rstrip("：:")
        act_2 = str(cta_s.get("action_secondary") or f"FB／脆直接點內文連結，IG 點主頁或留言【{kw}】領試算機！").strip().rstrip("：:")

    norm_carousel = {
        "theme": theme,
        "cover": {
            "badge": aspect["badge"],
            "tag": cover_tag,
            "title": cover_title,
            "shock_stat": shock_stat,
            "sub_hook": sub_hook,
        },
        "table_slide": {
            "title": tbl_title,
            "headers": headers,
            "rows": clean_rows[:3],
            "takeaway": takeaway,
        },
        "steps_slide": {
            "title": st_title,
            "steps": clean_steps[:3],
        },
        "cta_slide": {
            "title": cta_title,
            "benefit": cta_benefit,
            "action_primary": act_1,
            "action_secondary": act_2,
            "deep_link": deep_link,
            "portal_url": portal_url,
            "event_url": ev_u,
            "event_label": ev_lbl if ev_u else "",
        },
    }

    raw_res["carousel"] = norm_carousel
    raw_res["card_tag"] = cover_tag
    raw_res["card_title"] = cover_title
    raw_res["card_highlight"] = shock_stat
    raw_res["card_bullets"] = [f"{s['head']}：{s['desc']}" for s in clean_steps[:3]]
    raw_res["card_cta"] = act_2 if ev_u else f"按右下角收藏・點內文連結或留言【{kw}】領試算機"
    return raw_res


def generate_content_with_gemini(
    cfg: Dict[str, Any],
    aspect: Dict[str, Any],
    news_items: List[Dict[str, str]],
    custom_topic: str,
    log_cb,
    manual_event_url: str = "",
) -> Dict[str, Any]:
    portal_url = cfg.get("website_url", OFFICIAL_PORTAL_URL).strip() or OFFICIAL_PORTAL_URL
    deep_link = aspect.get("deep_link") or portal_url
    kw = aspect.get("keyword", "試算")
    handle = normalize_social_handle(cfg.get("social_handle", DEFAULT_SOCIAL_HANDLE))
    direct_in_post = bool(cfg.get("direct_link_in_post", True))

    chosen_hook = resolve_effective_hook(cfg.get("preferred_hook", "auto"), aspect["id"])
    recent_topics = get_recent_topics(10)
    avoid_text = "、".join(recent_topics) if recent_topics else "無"

    # 階段 1：真實數據查證 ＋ 自動擷取並驗證該活動／中獎查詢的官方直達網址！
    grounded_facts, research_cost, event_url, event_label = research_facts_with_grounding(
        cfg, aspect, news_items, custom_topic, manual_event_url, log_cb
    )

    news_text = "\n".join(
        f"- {n['title']} ({n['source']})" + (f"｜摘要：{n['snippet']}" if n.get("snippet") else "")
        for n in news_items
    ) if news_items else "（請依下方已查證之台灣精算硬數據發揮）"

    topic_hint = (
        f"【指定核心話題（全篇 100% 聚焦此話題，嚴禁混入無關補助！）】：{custom_topic}"
        if custom_topic.strip()
        else "請從下方台灣近期熱門話題與硬數據中，挑選最能引發『收藏＋轉傳給家人』的一題深入精算："
    )

    event_mode = bool(event_url) or is_event_topic(custom_topic, aspect["label"], grounded_facts[:260])
    primary_target_url = event_url if event_mode else deep_link

    if event_url:
        event_link_directive = (
            f"【本篇必附主辦單位官方活動／查詢網址】：`{event_url}`（名稱：{event_label}）\n"
            f"⚠️【絕對禁止附自家網站連結】：本篇是外部活動／抽獎／補助，讀者點自家網站 `{portal_url}` 根本看不到這個活動！\n"
            f"因此三平台貼文與一樓留言【嚴禁出現任何 `garylee888.github.io` 網址】，只能放本篇的官方活動網址 `{event_url}`：\n"
            f"  • Facebook (`fb_post`)：{'請在內文結尾（Hashtag 前）直接附上官方活動網址 ' + event_url + '，讓讀者一點就開！' if direct_in_post else '請在 fb_first_comment 附上官方活動網址 ' + event_url}\n"
            f"  • Threads (`threads_post`)：{'請在串文最後一行直接附上可點擊官方網址 ' + event_url + '（全篇總長嚴格控制在 360 字內），並在 threads_first_reply 再補一次！' if direct_in_post else '請在 threads_first_reply 附上官方活動網址 ' + event_url}\n"
            f"  • Instagram (`ig_post`)：因 IG 內文網址無法直接點擊，請明確引導讀者『底下留言【連結】，阿算直接把本篇官方活動／查詢網址傳給你！』。"
        )
    elif event_mode:
        event_link_directive = (
            f"⚠️【本篇為外部活動／抽獎／補助，嚴禁附自家網站連結】：\n"
            f"本篇尚未鎖定外部官方網址，【絕對禁止】把 `{portal_url}` 或任何 `garylee888.github.io` 網址寫成活動查詢連結！\n"
            f"請勿在內文放任何網址，僅說明活動資格、獎項、查詢步驟與防詐騙提醒（留待發布前手動補上官方活動網址）。"
        )
    else:
        event_link_directive = (
            f"【本篇專屬免費工具直達網址】：`{deep_link}`（總入口：`{portal_url}`）\n"
            f"現代讀者懶得自己找網址！請務必做到：\n"
            f"  • Facebook (`fb_post`)：{'請在內文結尾（Hashtag 前）直接附上免費試算直達網址 ' + deep_link + '，同時在 fb_first_comment 再備份一次！' if direct_in_post else '請在 fb_first_comment 附上 ' + deep_link}\n"
            f"  • Threads (`threads_post`)：{'請在串文最後一行直接附上可點擊網址 ' + deep_link + '（全篇總長嚴格控制在 360 字內），並在 threads_first_reply 再補一次！' if direct_in_post else '請在 threads_first_reply 附上 ' + deep_link}\n"
            f"  • Instagram (`ig_post`)：引導『點主頁 {handle} 個人檔案連結，或底下留言【{kw}】直接傳給你』。"
        )

    prompt = f"""你是台灣高互動家庭省錢精算創作者「算算日子｜阿算（{handle}）」。
你的核心任務是寫出**「資訊密度極高、有真實數字反差、附上懶人一鍵直達連結、讓人忍不住按收藏與轉傳給家人」**的爆款社群貼文與 4 頁滑動懶人包！

==================== 鐵律（違反即失敗） ====================
1. 【嚴禁無效寒暄開場】：三平台貼文第一句**絕對禁止**寫「嗨大家好」、「我是你們的鄰居工程師阿算」、「早安」等自我介紹！第一句必須直接進入【{chosen_hook['label']}】：{chosen_hook['rule']}（阿算的名字請在第二段自然帶出即可）。
2. 【徹底消滅空洞廢話】：禁止寫「超快速、安全又安心、零成本搶好康」這類空泛宣導詞！每一段、每一張圖卡都必須有**具體台幣金額（NT$）、人數／機率、資格門檻或明確期限**！
3. 【嚴禁東拼西湊無關補助（防離題鐵律！）】：當有指定話題或特定新聞活動時（例如機車零違規抽獎、特定文化幣／國旅活動），**整篇三平台文案與 4 張圖卡必須 100% 緊扣該活動本身的資格、獎項金額、中獎率／名額對照與查詢領獎步驟**！**絕對禁止**硬把毫不相干的其他補助（例如在機車抽獎文裡硬塞冷氣冰箱退稅、租屋補助或無關試算）硬湊進表格或內文！
4. 【懶人直達連結鐵律（現代人不想自己搜尋！）】：
{event_link_directive}
   （嚴禁輸出裸網域 `garylee888.github.io/`，該網址為 404！）
5. 【三平台原生語氣與差異化】：
   - **Facebook (`fb_post`)**：生活情境感＋清楚的重點／數字對照條列＋懶人直達網址＋引發共鳴的結尾提問＋4~5個精準 Hashtag＋免責小字。
   - **Instagram (`ig_post`)**：前兩行是超強數字懸念鉤子！分段俐落好讀，引導「先按貼文右下角收藏📌」（絕不可寫右上角！），留言【連結】或【{kw}】領直達網址＋6~8個高搜尋量繁中 Hashtag。
   - **Threads (`threads_post`)**：160～330 字元內！純正台灣「脆體」真人聊天口吻，文末拋出一個超好回答的「二選一生活提問」，並附上直達連結。

【本篇內容面相】：{aspect['label']}
【撰寫策略】：{aspect['directive']}
{topic_hint}

【已查證之台灣真實活動／精算硬數據（請優先引用真實數字與規則！）】
{grounded_facts}

【近期新聞熱議參考】
{news_text}

【近期已發過的主題（請換全新切角，勿重複）】
{avoid_text}

請嚴格輸出「純 JSON 物件」，結構如下：
{{
  "topic": "15字內精準主題（含核心亮點，供去重紀錄）",
  "hook_used": "{chosen_hook['id']}",
  "fb_post": "Facebook 主文（無寒暄開場、100%聚焦主題數據條列、附上直達連結、結尾提問）",
  "fb_first_comment": "FB 一樓自動留言（{'附上本篇官方活動網址 ' + event_url if event_url else ('' if event_mode else '親切附上專屬試算網址 ' + deep_link)}）",
  "ig_post": "Instagram 完整貼文（前兩行強鉤子＋重點條列＋引導按右下角收藏＆{'留言【連結】領官方活動網址' if event_mode else f'留言【{kw}】領試算機'}）",
  "threads_post": "Threads 主串文（160~330字純脆體口吻＋具體數字＋二選一提問{'＋官方連結' if event_url else ''}）",
  "threads_first_reply": "Threads 一樓自動回覆（{'附上官方活動網址 ' + event_url if event_url else ('' if event_mode else '附上試算網址 ' + deep_link)}）",
  "carousel": {{
    "theme": "{aspect.get('theme', 'emerald')}",
    "cover": {{
      "tag": "左上膠囊標籤（6~10字，例：通勤族必查｜中獎名單出爐）",
      "title": "封面震撼大標題（11~18字，緊扣本篇主題痛點或反差）",
      "shock_stat": "正中央最大字視覺衝擊數字（5~13字，必須含具體數字！例：130萬人抽27萬重機！）",
      "sub_hook": "副標懸念（14~22字，例：沒收到通知別錯過！往左滑 30 秒看查詢步驟）"
    }},
    "table_slide": {{
      "title": "第2頁標題（10~16字，例：本波活動獎項＆資格一次看懂）",
      "headers": ["檢核項目", "一般人常見誤區", "正確資格與獎項亮點"],
      "rows": [
        ["本話題核心重點1", "常見誤解或漏看細節（12字內）", "真實數字／獎項／省下金額（12字內）"],
        ["本話題核心重點2", "常見誤解或漏看細節（12字內）", "真實數字／獎項／省下金額（12字內）"],
        ["本話題核心重點3", "常見誤解或漏看細節（12字內）", "真實數字／獎項／省下金額（12字內）"]
      ],
      "takeaway": "表格下方一句話黃金結論（18~28字，100%緊扣本題不離題）"
    }},
    "steps_slide": {{
      "title": "第3頁標題（10~16字，例：免自己查｜3 步確認資格與領獎）",
      "steps": [
        {{"head": "步驟1短標（6~10字）", "desc": "具體資格確認動作或登入方式（16~28字）"}},
        {{"head": "步驟2短標（6~10字）", "desc": "具體查詢位置、中獎名單核對或申辦重點（16~28字）"}},
        {{"head": "步驟3短標（6~10字）", "desc": "領獎期限、防詐騙提醒或實用注意事項（16~28字）"}}
      ]
    }},
    "cta_slide": {{
      "title": "{'懶人免自己查！官方直達連結幫你放好了' if event_url else '免翻公文！阿算把免費試算機寫好了'}",
      "benefit": "{'免自己搜尋・點貼文連結一鍵直達官方活動頁' if event_url else '免註冊・零廣告・拉動滑桿 5 秒算出你家能省多少'}",
      "action_primary": "先按貼文右下角【收藏】對獎或申辦前隨時找得到",
      "action_secondary": "{'FB／脆直接點內文連結！IG 留言【連結】秒傳給你' if event_url else f'FB／脆點內文連結，IG 點主頁 {handle} 或留言【{kw}】'}"
    }}
  }}
}}
"""

    raw_text, used_model, tokens_dict, write_cost = call_gemini_with_resilience(
        cfg, prompt, log_cb, expect_json=True, temperature=0.68
    )
    result = _safe_extract_json(raw_text)

    # 1. 基礎消毒（修復裸網域 404、移除開頭寒暄）
    safe_fallback = event_url if event_mode else deep_link
    fb_clean = sanitize_social_text(result.get("fb_post", ""), "fb", safe_fallback, strip_opening_greeting=True)
    ig_clean = sanitize_social_text(result.get("ig_post", ""), "ig", safe_fallback if event_mode else portal_url, strip_opening_greeting=True)
    th_clean = sanitize_social_text(result.get("threads_post", ""), "threads", safe_fallback, strip_opening_greeting=True)
    fb_fc_clean = sanitize_social_text(result.get("fb_first_comment", ""), "fb", safe_fallback, strip_opening_greeting=False)
    th_fr_clean = sanitize_social_text(result.get("threads_first_reply", ""), "threads", safe_fallback, strip_opening_greeting=False)

    # 2. 懶人零搜尋保證器：活動型只附『官方活動網址』（移除自家網站）；試算型才附試算連結！
    linked_texts = apply_lazy_reader_links_to_texts(
        fb_clean,
        fb_fc_clean,
        ig_clean,
        th_clean,
        th_fr_clean,
        event_url=event_url,
        event_label=event_label,
        deep_link=deep_link,
        portal_url=portal_url,
        handle=handle,
        kw=kw,
        direct_in_post=direct_in_post,
        event_mode=event_mode,
    )
    result.update(linked_texts)
    result["event_url"] = event_url
    result["event_label"] = event_label
    result["event_mode"] = event_mode

    result = _ensure_valid_carousel_structure(
        result, aspect, deep_link, portal_url, event_url=event_url, event_label=event_label
    )

    total_cost = round(research_cost + write_cost, 6)
    result["_meta"] = {
        "model": used_model,
        "tokens": tokens_dict,
        "cost_usd": total_cost,
        "aspect_id": aspect["id"],
        "aspect_badge": aspect["badge"],
        "mascot": aspect["mascot"],
        "theme": result["carousel"]["theme"],
        "deep_link": deep_link,
        "event_url": event_url,
        "event_label": event_label,
        "event_mode": event_mode,
        "keyword": kw,
        "hook_used": result.get("hook_used", chosen_hook["id"]),
    }
    if event_url:
        url_status = f"｜官方活動網址：{event_url}"
    elif event_mode:
        url_status = "｜⚠️ 未找到官方活動網址（已清除自家網站連結，請手動貼上官方網址）"
    else:
        url_status = f"｜工具網址：{deep_link}"
    log_cb(f"[爆款就緒] 主題：{result.get('topic', '未命名')}｜鉤子：{chosen_hook['id']}{url_status}")
    return result


def build_pinned_welcome_package(cfg: Dict[str, Any]) -> Dict[str, Any]:
    """內建『新版置頂自我介紹＋四大免費試算機總導覽（4頁輪播）』範本，一鍵替換舊 404 置頂貼文！"""
    handle = normalize_social_handle(cfg.get("social_handle", DEFAULT_SOCIAL_HANDLE))
    portal = TOOL_DEEP_LINKS["portal"]
    fb_post = (
        "每次查勞健保扣多少、雙薪能不能領 300 億租屋補助、育兒津貼跟公托差幾千、房貸寬限期過後跳多少⋯都要翻一堆像天書一樣的政府公文嗎？\n\n"
        "我是居家工程師「阿算」🧮 乾脆自己寫程式，把 2026–2027 台灣小家庭最常用的最新法規級距，全部做成【免註冊、零廣告、打開拉滑桿 5 秒出結果】的《算算日子》免費精算室！\n\n"
        "🔥 目前最受歡迎的 4 大神隊友工具（往左滑圖卡看實算範例）：\n"
        "1️⃣ 【薪資實領＆勞退節稅試算機】：一秒抓出有沒有被高薪低報（年差 $11,160+），順算勞退自提 6% 能省多少所得稅！\n"
        "2️⃣ 【全台 22 縣市租金補貼試算】：免房東同意！新婚最高 1.5 倍、新生兒最高 3 倍（擇高不疊加）加碼資格 30 秒試算。\n"
        "3️⃣ 【育兒津貼 vs 公托準公共＆留停 8 成薪試算】：新手爸媽帶娃現金流一張表算清。\n"
        "4️⃣ 【房貸減壓＆高利數位帳戶排行】：算清每月多還 $3,000 本金省下近 50 萬利息，再把緊急預備金放進最高 3.5% 高利帳戶（新戶再領 $300+$200 現金禮）！\n\n"
        "👇 免費精算室入口阿算直接放在【底下第一則留言】，也歡迎留言你最想算哪一項（薪水／補助／育兒／房貸），先追蹤阿算，每年幫家裡多存一筆旅遊基金！\n\n"
        "#算算日子 #阿算精算室 #家庭理財 #薪資試算 #租屋補助 #育兒津貼 #房貸試算 #省錢攻略\n"
        "※各項補助門檻、稅率級距與銀行活動依各主管機關及金融機構最新公告為準。"
    )
    fb_fc = (
        f"🧮 《算算日子》免費一鍵精算室總入口（免註冊・手機打開直接拉滑桿）：\n👉 {portal}\n\n"
        f"• 薪資勞健保試算：{TOOL_DEEP_LINKS['salary']}\n"
        f"• 300億租屋補助試算：{TOOL_DEEP_LINKS['rent']}\n"
        f"• 育兒津貼＆留停試算：{TOOL_DEEP_LINKS['childcare']}\n"
        f"• 房貸省息試算：{TOOL_DEEP_LINKS['mortgage']}\n"
        f"• 3.5%高利活存領$500排行：{TOOL_DEEP_LINKS['digital_banks']}"
    )
    ig_post = (
        "受夠每次查勞健保、300億租屋補助、育兒津貼跟房貸月付金，都要翻一堆像天書的公文表格嗎？🤯\n\n"
        "工程師阿算直接幫台灣小家庭寫好【免費一鍵精算室】了！免註冊、打開手機拉動滑桿，5 秒鐘就算出你家真正能領、能省多少錢 🧮✨\n\n"
        "📌 先按貼文右下角【收藏】，滑開圖卡看 4 大必算亮點：\n"
        "✅ 薪資健檢：防高薪低報年虧 $11,160＋算勞退自提省稅額\n"
        "✅ 租屋補貼：免房東同意！雙薪與新婚育兒 1.3~1.8 倍加碼\n"
        "✅ 育兒留停：自己帶 $5,000 vs 準公共 $13,000＋留停 8 成薪\n"
        "✅ 房貸＆活存：月多還 $3,000 省息近 50 萬＋3.5% 活存領 $500 開戶禮\n\n"
        f"🔗 直接點主頁 {handle} 個人檔案連結免費試算！\n"
        "💬 或在底下留言【薪水】【補助】【育兒】【房貸】【活存】，阿算把對應計算機傳給你！\n\n"
        "#算算日子 #阿算精算室 #省錢攻略 #家庭理財 #薪資試算 #租屋補助 #育兒津貼 #數位帳戶"
    )
    th_post = (
        "每次查勞健保扣多少、雙薪能不能領 300 億租屋補助、育兒津貼跟房貸寬限期，都要翻政府公文翻到眼花⋯\n\n"
        "身為工程師乾脆自己動手，把 2026-2027 最新規定全部寫成免費、免註冊、零廣告的《算算日子》5 秒滑桿計算機（連 135+ 種生活精算工具都整理好了）！\n\n"
        "你們家平常最常算到頭痛的是哪一個？\n"
        "A. 薪水單勞健保＆報稅節稅\n"
        "B. 租屋／育兒政府補助門檻\n"
        "C. 房貸月付金＆高利活存配置\n"
        "底下留言聊聊，全部免費工具連結我直接放一樓留言 👇"
    )
    th_reply = (
        f"免註冊、打開拉滑桿 5 秒出結果的《算算日子》四大精算機＆3.5%高利活存傳送門在這邊 👇\n{portal}"
    )

    carousel = {
        "theme": "emerald",
        "cover": {
            "badge": "品牌置頂導覽",
            "tag": "免註冊・5秒拉滑桿出結果",
            "title": "別再翻天書公文！台灣小家庭必備免費精算室",
            "shock_stat": "4 大神隊友試算機全免費",
            "sub_hook": "薪資勞退・300億租補・育兒留停・房貸省息一次算清",
        },
        "table_slide": {
            "title": "算與不算差多少？台灣家庭真實差距表",
            "headers": ["家庭常見項目", "沒核對吃悶虧", "用阿算工具精算後"],
            "rows": [
                ["月薪4.5萬勞退", "被低報年少存 $11,160", "核對級距＋自提省稅 $4,372"],
                ["雙薪新婚育兒租屋", "以為超標不敢申請 $0", "免房東同意最高領 1.8 倍"],
                ["10萬緊急預備金", "放薪轉戶年息僅 $700", "3.5%數位帳年領 $3,500+禮金"],
            ],
            "takeaway": "把規則看懂算清楚，每年輕鬆幫家裡多留好幾萬元現金流！",
        },
        "steps_slide": {
            "title": "主頁一鍵直達｜4 大免費精算工具總覽",
            "steps": [
                {"head": "薪資＆勞退節稅機", "desc": "輸入月薪 5 秒核對勞健保自付額、雇主6%與自提省稅額"},
                {"head": "租屋＆育兒補助機", "desc": "全台22縣市租金加碼倍數、公托準公共與留停8成薪試算"},
                {"head": "房貸減壓＆高利活存", "desc": "試算提前還款省息50萬，對照 Richart/大戶領 $500 開戶禮"},
            ],
        },
        "cta_slide": {
            "title": "現在就追蹤阿算・把應得補助算回家",
            "benefit": "內建超過 135+ 款台灣民生、稅務、補助與理財免費計算機",
            "action_primary": "先按貼文右下角【收藏】需要算帳時隨時找得到",
            "action_secondary": f"點主頁 {handle} 連結，或看一樓留言立即免費試算！",
            "deep_link": portal,
            "portal_url": portal,
        },
    }
    return {
        "topic": "置頂導覽：四大免費家庭精算機總覽",
        "fb_post": fb_post,
        "fb_first_comment": fb_fc,
        "ig_post": ig_post,
        "threads_post": th_post,
        "threads_first_reply": th_reply,
        "carousel": carousel,
        "card_tag": carousel["cover"]["tag"],
        "card_title": carousel["cover"]["title"],
        "card_highlight": carousel["cover"]["shock_stat"],
        "card_bullets": [f"{s['head']}：{s['desc']}" for s in carousel["steps_slide"]["steps"]],
        "card_cta": f"追蹤 {handle}・點主頁連結免費使用全套試算機",
        "_meta": {
            "model": "內建黃金置頂範本",
            "tokens": {"in": 0, "out": 0, "think": 0},
            "cost_usd": 0.0,
            "aspect_id": "salary_tax",
            "aspect_badge": "品牌置頂導覽",
            "mascot": "shiba_calc",
            "theme": "emerald",
            "deep_link": portal,
            "keyword": "試算",
        },
    }


def lookup_post_event_link(post_id: str = "", post_excerpt: str = "") -> Optional[Tuple[str, str]]:
    """從歷史發佈紀錄反查某篇貼文專屬的『官方活動／中獎查詢直達網址』(event_url, event_label)。"""
    pid = (post_id or "").strip()
    ex_clean = re.sub(r"\s+", "", (post_excerpt or ""))[:16]
    if not pid and not ex_clean:
        return None
    for rec in load_history():
        ev_u = str(rec.get("event_url") or "").strip()
        if not ev_u:
            continue
        ev_lbl = str(rec.get("event_label") or rec.get("topic") or "本篇官方活動入口").strip()
        plats = rec.get("platforms") or {}
        if pid:
            for p_key in ("fb", "ig", "threads"):
                p_info = plats.get(p_key) or {}
                if pid in (str(p_info.get("post_id") or ""), str(p_info.get("photo_id") or "")):
                    return ev_u, ev_lbl
        if ex_clean and len(ex_clean) >= 6:
            texts = rec.get("texts") or {}
            for t_key in ("fb", "ig", "threads"):
                t_body = re.sub(r"\s+", "", str(texts.get(t_key) or ""))
                if ex_clean in t_body:
                    return ev_u, ev_lbl
    return None


def match_keyword_deep_link(
    comment_text: str,
    default_portal: str = OFFICIAL_PORTAL_URL,
    post_event: Optional[Tuple[str, str]] = None,
) -> Optional[Tuple[str, str, str]]:
    """偵測讀者留言是否索取本篇活動網址或試算機關鍵字，回傳 (標籤名稱, 直達網址, 溫暖私訊文案)。"""
    t = (comment_text or "").strip().lower()
    if not t:
        return None

    # 優先第 1 層：若該篇貼文有綁定「官方活動／抽獎／補助查詢直達網址」，讀者喊【連結/活動/抽獎/好康/+1】直接精準送出該活動網址！
    if post_event and post_event[0]:
        ev_u, ev_lbl = post_event[0].strip(), (post_event[1] or "本篇官方活動／查詢入口").strip()
        event_kws = (
            "連結", "網址", "傳送門", "活動", "抽獎", "查詢", "名單", "中獎", "報名",
            "登錄", "登記", "入口", "好康", "+1", "求", "想", "領", "試算", "補助",
        )
        if any(k in t for k in event_kws):
            dm_msg = (
                f"嗨！你要的【{ev_lbl}】官方直達網址幫你準備好囉，直接點不用自己搜尋 👇\n"
                f"🔗 {ev_u}\n\n"
                f"🧮 同場加映《算算日子》免費家庭省錢試算工具室：{default_portal or OFFICIAL_PORTAL_URL}"
            )
            return ev_lbl, ev_u, dm_msg

    # 第 2 層：常駐五大省錢計算機關鍵字配對
    rules = [
        (("薪水", "薪資", "勞保", "健保", "勞退", "節稅"), "薪資實領＆勞退節稅試算機", TOOL_DEEP_LINKS["salary"]),
        (("租屋", "租金", "租補", "補助"), "全台 22 縣市租金補貼試算機", TOOL_DEEP_LINKS["rent"]),
        (("育兒", "托育", "公托", "保母", "留停", "津貼"), "育兒津貼＆留停 8 成薪試算機", TOOL_DEEP_LINKS["childcare"]),
        (("房貸", "青安", "買房", "寬限期", "省息"), "房貸月付金＆提前還款省息試算機", TOOL_DEEP_LINKS["mortgage"]),
        (("活存", "開戶", "數位帳戶", "richart", "大戶", "500", "300"), "3.5% 高利活存＆新戶領 $500 排行", TOOL_DEEP_LINKS["digital_banks"]),
        (("試算", "連結", "網址", "傳送門", "+1", "好康", "想要", "求連結", "抽獎", "活動"), "《算算日子》免費精算工具總覽", default_portal or OFFICIAL_PORTAL_URL),
    ]
    for kws, tool_name, link in rules:
        if any(k in t for k in kws):
            dm_msg = (
                f"嗨！阿算幫你把【{tool_name}】準備好囉 🧮\n"
                f"免註冊、直接點下方連結拉動滑桿 5 秒就能算出結果：\n👉 {link}\n\n"
                f"（更多免費工具與 3.5% 高利活存領 $500 排行：{OFFICIAL_PORTAL_URL} ）"
            )
            return tool_name, link, dm_msg
    return None


def generate_ai_comment_reply(
    cfg: Dict[str, Any],
    platform: str,
    post_excerpt: str,
    commenter: str,
    comment_text: str,
    log_cb,
    post_id: str = "",
) -> str:
    """使用 Gemini 針對讀者留言生成溫暖、精準對應本篇活動網址或子工具網址的真人感回覆。"""
    portal = cfg.get("website_url", OFFICIAL_PORTAL_URL).strip() or OFFICIAL_PORTAL_URL
    post_ev = lookup_post_event_link(post_id, post_excerpt)
    matched = match_keyword_deep_link(comment_text, portal, post_event=post_ev)
    target_url = matched[1] if matched else (post_ev[0] if post_ev else portal)
    if matched:
        tool_hint = f"讀者正在索取「{matched[0]}」，請自然附上直達網址：{target_url}"
    elif post_ev:
        tool_hint = f"本篇貼文的官方活動／查詢網址為 {post_ev[0]}（若讀者詢問連結或怎麼參加請直接附上；若純聊天則溫暖回應）"
    else:
        tool_hint = f"若讀者只是分享心情或回答問題，請溫暖互動聊天即可，不需硬塞網址；若詢問工具則附上：{portal}"

    prompt = f"""你是台灣家庭省錢精算師「阿算」（親切溫暖的鄰居工程師）。
現在有一位讀者「{commenter}」在你的 {platform.upper()} 貼文底下留言，請寫一則「自然、溫暖、完全不像罐頭機器人」的公開回覆（40～115 字內）：

【原貼文摘要】：{post_excerpt[:180]}
【讀者的留言】：{comment_text}
【導流指引】：{tool_hint}

請直接輸出回覆文字本身，不要加引號或任何解釋，切勿輸出裸網域 garylee888.github.io/。"""

    reply_txt, _, _, _ = call_gemini_with_resilience(
        cfg, prompt, log_cb, expect_json=False, max_retries_per_model=2
    )
    cleaned = reply_txt.strip().strip('"').strip("「」")
    return sanitize_social_text(cleaned, platform, target_url, strip_opening_greeting=False)


# ==============================================================================
# 模組 3：零缺字智慧斷詞排版 ＋ 8 款可愛插圖 ＋ 4 頁多色系輪播美編 ＋ 三平台門面圖檔包
# ==============================================================================
def find_cjk_font(bold: bool = False) -> Optional[str]:
    candidates_bold = [
        r"C:\Windows\Fonts\msjhbd.ttc",
        r"C:\Windows\Fonts\msjh.ttc",
        "/System/Library/Fonts/PingFang.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
        "/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc",
    ]
    candidates_regular = [
        r"C:\Windows\Fonts\msjh.ttc",
        r"C:\Windows\Fonts\msjhbd.ttc",
        "/System/Library/Fonts/PingFang.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
    ]
    for path in (candidates_bold if bold else candidates_regular):
        if os.path.exists(path):
            return path
    return None


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    font_path = find_cjk_font(bold=bold)
    if font_path:
        try:
            return ImageFont.truetype(font_path, size=size)
        except Exception:
            pass
    return ImageFont.load_default()


def strip_emoji_for_pillow(text: str) -> str:
    """徹底清除微軟正黑體不支援的 Emoji 與特殊星號 (✦/✧/★)，杜絕圖卡出現缺字方框 ▯！"""
    cleaned = "".join(ch for ch in str(text) if ord(ch) <= 0xFFFF)
    cleaned = re.sub(r"[\u2600-\u27BF\uFE00-\uFE0F\u2B50\u2726\u2727\u2728]", "", cleaned)
    return cleaned.strip()


_TOKEN_REGEX = re.compile(
    r"(?:NT\$|\$)?\d[\d,.\-~～%％]*(?:萬|億|千|百|元|歲|倍|年|月|天|折|%|％|\+)?"
    r"|[A-Za-z][A-Za-z0-9_.\-/+]*"
    r"|."
)
_CLOSING_PUNCT = set("，。！？、：；）》」』】〉…—～!?,.:;)%]")
_OPENING_PUNCT = set("（《「『【〈([")


def _tokenize_for_cjk_wrap(paragraph: str) -> List[str]:
    raw_tokens = _TOKEN_REGEX.findall(paragraph)
    merged: List[str] = []
    i = 0
    while i < len(raw_tokens):
        tok = raw_tokens[i]
        # 若當前為前括號，與下一個 token 綁定避免行尾懸空前括號
        while tok in _OPENING_PUNCT and i + 1 < len(raw_tokens):
            i += 1
            tok += raw_tokens[i]
        # 若下一個 token 為結尾標點，綁定至當前 token 避免標點出現在行首（避頭點）
        while i + 1 < len(raw_tokens) and raw_tokens[i + 1] in _CLOSING_PUNCT:
            i += 1
            tok += raw_tokens[i]
        merged.append(tok)
        i += 1
    return merged


def smart_wrap_cjk_text(draw: ImageDraw.ImageDraw, text: str, font, max_width: int) -> List[str]:
    """智慧不斷詞排版器：優先於標點分隔符自然換行，保護金額/小數點 (1.1萬、$11,160) 不跨行斷裂，並平衡孤字！"""
    all_lines: List[str] = []
    for paragraph in str(text).split("\n"):
        p = paragraph.strip()
        if not p:
            continue
        if draw.textlength(p, font=font) <= max_width:
            all_lines.append(p)
            continue

        # 優先檢查是否有自然語意分隔符（・、｜、！、？、，、：）可完美一分為二且兩行皆不超寬
        natural_split_done = False
        for delim in ("・", "｜", "|", "！", "？", "：", "，", "、"):
            if delim in p:
                idx_d = p.find(delim)
                left_part = p[: idx_d + 1].strip()
                right_part = p[idx_d + 1 :].strip()
                if delim in ("｜", "|"):
                    left_part = p[:idx_d].strip()
                if (
                    len(left_part) >= 4
                    and len(right_part) >= 4
                    and draw.textlength(left_part, font=font) <= max_width
                    and draw.textlength(right_part, font=font) <= max_width
                ):
                    all_lines.append(left_part)
                    all_lines.append(right_part)
                    natural_split_done = True
                    break
        if natural_split_done:
            continue

        tokens = _tokenize_for_cjk_wrap(p)
        p_lines_tokens: List[List[str]] = []
        cur_toks: List[str] = []

        for tok in tokens:
            candidate = "".join(cur_toks) + tok
            if draw.textlength(candidate, font=font) <= max_width:
                cur_toks.append(tok)
            else:
                if cur_toks:
                    p_lines_tokens.append(cur_toks)
                    cur_toks = [tok]
                else:
                    sub = ""
                    for ch in tok:
                        if draw.textlength(sub + ch, font=font) <= max_width:
                            sub += ch
                        else:
                            if sub:
                                p_lines_tokens.append([sub])
                            sub = ch
                    cur_toks = [sub] if sub else []
        if cur_toks:
            p_lines_tokens.append(cur_toks)

        # 孤字平衡：僅當最後一行 <= 2 字元（如單獨標點或單字）時勻 2 個 token 下來
        if len(p_lines_tokens) >= 2:
            last_str = "".join(p_lines_tokens[-1])
            if len(last_str) <= 2 and len(p_lines_tokens[-2]) >= 5:
                moved = p_lines_tokens[-2][-2:]
                test_last = "".join(moved + p_lines_tokens[-1])
                if draw.textlength(test_last, font=font) <= max_width:
                    p_lines_tokens[-2] = p_lines_tokens[-2][:-2]
                    p_lines_tokens[-1] = moved + p_lines_tokens[-1]

        for lt in p_lines_tokens:
            all_lines.append("".join(lt))

    return all_lines or [""]


# 保留舊名稱別名確保完全相容
wrap_cjk_text = smart_wrap_cjk_text


def fit_single_line_font(
    draw: ImageDraw.ImageDraw, text: str, max_width: int, start_size: int, min_size: int = 18, bold: bool = True
) -> ImageFont.FreeTypeFont:
    for sz in range(start_size, min_size - 1, -2):
        f = load_font(sz, bold=bold)
        if draw.textlength(text, font=f) <= max_width:
            return f
    return load_font(min_size, bold=bold)


def _draw_sparkle(d: ImageDraw.ImageDraw, cx: int, cy: int, r: int, color: Tuple[int, ...]) -> None:
    pts = [
        (cx, cy - r), (cx + max(2, r // 4), cy - max(2, r // 4)),
        (cx + r, cy), (cx + max(2, r // 4), cy + max(2, r // 4)),
        (cx, cy + r), (cx - max(2, r // 4), cy + max(2, r // 4)),
        (cx - r, cy), (cx - max(2, r // 4), cy - max(2, r // 4)),
    ]
    d.polygon(pts, fill=color)


def _draw_heart(d: ImageDraw.ImageDraw, cx: int, cy: int, size: int, color: Tuple[int, ...]) -> None:
    r = size // 2
    d.ellipse((cx - size, cy - r, cx, cy + r), fill=color)
    d.ellipse((cx, cy - r, cx + size, cy + r), fill=color)
    d.polygon([(cx - size, cy + r // 3), (cx + size, cy + r // 3), (cx, cy + size + r // 2)], fill=color)


def _draw_coin(d: ImageDraw.ImageDraw, cx: int, cy: int, r: int) -> None:
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(250, 190, 45), outline=(255, 238, 150), width=max(2, r // 8))
    d.ellipse((cx - int(r * 0.75), cy - int(r * 0.75), cx + int(r * 0.75), cy + int(r * 0.75)), outline=(217, 119, 6), width=max(2, r // 10))
    f_c = load_font(max(12, int(r * 1.15)), bold=True)
    w = d.textlength("$", font=f_c)
    d.text((cx - w / 2, cy - int(r * 0.68)), "$", font=f_c, fill=(146, 64, 14))


def _draw_kawaii_eyes_and_blush(
    d: ImageDraw.ImageDraw, cx: int, ey: int, spacing: int, eye_r: int = 16, smile: bool = True
) -> None:
    OUTLINE = (42, 34, 30)
    BLUSH = (255, 165, 175)
    d.ellipse((cx - spacing - 42, ey + 14, cx - spacing + 6, ey + 40), fill=BLUSH)
    d.ellipse((cx + spacing - 6, ey + 14, cx + spacing + 42, ey + 40), fill=BLUSH)
    for ex in (cx - spacing, cx + spacing):
        d.ellipse((ex - eye_r, ey - eye_r, ex + eye_r, ey + eye_r), fill=OUTLINE)
        hl = max(4, eye_r // 3)
        d.ellipse((ex - eye_r // 2, ey - eye_r // 2, ex - eye_r // 2 + hl * 2, ey - eye_r // 2 + hl * 2), fill=(255, 255, 255))
    if smile:
        d.arc((cx - 22, ey + 6, cx + 22, ey + 34), start=15, end=165, fill=OUTLINE, width=6)


def render_kawaii_mascot_sticker(mascot_id: str, target_size: int = 270) -> Image.Image:
    """以 2 倍超取樣 (540x540 -> target_size) 繪製高解析抗鋸齒超可愛吉祥物貼紙。"""
    S = 540
    canvas = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(canvas)
    OUTLINE = (42, 34, 30, 255)

    d.ellipse((24, 24, S - 24, S - 24), fill=(255, 248, 225, 42))
    d.ellipse((46, 46, S - 46, S - 46), fill=(255, 252, 240, 238), outline=(244, 185, 66, 255), width=10)

    if mascot_id == "pink_piggy":
        _draw_coin(d, 270, 108, 48)
        d.rounded_rectangle((222, 162, 318, 178), radius=8, fill=(120, 53, 15))
        d.polygon([(145, 235), (125, 155), (205, 195)], fill=(255, 182, 198), outline=OUTLINE)
        d.polygon([(395, 235), (415, 155), (335, 195)], fill=(255, 182, 198), outline=OUTLINE)
        d.ellipse((115, 175, 425, 435), fill=(255, 196, 210), outline=OUTLINE, width=8)
        d.rounded_rectangle((175, 410, 225, 458), radius=16, fill=(255, 170, 190), outline=OUTLINE, width=6)
        d.rounded_rectangle((315, 410, 365, 458), radius=16, fill=(255, 170, 190), outline=OUTLINE, width=6)
        _draw_kawaii_eyes_and_blush(d, 270, 285, 74, eye_r=16, smile=False)
        d.rounded_rectangle((228, 295, 312, 352), radius=28, fill=(255, 148, 172), outline=OUTLINE, width=6)
        d.ellipse((246, 314, 260, 334), fill=OUTLINE)
        d.ellipse((280, 314, 294, 334), fill=OUTLINE)
        _draw_sparkle(d, 115, 130, 22, (244, 185, 66))
        _draw_heart(d, 425, 145, 22, (244, 114, 182))

    elif mascot_id == "lucky_cat":
        d.polygon([(140, 240), (130, 120), (225, 175)], fill=(255, 255, 255), outline=OUTLINE)
        d.polygon([(152, 218), (146, 145), (205, 180)], fill=(255, 175, 188))
        d.polygon([(400, 240), (410, 120), (315, 175)], fill=(255, 255, 255), outline=OUTLINE)
        d.polygon([(388, 218), (394, 145), (335, 180)], fill=(255, 175, 188))
        d.ellipse((125, 155, 415, 405), fill=(255, 255, 255), outline=OUTLINE, width=8)
        d.ellipse((95, 235, 168, 325), fill=(255, 255, 255), outline=OUTLINE, width=7)
        _draw_kawaii_eyes_and_blush(d, 270, 258, 66, eye_r=16, smile=True)
        d.rounded_rectangle((175, 340, 365, 372), radius=14, fill=(220, 38, 38), outline=OUTLINE, width=5)
        d.rounded_rectangle((185, 330, 355, 468), radius=20, fill=(225, 45, 45), outline=OUTLINE, width=7)
        d.arc((185, 310, 355, 395), start=0, end=180, fill=(253, 224, 71), width=6)
        _draw_coin(d, 270, 398, 38)
        _draw_coin(d, 418, 175, 30)
        _draw_sparkle(d, 110, 165, 24, (244, 185, 66))

    elif mascot_id == "bear_cart":
        d.ellipse((155, 105, 225, 175), fill=(196, 138, 92), outline=OUTLINE, width=7)
        d.ellipse((315, 105, 385, 175), fill=(196, 138, 92), outline=OUTLINE, width=7)
        d.ellipse((160, 125, 380, 315), fill=(212, 154, 106), outline=OUTLINE, width=8)
        d.ellipse((232, 218, 308, 276), fill=(255, 238, 218))
        _draw_kawaii_eyes_and_blush(d, 270, 205, 56, eye_r=14, smile=True)
        d.ellipse((258, 224, 282, 242), fill=OUTLINE)
        d.rounded_rectangle((155, 255, 255, 345), radius=12, fill=(248, 113, 113), outline=OUTLINE, width=6)
        d.rounded_rectangle((260, 240, 375, 345), radius=12, fill=(250, 204, 21), outline=OUTLINE, width=6)
        f_sale = load_font(34, bold=True)
        d.text((274, 266), "SALE", font=f_sale, fill=(185, 28, 28))
        d.polygon([(115, 295), (420, 295), (385, 415), (150, 415)], fill=(226, 242, 254), outline=OUTLINE)
        d.line((115, 295, 420, 295), fill=OUTLINE, width=8)
        d.line((132, 355, 402, 355), fill=(59, 130, 246), width=6)
        d.line((220, 295, 225, 415), fill=(59, 130, 246), width=5)
        d.line((315, 295, 310, 415), fill=(59, 130, 246), width=5)
        d.ellipse((165, 422, 215, 472), fill=(55, 65, 81), outline=OUTLINE, width=6)
        d.ellipse((320, 422, 370, 472), fill=(55, 65, 81), outline=OUTLINE, width=6)
        _draw_sparkle(d, 428, 195, 24, (244, 185, 66))

    elif mascot_id == "warm_umbrella":
        for rx, ry in [(115, 145), (425, 140), (98, 245), (442, 240)]:
            d.ellipse((rx - 8, ry, rx + 8, ry + 24), fill=(147, 197, 253))
        d.pieslice((95, 95, 445, 335), start=180, end=360, fill=(250, 204, 21), outline=OUTLINE, width=8)
        d.line((270, 95, 270, 415), fill=OUTLINE, width=9)
        d.arc((270, 385, 312, 435), start=0, end=180, fill=OUTLINE, width=8)
        d.ellipse((145, 255, 195, 305), fill=(212, 154, 106), outline=OUTLINE, width=6)
        d.ellipse((255, 255, 305, 305), fill=(212, 154, 106), outline=OUTLINE, width=6)
        d.ellipse((150, 270, 300, 445), fill=(224, 168, 120), outline=OUTLINE, width=7)
        _draw_kawaii_eyes_and_blush(d, 225, 345, 42, eye_r=12, smile=True)
        _draw_heart(d, 365, 365, 32, (244, 114, 182))
        _draw_coin(d, 365, 425, 28)

    elif mascot_id == "gift_lottery":
        _draw_sparkle(d, 125, 145, 26, (250, 204, 21))
        _draw_sparkle(d, 420, 150, 24, (244, 114, 182))
        _draw_coin(d, 210, 138, 34)
        _draw_heart(d, 335, 138, 28, (244, 63, 94))
        d.ellipse((185, 165, 275, 235), fill=(250, 204, 21), outline=OUTLINE, width=7)
        d.ellipse((265, 165, 355, 235), fill=(250, 204, 21), outline=OUTLINE, width=7)
        d.rounded_rectangle((120, 215, 420, 282), radius=18, fill=(239, 68, 68), outline=OUTLINE, width=8)
        d.rounded_rectangle((140, 276, 400, 455), radius=22, fill=(254, 100, 100), outline=OUTLINE, width=8)
        d.rectangle((248, 215, 292, 455), fill=(253, 224, 71), outline=OUTLINE, width=6)
        _draw_kawaii_eyes_and_blush(d, 270, 360, 75, eye_r=15, smile=True)

    elif mascot_id == "cozy_house":
        _draw_heart(d, 375, 115, 24, (244, 114, 182))
        d.rounded_rectangle((345, 150, 392, 235), radius=8, fill=(217, 119, 6), outline=OUTLINE, width=7)
        d.rounded_rectangle((145, 255, 395, 450), radius=20, fill=(255, 247, 230), outline=OUTLINE, width=8)
        d.polygon([(105, 270), (270, 125), (435, 270)], fill=(234, 88, 68), outline=OUTLINE)
        d.line((105, 270, 270, 125), fill=OUTLINE, width=9)
        d.line((270, 125, 435, 270), fill=OUTLINE, width=9)
        d.line((105, 270, 435, 270), fill=OUTLINE, width=9)
        _draw_kawaii_eyes_and_blush(d, 270, 325, 62, eye_r=14, smile=True)
        d.rounded_rectangle((236, 372, 304, 450), radius=16, fill=(27, 107, 80), outline=OUTLINE, width=6)
        _draw_coin(d, 420, 395, 34)

    elif mascot_id == "chick_baby":
        d.polygon([(215, 155), (228, 102), (255, 132), (270, 95), (285, 132), (312, 102), (325, 155)], fill=(250, 204, 21), outline=OUTLINE)
        d.ellipse((145, 145, 395, 395), fill=(254, 226, 82), outline=OUTLINE, width=8)
        _draw_kawaii_eyes_and_blush(d, 270, 250, 58, eye_r=15, smile=False)
        d.polygon([(252, 260), (288, 260), (270, 290)], fill=(249, 115, 22), outline=OUTLINE)
        d.pieslice((130, 215, 410, 465), start=0, end=180, fill=(255, 255, 255), outline=OUTLINE, width=8)
        d.polygon(
            [(132, 340), (175, 305), (220, 345), (270, 302), (320, 345), (365, 305), (408, 340)],
            fill=(255, 255, 255),
            outline=OUTLINE,
        )
        _draw_heart(d, 118, 195, 24, (244, 114, 182))
        _draw_sparkle(d, 422, 190, 24, (244, 185, 66))

    else:
        # 預設王牌：柴犬阿算抱發光計算機 (shiba_calc)
        d.polygon([(142, 225), (125, 110), (222, 162)], fill=(234, 162, 72), outline=OUTLINE)
        d.polygon([(156, 205), (146, 135), (205, 168)], fill=(255, 243, 224))
        d.polygon([(398, 225), (415, 110), (318, 162)], fill=(234, 162, 72), outline=OUTLINE)
        d.polygon([(384, 205), (394, 135), (335, 168)], fill=(255, 243, 224))
        d.ellipse((125, 148, 415, 405), fill=(240, 172, 82), outline=OUTLINE, width=8)
        d.ellipse((150, 238, 390, 402), fill=(255, 248, 235))
        d.ellipse((195, 188, 222, 206), fill=(255, 248, 235))
        d.ellipse((318, 188, 345, 206), fill=(255, 248, 235))
        _draw_kawaii_eyes_and_blush(d, 270, 248, 64, eye_r=15, smile=True)
        d.polygon([(256, 260), (284, 260), (270, 278)], fill=OUTLINE)
        d.ellipse((174, 216, 238, 280), outline=(31, 92, 72), width=6)
        d.ellipse((302, 216, 366, 280), outline=(31, 92, 72), width=6)
        d.line((238, 248, 302, 248), fill=(31, 92, 72), width=6)
        d.rounded_rectangle((188, 322, 352, 468), radius=22, fill=(27, 107, 80), outline=OUTLINE, width=7)
        d.rounded_rectangle((208, 340, 332, 384), radius=10, fill=(254, 243, 199))
        f_calc = load_font(28, bold=True)
        d.text((224, 346), "$ SAVE", font=f_calc, fill=(17, 70, 52))
        for gx in (226, 270, 314):
            for gy in (408, 442):
                col = (250, 204, 21) if gx == 314 else (255, 255, 255)
                d.ellipse((gx - 12, gy - 12, gx + 12, gy + 12), fill=col)
        _draw_coin(d, 422, 165, 32)
        _draw_sparkle(d, 108, 160, 22, (250, 204, 21))

    return canvas.resize((target_size, target_size), Image.Resampling.LANCZOS)


def _draw_slide_header_and_footer(
    img: Image.Image,
    draw: ImageDraw.ImageDraw,
    palette: Dict[str, Any],
    brand_name: str,
    social_handle: str,
    badge_text: str,
    website_url: str,
    page_idx: int = 1,
    page_total: int = 4,
) -> None:
    """統一繪製無缺字方框之向量星芒頂部列 ＋ 安全邊距自動縮字頁尾。"""
    W, H = img.size
    draw.ellipse((-130, -130, 360, 360), fill=palette["accent"] + (255,))
    draw.ellipse((740, 990, 1260, 1500), fill=palette["accent"] + (255,))

    f_brand = load_font(27, bold=True)
    handle_clean = normalize_social_handle(social_handle)
    left_hdr = f"{strip_emoji_for_pillow(brand_name)}  {handle_clean}"
    draw.text((64, 46), left_hdr, font=f_brand, fill=palette["muted"])

    # 右上角：用向量四角星芒取代缺字符號 ✦，並加上頁碼膠囊
    clean_badge = strip_emoji_for_pillow(badge_text).replace("早班", "").replace("晚班", "").strip() or "家庭省錢精算"
    page_str = f"{page_idx}/{page_total}" if page_total > 1 else ""
    f_page = load_font(23, bold=True)

    right_cursor = W - 64
    if page_str:
        pw = int(draw.textlength(page_str, font=f_page)) + 30
        draw.rounded_rectangle(
            (right_cursor - pw, 43, right_cursor, 81),
            radius=19,
            fill=palette["accent"],
            outline=palette["highlight"],
            width=2,
        )
        draw.text((right_cursor - pw + 15, 47), page_str, font=f_page, fill=palette["highlight"])
        right_cursor -= (pw + 18)

    bw = int(draw.textlength(clean_badge, font=f_brand))
    draw.text((right_cursor - bw, 46), clean_badge, font=f_brand, fill=palette["highlight"])
    _draw_sparkle(draw, right_cursor - bw - 20, 64, 11, palette["highlight"])

    # 頁尾：活動圖卡顯示主辦單位官方網址（無網址時不放自家網站），試算圖卡顯示免費試算傳送門
    raw_web = (website_url or "").strip()
    if raw_web:
        safe_web = sanitize_social_text(raw_web, "generic", raw_web, False)
        short_web = safe_web.replace("https://", "").replace("http://", "").rstrip("/")
        if len(short_web) > 46:
            short_web = short_web[:43] + "..."
        prefix_lbl = "免費試算傳送門" if "garylee888.github.io" in short_web.lower() else "官方活動查詢入口"
        footer_text = f"{prefix_lbl}：{short_web}  ｜  實際資格與金額依官方最新公告為準"
    else:
        footer_text = "實際活動資格、獎項與得獎名單均依主辦單位官方最新公告為準"
    f_footer = fit_single_line_font(draw, footer_text, W - 128, start_size=22, min_size=16, bold=False)
    fw = draw.textlength(footer_text, font=f_footer)
    draw.text(((W - fw) / 2, H - 52), footer_text, font=f_footer, fill=palette["muted"])


def render_brand_carousel(
    carousel_data: Dict[str, Any],
    brand_name: str,
    social_handle: str,
    website_url: str,
    aspect_badge: str,
    mascot_id: str,
    theme_override: str,
    log_cb,
) -> List[str]:
    """繪製 4 頁式高收藏 1080x1350 品牌懶人包輪播圖卡（封面爆點＋結構化對照表＋3步清單＋行動呼籲）。"""
    W, H = 1080, 1350
    WHITE = (255, 255, 255)
    theme_key = carousel_data.get("theme", "emerald") if theme_override == "auto" else theme_override
    palette = CARD_THEMES.get(theme_key, CARD_THEMES["emerald"])
    effective_mascot = mascot_id if mascot_id != "auto" else "shiba_calc"
    ts_prefix = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:4]}"
    saved_paths: List[str] = []

    cover = carousel_data.get("cover") or {}
    tbl = carousel_data.get("table_slide") or {}
    steps_s = carousel_data.get("steps_slide") or {}
    cta_s = carousel_data.get("cta_slide") or {}

    # ==================== Slide 1：吸睛爆點封面卡（兼顧 IG 1:1 網格安全區） ====================
    img1 = Image.new("RGBA", (W, H), palette["dark"] + (255,))
    d1 = ImageDraw.Draw(img1)
    _draw_slide_header_and_footer(img1, d1, palette, brand_name, social_handle, aspect_badge, website_url, 1, 4)
    _draw_sparkle(d1, 718, 158, 15, palette["highlight"])

    # 右上可愛插圖貼紙
    sticker1 = render_kawaii_mascot_sticker(effective_mascot, target_size=276)
    img1.alpha_composite(sticker1, dest=(W - 64 - 276, 136))

    # 左上膠囊標籤（置於 Y=152，完美落在 IG 1:1 裁切頂線 135px 之下！）
    tag_txt = strip_emoji_for_pillow(cover.get("tag") or "台灣家庭必收精算")
    f_tag = fit_single_line_font(d1, tag_txt, 590, start_size=31, min_size=22, bold=True)
    tag_w = int(d1.textlength(tag_txt, font=f_tag)) + 52
    d1.rounded_rectangle((64, 150, 64 + tag_w, 210), radius=30, fill=palette["highlight"])
    d1.text((90, 160), tag_txt, font=f_tag, fill=palette["dark"])

    # 封面超大主標
    title_txt = strip_emoji_for_pillow(cover.get("title") or "沒算過真的虧大了！這張表先存起來")
    f_title = load_font(54, bold=True)
    t_lines = smart_wrap_cjk_text(d1, title_txt, f_title, 638)
    if len(t_lines) > 3:
        f_title = load_font(46, bold=True)
        t_lines = smart_wrap_cjk_text(d1, title_txt, f_title, 638)[:3]
    cur_y = 234
    step_h = 74 if f_title.size >= 52 else 64
    for ln in t_lines:
        d1.text((64, cur_y), ln, font=f_title, fill=WHITE)
        cur_y += step_h

    # 中央奶油視覺衝擊大卡（Y=470..1130，完全在 IG 1:1 中心區內！）
    c1_top = max(cur_y + 34, 468)
    c1_bot = 1132
    d1.rounded_rectangle((60, c1_top, W - 60, c1_bot), radius=38, fill=palette["cream"])

    # 衝擊數字高亮框
    shock_txt = strip_emoji_for_pillow(cover.get("shock_stat") or "一年最高差 $5,000+")
    hb_top, hb_bot = c1_top + 42, c1_top + 216
    d1.rounded_rectangle((96, hb_top, W - 96, hb_bot), radius=26, fill=palette["amber_bg"], outline=palette["highlight"], width=5)
    _draw_coin(d1, 148, (hb_top + hb_bot) // 2, 26)
    _draw_coin(d1, W - 148, (hb_top + hb_bot) // 2, 26)
    f_shock = fit_single_line_font(d1, shock_txt, W - 340, start_size=64, min_size=34, bold=True)
    sw = d1.textlength(shock_txt, font=f_shock)
    d1.text(((W - sw) / 2, hb_top + (174 - f_shock.size) // 2 - 6), shock_txt, font=f_shock, fill=palette["dark"])

    # 副標題＋本篇 3 大看點預告
    sub_hook = strip_emoji_for_pillow(cover.get("sub_hook") or "90% 的人漏看這一格！往左滑 30 秒看實算對照")
    f_sub = load_font(35, bold=True)
    sub_lines = smart_wrap_cjk_text(d1, sub_hook, f_sub, W - 210)[:2]
    sy = hb_bot + 38
    for sl in sub_lines:
        sl_w = d1.textlength(sl, font=f_sub)
        d1.text(((W - sl_w) / 2, sy), sl, font=f_sub, fill=palette["text_dark"])
        sy += 50

    # 預覽小膠囊（告訴讀者往左滑有什麼乾貨）
    has_ev = bool((cta_s.get("event_url") or "").strip())
    preview_chips = [
        "第2頁｜關鍵數字與資格對照表" if has_ev else "第2頁｜真實算式對照表",
        "第3頁｜3步查詢與領取清單" if has_ev else "第3頁｜3步實戰避坑清單",
        "第4頁｜免查直達活動入口" if has_ev else "第4頁｜免費5秒試算機",
    ]
    f_chip = load_font(27, bold=True)
    cy_chip = sy + 28
    for idx_c, chip in enumerate(preview_chips):
        cw_box = W - 220
        bx1 = 110
        by1 = cy_chip + idx_c * 72
        d1.rounded_rectangle((bx1, by1, bx1 + cw_box, by1 + 56), radius=16, fill=(255, 255, 255), outline=(222, 218, 208), width=2)
        d1.ellipse((bx1 + 18, by1 + 16, bx1 + 42, by1 + 40), fill=palette["highlight"])
        d1.text((bx1 + 58, by1 + 10), chip, font=f_chip, fill=palette["text_dark"])

    # 底部滑動提示大膠囊
    swipe_txt = "往左滑 30 秒看真實算式對照表  >>"
    d1.rounded_rectangle((60, 1168, W - 60, 1258), radius=45, fill=palette["highlight"])
    f_sw = load_font(36, bold=True)
    sww = d1.textlength(swipe_txt, font=f_sw)
    d1.text(((W - sww) / 2, 1190), swipe_txt, font=f_sw, fill=palette["dark"])

    p1 = OUTPUT_DIR / f"suansuan_carousel_{ts_prefix}_01.jpg"
    img1.convert("RGB").save(p1, format="JPEG", quality=94, optimize=True)
    saved_paths.append(str(p1))

    # ==================== Slide 2：真實算式／級距結構化對照表卡 ====================
    img2 = Image.new("RGBA", (W, H), palette["dark"] + (255,))
    d2 = ImageDraw.Draw(img2)
    _draw_slide_header_and_footer(img2, d2, palette, brand_name, social_handle, aspect_badge, website_url, 2, 4)

    t2_tag = "30 秒一眼看懂差距"
    f_t2_tag = load_font(28, bold=True)
    t2_w = int(d2.textlength(t2_tag, font=f_t2_tag)) + 48
    d2.rounded_rectangle((64, 116, 64 + t2_w, 168), radius=26, fill=palette["highlight"])
    d2.text((88, 124), t2_tag, font=f_t2_tag, fill=palette["dark"])

    t2_title = strip_emoji_for_pillow(tbl.get("title") or "真實算式對照表｜兩種作法差多少？")
    f_t2 = fit_single_line_font(d2, t2_title, W - 128, start_size=46, min_size=30, bold=True)
    d2.text((64, 188), t2_title, font=f_t2, fill=WHITE)

    # 表格主卡
    d2.rounded_rectangle((56, 272, W - 56, 1142), radius=34, fill=palette["cream"])
    headers = tbl.get("headers") or ["對照情境", "一般沒注意", "阿算精算作法"]
    while len(headers) < 3:
        headers.append("")
    rows = (tbl.get("rows") or [])[:3]

    # 三欄寬度分配：左欄 260px、中欄 315px、右欄（精算亮點欄）345px
    col_x = [84, 352, 675]
    col_w = [256, 311, 321]
    hdr_y1, hdr_y2 = 304, 378
    hdr_bgs = [palette["dark"], (107, 114, 128), (21, 128, 61)]
    f_thdr = load_font(29, bold=True)
    for ci in range(3):
        d2.rounded_rectangle((col_x[ci], hdr_y1, col_x[ci] + col_w[ci], hdr_y2), radius=16, fill=hdr_bgs[ci])
        htxt = strip_emoji_for_pillow(headers[ci])
        hf = fit_single_line_font(d2, htxt, col_w[ci] - 24, start_size=29, min_size=20, bold=True)
        hw = d2.textlength(htxt, font=hf)
        d2.text((col_x[ci] + (col_w[ci] - hw) / 2, hdr_y1 + (74 - hf.size) // 2 - 3), htxt, font=hf, fill=WHITE)

    row_y = 398
    row_h = 178
    f_cell = load_font(29, bold=True)
    for r_item in rows:
        cells = list(r_item) + ["", "", ""]
        cell_bgs = [(255, 255, 255), palette["bad_bg"], palette["good_bg"]]
        cell_fgs = [palette["text_dark"], palette["bad_fg"], palette["good_fg"]]
        for ci in range(3):
            d2.rounded_rectangle(
                (col_x[ci], row_y, col_x[ci] + col_w[ci], row_y + row_h - 16),
                radius=18,
                fill=cell_bgs[ci],
                outline=palette["highlight"] if ci == 2 else (226, 224, 216),
                width=3 if ci == 2 else 2,
            )
            ctxt = strip_emoji_for_pillow(cells[ci])
            clines = smart_wrap_cjk_text(d2, ctxt, f_cell, col_w[ci] - 28)[:3]
            total_th = len(clines) * 38
            cy_text = row_y + max(14, (row_h - 16 - total_th) // 2 - 2)
            for cl in clines:
                cw_l = d2.textlength(cl, font=f_cell)
                d2.text((col_x[ci] + (col_w[ci] - cw_l) / 2, cy_text), cl, font=f_cell, fill=cell_fgs[ci])
                cy_text += 38
        row_y += row_h

    # 底部黃金結論框
    takeaway = strip_emoji_for_pillow(tbl.get("takeaway") or "結論：把規則算清楚，不用省吃儉用也能幫家裡無痛加薪！")
    tk_top = 950
    d2.rounded_rectangle((84, tk_top, W - 84, 1114), radius=22, fill=palette["amber_bg"], outline=palette["highlight"], width=3)
    mini_m = render_kawaii_mascot_sticker(effective_mascot, target_size=118)
    img2.alpha_composite(mini_m, dest=(102, tk_top + 22))
    f_tk = load_font(31, bold=True)
    tk_lines = smart_wrap_cjk_text(d2, takeaway, f_tk, W - 340)[:3]
    tky = tk_top + max(22, (164 - len(tk_lines) * 42) // 2)
    for tl in tk_lines:
        d2.text((236, tky), tl, font=f_tk, fill=palette["dark"])
        tky += 42

    s2_cta = "繼續往左滑｜看 3 步實戰避坑清單  >>"
    d2.rounded_rectangle((60, 1168, W - 60, 1258), radius=45, fill=palette["highlight"])
    s2w = d2.textlength(s2_cta, font=f_sw)
    d2.text(((W - s2w) / 2, 1190), s2_cta, font=f_sw, fill=palette["dark"])

    p2 = OUTPUT_DIR / f"suansuan_carousel_{ts_prefix}_02.jpg"
    img2.convert("RGB").save(p2, format="JPEG", quality=94, optimize=True)
    saved_paths.append(str(p2))

    # ==================== Slide 3：3 步實戰避坑清單卡 ====================
    img3 = Image.new("RGBA", (W, H), palette["dark"] + (255,))
    d3 = ImageDraw.Draw(img3)
    _draw_slide_header_and_footer(img3, d3, palette, brand_name, social_handle, aspect_badge, website_url, 3, 4)

    t3_tag = "跟著阿算一步一步做"
    t3_w = int(d3.textlength(t3_tag, font=f_t2_tag)) + 48
    d3.rounded_rectangle((64, 116, 64 + t3_w, 168), radius=26, fill=palette["highlight"])
    d3.text((88, 124), t3_tag, font=f_t2_tag, fill=palette["dark"])

    t3_title = strip_emoji_for_pillow(steps_s.get("title") or "照著做不吃虧｜3 步實戰檢核清單")
    f_t3 = fit_single_line_font(d3, t3_title, W - 128, start_size=46, min_size=30, bold=True)
    d3.text((64, 188), t3_title, font=f_t3, fill=WHITE)

    d3.rounded_rectangle((56, 272, W - 56, 1142), radius=34, fill=palette["cream"])
    step_list = (steps_s.get("steps") or [])[:3]
    step_colors = [(27, 107, 80), (217, 119, 6), (37, 99, 235)]
    sy_card = 308
    f_shead = load_font(35, bold=True)
    f_sdesc = load_font(31, bold=False)
    f_sbadge = load_font(24, bold=True)

    for idx_s, st_obj in enumerate(step_list, start=1):
        scol = step_colors[(idx_s - 1) % 3]
        box_h = 248
        d3.rounded_rectangle((88, sy_card, W - 88, sy_card + box_h), radius=24, fill=WHITE, outline=(224, 220, 210), width=3)
        d3.rounded_rectangle((88, sy_card, 106, sy_card + box_h), radius=9, fill=scol)

        step_lbl = f"STEP 0{idx_s}"
        d3.rounded_rectangle((128, sy_card + 24, 268, sy_card + 68), radius=22, fill=scol)
        slw = d3.textlength(step_lbl, font=f_sbadge)
        d3.text((128 + (140 - slw) / 2, sy_card + 31), step_lbl, font=f_sbadge, fill=WHITE)

        head_txt = strip_emoji_for_pillow(st_obj.get("head") or f"重點檢查 {idx_s}")
        hf_s = fit_single_line_font(d3, head_txt, W - 400, start_size=35, min_size=25, bold=True)
        d3.text((286, sy_card + 24), head_txt, font=hf_s, fill=palette["text_dark"])

        desc_txt = strip_emoji_for_pillow(st_obj.get("desc") or "")
        d_lines = smart_wrap_cjk_text(d3, desc_txt, f_sdesc, W - 236)[:3]
        dy = sy_card + 88
        for dl in d_lines:
            d3.text((128, dy), dl, font=f_sdesc, fill=(55, 65, 81))
            dy += 44

        sy_card += box_h + 24

    s3_cta = "最後一頁｜免自己查！領官方活動直達入口  >>" if has_ev else "最後一頁｜領取阿算寫的免費 5 秒試算機  >>"
    d3.rounded_rectangle((60, 1168, W - 60, 1258), radius=45, fill=palette["highlight"])
    s3w = d3.textlength(s3_cta, font=f_sw)
    d3.text(((W - s3w) / 2, 1190), s3_cta, font=f_sw, fill=palette["dark"])

    p3 = OUTPUT_DIR / f"suansuan_carousel_{ts_prefix}_03.jpg"
    img3.convert("RGB").save(p3, format="JPEG", quality=94, optimize=True)
    saved_paths.append(str(p3))

    # ==================== Slide 4：高轉換收藏＆懶人直達入口／免費試算尾卡（零懸空冒號！） ====================
    img4 = Image.new("RGBA", (W, H), palette["dark"] + (255,))
    d4 = ImageDraw.Draw(img4)
    _draw_slide_header_and_footer(img4, d4, palette, brand_name, social_handle, aspect_badge, website_url, 4, 4)

    big_mascot = render_kawaii_mascot_sticker(effective_mascot, target_size=248)
    img4.alpha_composite(big_mascot, dest=((W - 248) // 2, 112))

    d4.rounded_rectangle((60, 386, W - 60, 1142), radius=36, fill=palette["cream"])

    c4_title = strip_emoji_for_pillow(cta_s.get("title") or "免翻公文！阿算把免費試算機寫好了").rstrip("：:")
    f_c4t = fit_single_line_font(d4, c4_title, W - 180, start_size=46, min_size=30, bold=True)
    c4tw = d4.textlength(c4_title, font=f_c4t)
    d4.text(((W - c4tw) / 2, 430), c4_title, font=f_c4t, fill=palette["dark"])

    c4_ben = strip_emoji_for_pillow(cta_s.get("benefit") or "免註冊・零廣告・拉動滑桿 5 秒算出你家能省多少").rstrip("：:")
    f_c4b = fit_single_line_font(d4, c4_ben, W - 200, start_size=31, min_size=22, bold=True)
    c4bw = d4.textlength(c4_ben, font=f_c4b)
    d4.rounded_rectangle((100, 506, W - 100, 578), radius=20, fill=palette["amber_bg"], outline=palette["highlight"], width=3)
    d4.text(((W - c4bw) / 2, 522), c4_ben, font=f_c4b, fill=palette["dark"])

    act1 = strip_emoji_for_pillow(cta_s.get("action_primary") or "先按貼文右下角【收藏】發薪或申辦前隨時拿出來對").rstrip("：:")
    act2 = strip_emoji_for_pillow(cta_s.get("action_secondary") or f"點主頁 {normalize_social_handle(social_handle)} 連結，或看一樓留言領取！").rstrip("：:")

    for idx_a, (badge_lbl, act_txt, col_a) in enumerate([
        ("動作 1｜先存起來防忘記", act1, (27, 107, 80)),
        ("動作 2｜懶人免查直達入口" if has_ev else "動作 2｜立即打開免費試算", act2, (217, 119, 6)),
    ]):
        ay = 616 + idx_a * 238
        d4.rounded_rectangle((96, ay, W - 96, ay + 206), radius=24, fill=WHITE, outline=col_a, width=4)
        f_ab = load_font(25, bold=True)
        abw = int(d4.textlength(badge_lbl, font=f_ab))
        pill_w = abw + 48
        d4.rounded_rectangle((126, ay + 22, 126 + pill_w, ay + 68), radius=23, fill=col_a)
        d4.text((126 + 24, ay + 29), badge_lbl, font=f_ab, fill=WHITE)

        f_at = load_font(34, bold=True)
        alines = smart_wrap_cjk_text(d4, act_txt, f_at, W - 260)[:2]
        aty = ay + 86
        for al in alines:
            d4.text((128, aty), al, font=f_at, fill=palette["text_dark"])
            aty += 48

    end_pill = f"追蹤 {normalize_social_handle(social_handle)} ・ 每週幫全家多存一筆買菜金！"
    d4.rounded_rectangle((60, 1168, W - 60, 1258), radius=45, fill=palette["highlight"])
    f_ep = fit_single_line_font(d4, end_pill, W - 160, start_size=35, min_size=24, bold=True)
    epw = d4.textlength(end_pill, font=f_ep)
    d4.text(((W - epw) / 2, 1192), end_pill, font=f_ep, fill=palette["dark"])

    p4 = OUTPUT_DIR / f"suansuan_carousel_{ts_prefix}_04.jpg"
    img4.convert("RGB").save(p4, format="JPEG", quality=94, optimize=True)
    saved_paths.append(str(p4))

    log_cb(f"[4頁輪播美編] 已生成 4 張高收藏圖卡（色系：{theme_key}｜角色：{effective_mascot}）！")
    return saved_paths


def render_brand_infographic(
    card_data: Dict[str, Any],
    brand_name: str,
    website_url: str,
    aspect_badge: str,
    mascot_id: str,
    log_cb,
    social_handle: str = DEFAULT_SOCIAL_HANDLE,
    theme_id: str = "emerald",
) -> str:
    """繪製單張濃縮版 1080x1350 品牌圖卡（已修復缺字 ▯、小數點斷行與頁尾貼邊問題）。"""
    W, H = 1080, 1350
    palette = CARD_THEMES.get(theme_id, CARD_THEMES["emerald"])
    WHITE = (255, 255, 255)

    img = Image.new("RGBA", (W, H), palette["dark"] + (255,))
    draw = ImageDraw.Draw(img)
    _draw_slide_header_and_footer(img, draw, palette, brand_name, social_handle, aspect_badge, website_url, 1, 1)
    _draw_sparkle(draw, 735, 145, 14, palette["highlight"])

    f_tag = load_font(31, bold=True)
    f_title = load_font(52, bold=True)
    f_bullet_num = load_font(31, bold=True)
    f_bullet = load_font(35, bold=True)

    effective_mascot = mascot_id if mascot_id != "auto" else "shiba_calc"
    sticker = render_kawaii_mascot_sticker(effective_mascot, target_size=270)
    img.alpha_composite(sticker, dest=(W - 64 - 270, 118))

    tag_text = strip_emoji_for_pillow(card_data.get("card_tag") or "小家庭必收懶人包")
    f_tag_fit = fit_single_line_font(draw, tag_text, 590, start_size=31, min_size=22, bold=True)
    tag_w = int(draw.textlength(tag_text, font=f_tag_fit)) + 52
    draw.rounded_rectangle((64, 124, 64 + tag_w, 184), radius=30, fill=palette["highlight"])
    draw.text((90, 134), tag_text, font=f_tag_fit, fill=palette["dark"])

    title_text = strip_emoji_for_pillow(card_data.get("card_title") or "把每一塊錢算清楚，一年幫全家多存一筆！")
    title_font = f_title
    title_lines = smart_wrap_cjk_text(draw, title_text, title_font, 640)
    if len(title_lines) > 3:
        title_font = load_font(44, bold=True)
        title_lines = smart_wrap_cjk_text(draw, title_text, title_font, 640)[:3]

    cur_y = 206
    line_step = 72 if title_font.size >= 50 else 62
    for line in title_lines:
        draw.text((64, cur_y), line, font=title_font, fill=WHITE)
        cur_y += line_step

    card_top = max(cur_y + 28, 420)
    card_bottom = 1146
    draw.rounded_rectangle((60, card_top, W - 60, card_bottom), radius=36, fill=palette["cream"])

    hero_text = strip_emoji_for_pillow(card_data.get("card_highlight") or "省錢重點一次看")
    hero_box_top = card_top + 34
    hero_box_bottom = hero_box_top + 142
    draw.rounded_rectangle(
        (96, hero_box_top, W - 96, hero_box_bottom),
        radius=24,
        fill=palette["amber_bg"],
        outline=palette["highlight"],
        width=4,
    )
    _draw_coin(draw, 146, (hero_box_top + hero_box_bottom) // 2, 24)
    _draw_coin(draw, W - 146, (hero_box_top + hero_box_bottom) // 2, 24)

    hero_font = fit_single_line_font(draw, hero_text, W - 340, start_size=64, min_size=34, bold=True)
    hw = draw.textlength(hero_text, font=hero_font)
    draw.text(((W - hw) / 2, hero_box_top + (142 - hero_font.size) // 2 - 6), hero_text, font=hero_font, fill=palette["dark"])

    bullets = (card_data.get("card_bullets") or [
        "1 分鐘抓出日常最容易漏掉的省錢好康",
        "把複雜規定整理成白話重點與免費試算工具",
        "先按右下角收藏，隨時打開對照最划算",
    ])[:3]
    b_y = hero_box_bottom + 38
    available_h = card_bottom - b_y - 24
    row_step = max(130, available_h // max(len(bullets), 1))

    badge_colors = [(27, 107, 80), (217, 119, 6), (37, 99, 235)]
    for idx, b_txt in enumerate(bullets, start=1):
        badge_r = 27
        bx = 110 + badge_r
        by = b_y + 30
        b_col = badge_colors[(idx - 1) % len(badge_colors)]
        draw.ellipse((bx - badge_r, by - badge_r, bx + badge_r, by + badge_r), fill=b_col)
        num_str = str(idx)
        nw = draw.textlength(num_str, font=f_bullet_num)
        draw.text((bx - nw / 2, by - 21), num_str, font=f_bullet_num, fill=WHITE)

        blines = smart_wrap_cjk_text(draw, strip_emoji_for_pillow(b_txt), f_bullet, W - 285)[:2]
        ty = b_y + (4 if len(blines) == 2 else 14)
        for bl in blines:
            draw.text((186, ty), bl, font=f_bullet, fill=palette["text_dark"])
            ty += 48

        if idx < len(bullets):
            sep_y = b_y + row_step - 18
            if sep_y < card_bottom - 16:
                draw.line((110, sep_y, W - 110, sep_y), fill=(226, 222, 212), width=2)
        b_y += row_step

    cta_text = strip_emoji_for_pillow(card_data.get("card_cta") or "按右下角收藏・點主頁領免費試算機").rstrip("：:")
    cta_top, cta_bottom = 1172, 1262
    draw.rounded_rectangle((60, cta_top, W - 60, cta_bottom), radius=45, fill=palette["highlight"])
    cta_font = fit_single_line_font(draw, cta_text, W - 170, start_size=36, min_size=24, bold=True)
    cw = draw.textlength(cta_text, font=cta_font)
    draw.text(((W - cw) / 2, cta_top + (90 - cta_font.size) // 2 - 4), cta_text, font=cta_font, fill=palette["dark"])

    out_rgb = img.convert("RGB")
    filename = f"suansuan_card_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
    out_path = OUTPUT_DIR / filename
    out_rgb.save(out_path, format="JPEG", quality=94, optimize=True)
    log_cb(f"[單張美編] 已生成 4:5 圖卡（角色：{effective_mascot}）：{out_path.name}")
    return str(out_path)


def generate_social_profile_kit(
    brand_name: str,
    social_handle: str,
    portal_url: str,
    log_cb,
) -> Dict[str, Any]:
    """一鍵生成三平台門面高清圖檔包：FB 1640x624 封面橫幅、800x800 柴犬頭像、4組 IG 精選限動封面與導覽圖！"""
    PROFILE_KIT_DIR.mkdir(parents=True, exist_ok=True)
    handle = normalize_social_handle(social_handle)
    short_url = sanitize_social_text(portal_url, "generic", OFFICIAL_PORTAL_URL, False).replace("https://", "").replace("http://", "").rstrip("/")
    pal = CARD_THEMES["emerald"]
    WHITE = (255, 255, 255)
    outputs: List[str] = []

    # 1. Facebook 粉絲專頁專屬封面橫幅 (1640 x 624 px，考量桌機與手機安全區 X=180..1460, Y=65..555)
    cw, ch = 1640, 624
    fb_cov = Image.new("RGBA", (cw, ch), pal["dark"] + (255,))
    dc = ImageDraw.Draw(fb_cov)
    dc.ellipse((-120, -180, 520, 460), fill=pal["accent"] + (255,))
    dc.ellipse((1140, 220, 1780, 820), fill=pal["accent"] + (255,))
    _draw_sparkle(dc, 1020, 118, 18, pal["highlight"])
    _draw_sparkle(dc, 220, 520, 14, pal["muted"])

    # 右側大型柴犬阿算貼紙（安全區內 X=1060..1450）
    shiba_big = render_kawaii_mascot_sticker("shiba_calc", target_size=390)
    fb_cov.alpha_composite(shiba_big, dest=(1065, 116))

    # 左側品牌膠囊與主標（避開左下頭像遮擋區，整體置於 X=230..1030）
    f_cov_tag = load_font(28, bold=True)
    tag_s = f"台灣小家庭免費精算工具室  ｜  {handle}"
    tw_s = int(dc.textlength(tag_s, font=f_cov_tag)) + 48
    dc.rounded_rectangle((220, 82, 220 + tw_s, 138), radius=28, fill=pal["highlight"])
    dc.text((244, 91), tag_s, font=f_cov_tag, fill=pal["dark"])

    f_cov_h1 = load_font(56, bold=True)
    dc.text((220, 162), "把每一分補助與省息算清楚！", font=f_cov_h1, fill=WHITE)
    f_cov_h2 = load_font(32, bold=True)
    dc.text((224, 242), "免註冊・零廣告・打開手機拉動滑桿 5 秒算出你家能領多少錢", font=f_cov_h2, fill=pal["muted"])

    # 四大工具亮點膠囊 2x2 矩陣
    pills = [
        ("薪資實領＆勞退節稅", "防高薪低報年虧 $11,160"),
        ("300億擴大租金補貼", "免房東同意・新生兒最高 3 倍"),
        ("育兒津貼＆留停8成薪", "公托準公共差額一鍵對照"),
        ("房貸省息＆3.5%活存", "新戶開戶排行現領 $500+"),
    ]
    f_p1 = load_font(26, bold=True)
    f_p2 = load_font(21, bold=False)
    for idx_p, (p_head, p_sub) in enumerate(pills):
        px = 220 + (idx_p % 2) * 405
        py = 312 + (idx_p // 2) * 102
        dc.rounded_rectangle((px, py, px + 386, py + 86), radius=18, fill=pal["cream"], outline=pal["highlight"], width=3)
        dc.text((px + 22, py + 11), p_head, font=f_p1, fill=pal["dark"])
        dc.text((px + 22, py + 47), p_sub, font=f_p2, fill=(75, 85, 99))

    f_cov_url = load_font(24, bold=True)
    dc.text((224, 534), f"免費一鍵試算傳送門：{short_url}", font=f_cov_url, fill=pal["highlight"])

    fb_cov_path = PROFILE_KIT_DIR / "01_FB粉專封面橫幅_1640x624.png"
    fb_cov.save(fb_cov_path, format="PNG", optimize=True)
    outputs.append(str(fb_cov_path))

    # 2. 高辨識度三平台通用柴犬阿算大頭貼 (800 x 800 px，圓形裁切安全設計)
    av_sz = 800
    av = Image.new("RGBA", (av_sz, av_sz), pal["dark"] + (255,))
    da = ImageDraw.Draw(av)
    da.ellipse((28, 28, av_sz - 28, av_sz - 28), fill=pal["accent"], outline=pal["highlight"], width=16)
    shiba_av = render_kawaii_mascot_sticker("shiba_calc", target_size=620)
    av.alpha_composite(shiba_av, dest=((av_sz - 620) // 2, 46))
    da.rounded_rectangle((190, 638, av_sz - 190, 718), radius=40, fill=pal["highlight"])
    f_av = load_font(42, bold=True)
    av_lbl = "算算日子"
    avw = da.textlength(av_lbl, font=f_av)
    da.text(((av_sz - avw) / 2, 648), av_lbl, font=f_av, fill=pal["dark"])

    av_path = PROFILE_KIT_DIR / "02_三平台高辨識度柴犬頭像_800x800.png"
    av.save(av_path, format="PNG", optimize=True)
    outputs.append(str(av_path))

    # 3. IG 精選限動封面圖 4 張 ＋ 限動導覽內容圖 4 張 (1080 x 1920 px)
    hl_specs = [
        ("03_IG精選封面_薪資試算", "04_IG限動導覽卡_薪資試算", "shiba_calc", "emerald", "薪水試算", "2026-2027 薪資實領＆節稅機", "輸入月薪 5 秒查勞健保自付額、防高薪低報年虧 $11,160，再算勞退自提省稅金額！", TOOL_DEEP_LINKS["salary"]),
        ("05_IG精選封面_租屋補助", "06_IG限動導覽卡_租屋補助", "cozy_house", "sage", "租屋補助", "300億擴大租金補貼 30秒試算", "免房東同意！全台 22 縣市門檻、新婚 1.3 倍與新生兒最高 3 倍加碼金額直接算！", TOOL_DEEP_LINKS["rent"]),
        ("07_IG精選封面_育兒津貼", "08_IG限動導覽卡_育兒津貼", "chick_baby", "sage", "育兒留停", "育兒津貼 vs 公托準公共試算", "自己帶 $5,000、公托 $7,000、準公共 $13,000 差額比較＋父母雙領育嬰留停 8 成薪！", TOOL_DEEP_LINKS["childcare"]),
        ("09_IG精選封面_高利活存", "10_IG限動導覽卡_高利活存", "pink_piggy", "navy", "領$500活存", "3.5% 高利數位帳戶＆開戶禮排行", "10萬預備金年領 $3,500 買菜金！台新 Richart 領 $300＋永豐大戶領 $200 專屬通道！", TOOL_DEEP_LINKS["digital_banks"]),
    ]

    for cov_name, sty_name, m_id, th_key, short_lbl, sty_title, sty_desc, deep_u in hl_specs:
        th_p = CARD_THEMES[th_key]
        # 3A: Highlight Cover (中央 700x700 圓形安全區供 IG 精選小圓圈 100% 同心圓置中裁切)
        hc = Image.new("RGBA", (1080, 1920), th_p["dark"] + (255,))
        dhc = ImageDraw.Draw(hc)
        dhc.ellipse((190, 610, 890, 1310), fill=th_p["accent"], outline=th_p["highlight"], width=14)
        st_hc = render_kawaii_mascot_sticker(m_id, target_size=520)
        hc.alpha_composite(st_hc, dest=((1080 - 520) // 2, (1920 - 520) // 2))
        f_hl = load_font(54, bold=True)
        hlw = dhc.textlength(short_lbl, font=f_hl)
        dhc.text(((1080 - hlw) / 2, 1350), short_lbl, font=f_hl, fill=th_p["highlight"])
        cov_p = PROFILE_KIT_DIR / f"{cov_name}_1080x1920.png"
        hc.save(cov_p, format="PNG", optimize=True)
        outputs.append(str(cov_p))

        # 3B: IG Story Guide Slide (可發限動並在上方貼 IG「連結貼紙」釘選為精選限動！)
        sg = Image.new("RGBA", (1080, 1920), th_p["dark"] + (255,))
        dsg = ImageDraw.Draw(sg)
        dsg.ellipse((-100, -100, 440, 440), fill=th_p["accent"] + (255,))
        st_sg = render_kawaii_mascot_sticker(m_id, target_size=340)
        sg.alpha_composite(st_sg, dest=((1080 - 340) // 2, 210))

        dsg.rounded_rectangle((72, 600, 1008, 1560), radius=42, fill=th_p["cream"])
        f_sgt = fit_single_line_font(dsg, sty_title, 840, start_size=50, min_size=32, bold=True)
        sgtw = dsg.textlength(sty_title, font=f_sgt)
        dsg.text(((1080 - sgtw) / 2, 665), sty_title, font=f_sgt, fill=th_p["dark"])

        f_sgd = load_font(36, bold=True)
        d_lines = smart_wrap_cjk_text(dsg, sty_desc, f_sgd, 800)
        dy_s = 775
        for dl in d_lines:
            dsg.text((140, dy_s), dl, font=f_sgd, fill=th_p["text_dark"])
            dy_s += 56

        # 留出完美虛線框提醒使用者在 IG 限動貼上「🔗 連結貼紙」
        dsg.rounded_rectangle((140, 1120, 940, 1360), radius=30, fill=th_p["amber_bg"], outline=th_p["highlight"], width=6)
        f_tip1 = load_font(38, bold=True)
        tip1 = "👇 點擊下方連結貼紙・5秒免費試算 👇"
        tip1_clean = strip_emoji_for_pillow(tip1)
        t1w = dsg.textlength(tip1_clean, font=f_tip1)
        dsg.text(((1080 - t1w) / 2, 1152), tip1_clean, font=f_tip1, fill=th_p["dark"])

        short_deep = deep_u.replace("https://", "")
        f_tip2 = fit_single_line_font(dsg, short_deep, 740, start_size=26, min_size=18, bold=False)
        t2w = dsg.textlength(short_deep, font=f_tip2)
        dsg.text(((1080 - t2w) / 2, 1295), short_deep, font=f_tip2, fill=(90, 90, 90))

        f_sgf = load_font(30, bold=True)
        foot_sg = f"算算日子｜阿算精算室  {handle}"
        fsw = dsg.textlength(foot_sg, font=f_sgf)
        dsg.text(((1080 - fsw) / 2, 1650), foot_sg, font=f_sgf, fill=th_p["muted"])

        sty_p = PROFILE_KIT_DIR / f"{sty_name}_1080x1920.jpg"
        sg.convert("RGB").save(sty_p, format="JPEG", quality=94, optimize=True)
        outputs.append(str(sty_p))

    log_cb(f"[門面圖檔包] 已成功產出 {len(outputs)} 張高清品牌門面圖檔至：{PROFILE_KIT_DIR}")
    return {"dir": str(PROFILE_KIT_DIR), "files": outputs}


def prepare_external_image_for_meta(local_path: str, log_cb, idx_suffix: str = "") -> str:
    with Image.open(local_path) as raw_img:
        img = raw_img.copy()
    if img.mode in ("RGBA", "P", "LA"):
        bg = Image.new("RGB", img.size, (255, 255, 255))
        if img.mode == "P":
            img = img.convert("RGBA")
        bg.paste(img, mask=img.split()[-1] if img.mode in ("RGBA", "LA") else None)
        img = bg
    elif img.mode != "RGB":
        img = img.convert("RGB")

    w, h = img.size
    ratio = w / h
    if ratio < 0.8:
        new_w = int(h * 0.8)
        canvas = Image.new("RGB", (new_w, h), (255, 255, 255))
        canvas.paste(img, ((new_w - w) // 2, 0))
        img = canvas
        log_cb("  [圖片優化] 已安全補邊至 4:5 比例以符合 IG 規範。")
    elif ratio > 1.91:
        new_h = int(w / 1.91)
        canvas = Image.new("RGB", (w, new_h), (255, 255, 255))
        canvas.paste(img, (0, (new_h - h) // 2))
        img = canvas
        log_cb("  [圖片優化] 已安全補邊至 1.91:1 比例以符合 IG 規範。")

    w, h = img.size
    if w > 1440:
        img = img.resize((1440, int(h * 1440 / w)), Image.Resampling.LANCZOS)
    elif w < 320:
        img = img.resize((320, int(h * 320 / w)), Image.Resampling.LANCZOS)

    suf = f"_{idx_suffix}" if idx_suffix else ""
    out_path = OUTPUT_DIR / f"meta_ready_{datetime.now().strftime('%Y%m%d_%H%M%S')}{suf}.jpg"
    img.save(out_path, format="JPEG", quality=92, optimize=True)
    return str(out_path)

# ==============================================================================
# 模組 4：多圖圖床中繼 ＋ IG 原生輪播 / FB 多圖搶一樓 / Threads 脆體一樓回覆 ＋ 關鍵字自動巡檢
# ==============================================================================
def upload_to_imgbb(local_path: str, api_key: str, log_cb) -> str:
    if not api_key:
        raise ValueError("尚未設定 ImgBB API Key（IG 與 Threads 官方 API 需要公開圖片網址才能發圖文）。")
    log_cb(f"[圖床中繼] 正在上傳圖卡 ({os.path.basename(local_path)}) 取得公開 HTTPS 網址...")
    with open(local_path, "rb") as f:
        b64_img = base64.b64encode(f.read()).decode("utf-8")
    resp = requests.post(
        "https://api.imgbb.com/1/upload",
        data={"key": api_key, "image": b64_img, "expiration": 86400},
        timeout=60,
    )
    data = resp.json()
    if resp.status_code != 200 or not data.get("success"):
        raise RuntimeError(f"ImgBB 上傳失敗: {data.get('error', {}).get('message', resp.text)}")
    url = data["data"]["url"]
    log_cb(f"[圖床中繼] 成功取得公開網址: {url}")
    return url


def upload_multiple_to_imgbb(local_paths: List[str], api_key: str, log_cb) -> List[str]:
    urls: List[str] = []
    for idx, p in enumerate(local_paths, start=1):
        if p and os.path.exists(p):
            log_cb(f"[多圖上傳 {idx}/{len(local_paths)}] 準備上傳輪播圖卡...")
            urls.append(upload_to_imgbb(p, api_key, log_cb))
    return urls


class SocialPublisher:
    def __init__(self, cfg: Dict[str, Any], log_cb):
        self.cfg = cfg
        self.log = log_cb
        self.api_ver = (cfg.get("graph_api_version") or "v21.0").strip()

    def auto_discover_fb_and_ig(self, user_token: str) -> Dict[str, str]:
        if not user_token:
            raise ValueError("請先貼上 Meta User Access Token！")
        url = f"https://graph.facebook.com/{self.api_ver}/me/accounts"
        resp = requests.get(
            url,
            params={
                "fields": "id,name,access_token,instagram_business_account{id,username}",
                "access_token": user_token,
            },
            timeout=20,
        )
        data = resp.json()
        if resp.status_code != 200 or "data" not in data:
            raise RuntimeError(data.get("error", {}).get("message", resp.text))
        pages = data["data"]
        if not pages:
            raise RuntimeError("此帳號下未找到任何可管理的 Facebook 粉絲專頁。")

        page = pages[0]
        ig_info = page.get("instagram_business_account") or {}
        return {
            "fb_page_name": page.get("name", ""),
            "fb_page_id": page.get("id", ""),
            "fb_page_access_token": page.get("access_token", ""),
            "ig_user_id": ig_info.get("id", ""),
            "ig_username": ig_info.get("username", ""),
        }

    def auto_discover_threads(self, threads_token: str) -> Dict[str, str]:
        if not threads_token:
            raise ValueError("請先貼上 Threads Access Token！")
        resp = requests.get(
            "https://graph.threads.net/v1.0/me",
            params={"fields": "id,username", "access_token": threads_token},
            timeout=20,
        )
        data = resp.json()
        if resp.status_code != 200 or "id" not in data:
            raise RuntimeError(data.get("error", {}).get("message", resp.text))
        return {"threads_user_id": data["id"], "threads_username": data.get("username", "")}

    # ---------- 三平台原生差異化發佈（支援多圖輪播 ＋ 自動搶一樓留言） ----------
    def publish_facebook(
        self,
        message: str,
        local_image: Optional[str] = None,
        image_url: Optional[str] = None,
        local_images: Optional[List[str]] = None,
        first_comment: str = "",
        dry_run: bool = False,
    ) -> Dict[str, Any]:
        imgs = [p for p in (local_images or ([local_image] if local_image else [])) if p and os.path.exists(p)]
        if dry_run:
            self.log(f"[Facebook] (測試模式) 模擬發佈成功（圖片 {len(imgs)} 張｜一樓留言：{'有' if first_comment.strip() else '無'}）")
            return {"status": "dry_run", "post_id": "", "photo_id": "", "permalink": "", "message": "測試演練成功"}

        page_id = self.cfg.get("fb_page_id", "").strip()
        token = self.cfg.get("fb_page_access_token", "").strip()
        if not page_id or not token:
            return {"status": "failed", "post_id": "", "photo_id": "", "permalink": "", "message": "尚未設定 FB Page ID 或 Token"}

        try:
            post_id = ""
            photo_id = ""

            # 多圖貼文模式（>= 2 張圖卡時，先以未公開上傳取得 media_fbid 再組合成多圖動態）
            if len(imgs) >= 2:
                self.log(f"[Facebook] 正在上傳 {len(imgs)} 張懶人包圖卡組裝多圖貼文...")
                media_ids: List[str] = []
                for idx_i, p_path in enumerate(imgs):
                    with open(p_path, "rb") as f:
                        ru = requests.post(
                            f"https://graph.facebook.com/{self.api_ver}/{page_id}/photos",
                            data={"published": "false", "access_token": token},
                            files={"source": f},
                            timeout=60,
                        )
                    du = ru.json()
                    if ru.status_code == 200 and "id" in du:
                        media_ids.append(str(du["id"]))
                    else:
                        self.log(f"  [FB 子圖 {idx_i + 1} 提醒] {du.get('error', {}).get('message', ru.text[:80])}")

                if len(media_ids) >= 2:
                    feed_data: Dict[str, Any] = {"message": message, "access_token": token}
                    for idx_m, mid in enumerate(media_ids):
                        feed_data[f"attached_media[{idx_m}]"] = json.dumps({"media_fbid": mid})
                    rf = requests.post(
                        f"https://graph.facebook.com/{self.api_ver}/{page_id}/feed",
                        data=feed_data,
                        timeout=60,
                    )
                    df = rf.json()
                    if rf.status_code == 200 and "id" in df:
                        post_id = str(df["id"])
                        photo_id = media_ids[0]

            # 單圖或降級備援模式
            if not post_id:
                first_img = imgs[0] if imgs else None
                if first_img and os.path.exists(first_img):
                    url = f"https://graph.facebook.com/{self.api_ver}/{page_id}/photos"
                    with open(first_img, "rb") as f:
                        r = requests.post(
                            url,
                            data={"caption": message, "access_token": token, "published": "true"},
                            files={"source": f},
                            timeout=60,
                        )
                elif image_url:
                    url = f"https://graph.facebook.com/{self.api_ver}/{page_id}/photos"
                    r = requests.post(
                        url,
                        data={"url": image_url, "caption": message, "access_token": token, "published": "true"},
                        timeout=60,
                    )
                else:
                    url = f"https://graph.facebook.com/{self.api_ver}/{page_id}/feed"
                    r = requests.post(url, data={"message": message, "access_token": token}, timeout=60)
                d = r.json()
                if r.status_code == 200 and ("id" in d or "post_id" in d):
                    post_id = str(d.get("post_id") or d.get("id"))
                    photo_id = str(d.get("id") or "")
                else:
                    err = d.get("error", {}).get("message", r.text)
                    self.log(f"[Facebook] 發佈失敗: {err}")
                    return {"status": "failed", "post_id": "", "photo_id": "", "permalink": "", "message": err}

            permalink = f"https://www.facebook.com/{post_id}"
            try:
                rp = requests.get(
                    f"https://graph.facebook.com/{self.api_ver}/{post_id}",
                    params={"fields": "permalink_url", "access_token": token},
                    timeout=15,
                ).json()
                if rp.get("permalink_url"):
                    permalink = rp["permalink_url"]
            except Exception:
                pass

            self.log(f"[Facebook] 貼文發佈成功！ID: {post_id}")

            # 自動搶一樓留言放專屬試算連結（保護主文自然觸及率！）
            if first_comment.strip():
                time.sleep(2)
                try:
                    rc = requests.post(
                        f"https://graph.facebook.com/{self.api_ver}/{post_id}/comments",
                        data={"message": first_comment.strip(), "access_token": token},
                        timeout=30,
                    )
                    dc = rc.json()
                    if rc.status_code == 200 and "id" in dc:
                        self.log(f"[Facebook] 已自動搶一樓留言附上試算機直達連結！(留言ID: {dc['id']})")
                    else:
                        self.log(f"[Facebook] 一樓留言補充略過：{dc.get('error', {}).get('message', rc.text[:80])}")
                except Exception as ce:
                    self.log(f"[Facebook] 一樓留言例外略過：{ce}")

            return {
                "status": "published",
                "post_id": post_id,
                "photo_id": photo_id,
                "permalink": permalink,
                "message": f"發佈成功 (ID: {post_id})",
            }
        except Exception as e:
            self.log(f"[Facebook] 錯誤: {e}")
            return {"status": "failed", "post_id": "", "photo_id": "", "permalink": "", "message": str(e)}

    def publish_instagram(
        self,
        caption: str,
        public_image_url: Optional[str] = None,
        public_image_urls: Optional[List[str]] = None,
        dry_run: bool = False,
    ) -> Dict[str, Any]:
        urls = [u for u in (public_image_urls or ([public_image_url] if public_image_url else [])) if u]
        if dry_run:
            mode_lbl = f"CAROUSEL {len(urls)} 圖輪播" if len(urls) >= 2 else "單張圖文"
            self.log(f"[Instagram] (測試模式) 模擬發佈成功（{mode_lbl}，字數: {len(caption)}）")
            return {"status": "dry_run", "post_id": "", "photo_id": "", "permalink": "", "message": "測試演練成功"}

        ig_id = self.cfg.get("ig_user_id", "").strip()
        token = (self.cfg.get("ig_access_token") or self.cfg.get("fb_page_access_token") or "").strip()
        if not ig_id or not token:
            return {"status": "failed", "post_id": "", "photo_id": "", "permalink": "", "message": "尚未設定 IG Business ID 或 Token"}
        if not urls:
            return {"status": "failed", "post_id": "", "photo_id": "", "permalink": "", "message": "IG 發文需要公開圖片網址（請填入 ImgBB API Key）"}

        try:
            # 多圖原生輪播 CAROUSEL 發佈（高收藏漲粉王牌格式！）
            if len(urls) >= 2:
                self.log(f"[Instagram] 正在建立 {len(urls)} 頁原生滑動輪播 (CAROUSEL) 子項目...")
                child_ids: List[str] = []
                for idx_u, u in enumerate(urls[:10], start=1):
                    rc = requests.post(
                        f"https://graph.facebook.com/{self.api_ver}/{ig_id}/media",
                        data={"image_url": u, "is_carousel_item": "true", "access_token": token},
                        timeout=60,
                    )
                    dc = rc.json()
                    if rc.status_code != 200 or "id" not in dc:
                        err = dc.get("error", {}).get("message", rc.text)
                        raise RuntimeError(f"輪播第 {idx_u} 頁容器失敗: {err}")
                    child_ids.append(str(dc["id"]))

                # 確認各子項目處理完成
                for child_cid in child_ids:
                    for _ in range(8):
                        rs = requests.get(
                            f"https://graph.facebook.com/{self.api_ver}/{child_cid}",
                            params={"fields": "status_code", "access_token": token},
                            timeout=25,
                        ).json()
                        st = rs.get("status_code", "FINISHED")
                        if st == "FINISHED":
                            break
                        if st in ("ERROR", "EXPIRED"):
                            raise RuntimeError(f"IG 輪播子圖狀態異常: {st}")
                        time.sleep(2)

                r1 = requests.post(
                    f"https://graph.facebook.com/{self.api_ver}/{ig_id}/media",
                    data={
                        "media_type": "CAROUSEL",
                        "children": ",".join(child_ids),
                        "caption": caption,
                        "access_token": token,
                    },
                    timeout=60,
                )
            else:
                r1 = requests.post(
                    f"https://graph.facebook.com/{self.api_ver}/{ig_id}/media",
                    data={"image_url": urls[0], "caption": caption, "access_token": token},
                    timeout=60,
                )

            d1 = r1.json()
            if r1.status_code != 200 or "id" not in d1:
                err = d1.get("error", {}).get("message", r1.text)
                self.log(f"[Instagram] 建立母容器失敗: {err}")
                return {"status": "failed", "post_id": "", "photo_id": "", "permalink": "", "message": err}

            cid = d1["id"]
            for _ in range(15):
                time.sleep(3)
                rs = requests.get(
                    f"https://graph.facebook.com/{self.api_ver}/{cid}",
                    params={"fields": "status_code", "access_token": token},
                    timeout=30,
                ).json()
                st = rs.get("status_code", "FINISHED")
                if st == "FINISHED":
                    break
                if st in ("ERROR", "EXPIRED"):
                    return {"status": "failed", "post_id": "", "photo_id": "", "permalink": "", "message": f"IG 媒體處理異常: {st}"}

            r2 = requests.post(
                f"https://graph.facebook.com/{self.api_ver}/{ig_id}/media_publish",
                data={"creation_id": cid, "access_token": token},
                timeout=60,
            )
            d2 = r2.json()
            if r2.status_code == 200 and "id" in d2:
                mid = str(d2["id"])
                permalink = "https://www.instagram.com/"
                try:
                    rp = requests.get(
                        f"https://graph.facebook.com/{self.api_ver}/{mid}",
                        params={"fields": "permalink", "access_token": token},
                        timeout=15,
                    ).json()
                    if rp.get("permalink"):
                        permalink = rp["permalink"]
                except Exception:
                    pass
                self.log(f"[Instagram] 發佈成功！（{'多圖輪播' if len(urls) >= 2 else '單圖'} ID: {mid}）")
                return {
                    "status": "published",
                    "post_id": mid,
                    "photo_id": "",
                    "permalink": permalink,
                    "message": f"發佈成功 (ID: {mid})",
                }
            err = d2.get("error", {}).get("message", r2.text)
            self.log(f"[Instagram] 發佈失敗: {err}")
            return {"status": "failed", "post_id": "", "photo_id": "", "permalink": "", "message": err}
        except Exception as e:
            self.log(f"[Instagram] 錯誤: {e}")
            return {"status": "failed", "post_id": "", "photo_id": "", "permalink": "", "message": str(e)}

    def publish_threads(
        self,
        text: str,
        public_image_url: Optional[str] = None,
        first_reply_text: str = "",
        first_reply_image_url: Optional[str] = None,
        dry_run: bool = False,
    ) -> Dict[str, Any]:
        if dry_run:
            mode_desc = "純脆體主文＋一樓自動補圖文連結" if (not public_image_url and first_reply_text) else "圖文串文"
            self.log(f"[Threads] (測試模式) 模擬發佈成功（{mode_desc}，字數: {len(text)}）")
            return {"status": "dry_run", "post_id": "", "photo_id": "", "permalink": "", "message": "測試演練成功"}

        th_id = self.cfg.get("threads_user_id", "").strip()
        token = self.cfg.get("threads_access_token", "").strip()
        if not th_id or not token:
            return {"status": "failed", "post_id": "", "photo_id": "", "permalink": "", "message": "尚未設定 Threads User ID 或 Token"}
        try:
            payload: Dict[str, Any] = {"text": text[:500], "access_token": token}
            if public_image_url:
                payload["media_type"] = "IMAGE"
                payload["image_url"] = public_image_url
            else:
                payload["media_type"] = "TEXT"

            r1 = requests.post(f"https://graph.threads.net/v1.0/{th_id}/threads", data=payload, timeout=60)
            d1 = r1.json()
            if r1.status_code != 200 or "id" not in d1:
                err = d1.get("error", {}).get("message", r1.text)
                self.log(f"[Threads] 建立主串文容器失敗: {err}")
                return {"status": "failed", "post_id": "", "photo_id": "", "permalink": "", "message": err}
            cid = d1["id"]
            wait_sec = 5 if public_image_url else 2
            for _ in range(12):
                time.sleep(wait_sec)
                rs = requests.get(
                    f"https://graph.threads.net/v1.0/{cid}",
                    params={"fields": "status,error_message", "access_token": token},
                    timeout=30,
                ).json()
                st = rs.get("status", "FINISHED")
                if st == "FINISHED":
                    break
                if st in ("ERROR", "EXPIRED"):
                    return {"status": "failed", "post_id": "", "photo_id": "", "permalink": "", "message": f"Threads 處理失敗: {rs.get('error_message', st)}"}

            r2 = requests.post(
                f"https://graph.threads.net/v1.0/{th_id}/threads_publish",
                data={"creation_id": cid, "access_token": token},
                timeout=60,
            )
            d2 = r2.json()
            if r2.status_code == 200 and "id" in d2:
                tid = str(d2["id"])
                permalink = "https://www.threads.net/"
                try:
                    rp = requests.get(
                        f"https://graph.threads.net/v1.0/{tid}",
                        params={"fields": "permalink", "access_token": token},
                        timeout=15,
                    ).json()
                    if rp.get("permalink"):
                        permalink = rp["permalink"]
                except Exception:
                    pass
                self.log(f"[Threads] 主串文發佈成功！ID: {tid}")

                # 自動搶一樓補上「算式對照圖卡 ＋ 試算機直達連結」（演算法最愛的雙層脆文！）
                if first_reply_text.strip():
                    time.sleep(3)
                    self._publish_threads_first_reply(th_id, token, tid, first_reply_text.strip(), first_reply_image_url)

                return {
                    "status": "published",
                    "post_id": tid,
                    "photo_id": "",
                    "permalink": permalink,
                    "message": f"發佈成功 (ID: {tid})",
                }
            err = d2.get("error", {}).get("message", r2.text)
            self.log(f"[Threads] 發佈失敗: {err}")
            return {"status": "failed", "post_id": "", "photo_id": "", "permalink": "", "message": err}
        except Exception as e:
            self.log(f"[Threads] 錯誤: {e}")
            return {"status": "failed", "post_id": "", "photo_id": "", "permalink": "", "message": str(e)}

    def _publish_threads_first_reply(
        self, th_id: str, token: str, parent_tid: str, reply_text: str, reply_img_url: Optional[str]
    ) -> None:
        attempts = []
        if reply_img_url:
            attempts.append({"media_type": "IMAGE", "image_url": reply_img_url, "text": reply_text[:500], "reply_to_id": parent_tid, "access_token": token})
        attempts.append({"media_type": "TEXT", "text": reply_text[:500], "reply_to_id": parent_tid, "access_token": token})

        for pay in attempts:
            try:
                rr1 = requests.post(f"https://graph.threads.net/v1.0/{th_id}/threads", data=pay, timeout=45)
                dd1 = rr1.json()
                if rr1.status_code != 200 or "id" not in dd1:
                    continue
                rcid = dd1["id"]
                w_sec = 4 if pay["media_type"] == "IMAGE" else 2
                for _ in range(10):
                    time.sleep(w_sec)
                    rs = requests.get(
                        f"https://graph.threads.net/v1.0/{rcid}",
                        params={"fields": "status", "access_token": token},
                        timeout=25,
                    ).json()
                    if rs.get("status", "FINISHED") == "FINISHED":
                        break
                    if rs.get("status") in ("ERROR", "EXPIRED"):
                        rcid = ""
                        break
                if not rcid:
                    continue
                rr2 = requests.post(
                    f"https://graph.threads.net/v1.0/{th_id}/threads_publish",
                    data={"creation_id": rcid, "access_token": token},
                    timeout=45,
                ).json()
                if "id" in rr2:
                    self.log(f"[Threads] 已自動搶一樓補上試算連結{'與對照圖卡' if pay['media_type'] == 'IMAGE' else ''}！(ID: {rr2['id']})")
                    return
            except Exception:
                continue
        self.log("[Threads] 一樓補充回覆略過（主串文已正常發出）。")

    # ---------- 貼文刪除與隱藏 API ----------
    def delete_facebook_post(self, post_id: str, photo_id: str = "") -> Tuple[bool, str]:
        token = self.cfg.get("fb_page_access_token", "").strip()
        if not token:
            return False, "尚未設定 Facebook Page Access Token"
        targets = [t for t in (post_id, photo_id) if t]
        if not targets:
            return False, "紀錄中缺少 Facebook 貼文 ID"
        last_err = ""
        for tid in targets:
            try:
                r = requests.delete(
                    f"https://graph.facebook.com/{self.api_ver}/{tid}",
                    params={"access_token": token},
                    timeout=30,
                )
                d = r.json()
                if r.status_code == 200 and d.get("success") is True:
                    return True, f"已透過 API 成功刪除 Facebook 貼文 (ID: {tid})"
                last_err = d.get("error", {}).get("message", r.text)
            except Exception as e:
                last_err = str(e)
        return False, f"Facebook 刪文失敗：{last_err}"

    def set_facebook_post_hidden(self, post_id: str, hide: bool = True) -> Tuple[bool, str]:
        token = self.cfg.get("fb_page_access_token", "").strip()
        if not token or not post_id:
            return False, "缺少 Facebook Page Token 或貼文 ID"
        action_name = "隱藏" if hide else "恢復顯示"
        for params in ({"is_hidden": "true" if hide else "false"}, {"is_published": "false" if hide else "true"}):
            try:
                payload = {**params, "access_token": token}
                r = requests.post(f"https://graph.facebook.com/{self.api_ver}/{post_id}", data=payload, timeout=30)
                d = r.json()
                if r.status_code == 200 and (d.get("success") is True or "id" in d):
                    return True, f"已成功{action_name} Facebook 貼文！"
            except Exception:
                pass
        return False, f"Facebook {action_name}失敗（部分純圖片貼文僅支援直接刪除或開啟原文手動隱藏）"

    def delete_threads_post(self, threads_post_id: str) -> Tuple[bool, str]:
        token = self.cfg.get("threads_access_token", "").strip()
        if not token or not threads_post_id:
            return False, "缺少 Threads Token 或貼文 ID"
        try:
            r = requests.delete(
                f"https://graph.threads.net/v1.0/{threads_post_id}",
                params={"access_token": token},
                timeout=30,
            )
            d = r.json()
            if r.status_code == 200 and (d.get("success") is True or d.get("deleted_id")):
                return True, f"已透過 API 成功刪除 Threads 串文 (ID: {threads_post_id})"
            err = d.get("error", {}).get("message", r.text)
            return False, f"Threads 刪文失敗：{err}"
        except Exception as e:
            return False, f"Threads 刪文例外錯誤：{e}"

    # ---------- 三平台留言同步讀取、公開回覆、官方私訊導流 (Private Replies) 與自動巡檢 ----------
    def fetch_all_comments(self, limit_posts: int = 8) -> List[Dict[str, Any]]:
        """一次抓取 FB 粉專、IG 商業帳號與 Threads 近期貼文底下所有讀者留言！"""
        all_comments: List[Dict[str, Any]] = []
        local_replied_ids = load_replied_comment_ids()

        # 1. Facebook 粉專留言
        fb_id = self.cfg.get("fb_page_id", "").strip()
        fb_tk = self.cfg.get("fb_page_access_token", "").strip()
        if fb_id and fb_tk:
            try:
                rfb = requests.get(
                    f"https://graph.facebook.com/{self.api_ver}/{fb_id}/published_posts",
                    params={
                        "fields": "id,message,created_time,permalink_url,comments.limit(30){id,message,from,created_time,comments.limit(10){id,message,from,created_time}}",
                        "limit": limit_posts,
                        "access_token": fb_tk,
                    },
                    timeout=20,
                )
                if rfb.status_code == 200:
                    for post in rfb.json().get("data", []):
                        post_msg = (post.get("message") or "（圖片貼文）").replace("\n", " ")[:45]
                        plink = post.get("permalink_url") or f"https://www.facebook.com/{post.get('id', '')}"
                        for c in post.get("comments", {}).get("data", []):
                            from_obj = c.get("from") or {}
                            author_id = str(from_obj.get("id") or "")
                            if author_id == fb_id:
                                continue
                            cid_s = str(c["id"])
                            author_name = from_obj.get("name") or "FB 讀者"
                            sub_replies = c.get("comments", {}).get("data", [])
                            replied = (cid_s in local_replied_ids) or any(
                                str((sr.get("from") or {}).get("id", "")) == fb_id for sr in sub_replies
                            )
                            reply_texts = [sr.get("message", "") for sr in sub_replies]
                            all_comments.append({
                                "platform": "fb",
                                "platform_label": "Facebook",
                                "comment_id": cid_s,
                                "post_id": str(post["id"]),
                                "post_excerpt": post_msg,
                                "permalink": plink,
                                "author": author_name,
                                "text": c.get("message", ""),
                                "timestamp": (c.get("created_time") or "")[:16].replace("T", " "),
                                "replied": replied,
                                "existing_replies": reply_texts,
                            })
            except Exception as e:
                self.log(f"[留言讀取] Facebook 略過: {e}")

        # 2. Instagram 貼文留言
        ig_id = self.cfg.get("ig_user_id", "").strip()
        ig_tk = (self.cfg.get("ig_access_token") or fb_tk).strip()
        if ig_id and ig_tk:
            try:
                me_ig = requests.get(
                    f"https://graph.facebook.com/{self.api_ver}/{ig_id}",
                    params={"fields": "username", "access_token": ig_tk},
                    timeout=12,
                ).json()
                my_ig_user = (me_ig.get("username") or "").lower()

                rig = requests.get(
                    f"https://graph.facebook.com/{self.api_ver}/{ig_id}/media",
                    params={
                        "fields": "id,caption,timestamp,permalink,comments.limit(30){id,text,username,timestamp,replies{id,text,username,timestamp}}",
                        "limit": limit_posts,
                        "access_token": ig_tk,
                    },
                    timeout=20,
                )
                if rig.status_code == 200:
                    for media in rig.json().get("data", []):
                        cap = (media.get("caption") or "（IG 圖卡）").replace("\n", " ")[:45]
                        plink = media.get("permalink") or "https://www.instagram.com/"
                        for c in media.get("comments", {}).get("data", []):
                            uname = c.get("username") or "IG 讀者"
                            if my_ig_user and uname.lower() == my_ig_user:
                                continue
                            cid_s = str(c["id"])
                            sub_reps = c.get("replies", {}).get("data", [])
                            replied = (cid_s in local_replied_ids) or (
                                any((sr.get("username") or "").lower() == my_ig_user for sr in sub_reps)
                                if my_ig_user
                                else bool(sub_reps)
                            )
                            reply_texts = [f"@{sr.get('username', '')}: {sr.get('text', '')}" for sr in sub_reps]
                            all_comments.append({
                                "platform": "ig",
                                "platform_label": "Instagram",
                                "comment_id": cid_s,
                                "post_id": str(media["id"]),
                                "post_excerpt": cap,
                                "permalink": plink,
                                "author": f"@{uname}",
                                "text": c.get("text", ""),
                                "timestamp": (c.get("timestamp") or "")[:16].replace("T", " "),
                                "replied": replied,
                                "existing_replies": reply_texts,
                            })
            except Exception as e:
                self.log(f"[留言讀取] Instagram 略過: {e}")

        # 3. Threads 串文回覆
        th_id = self.cfg.get("threads_user_id", "").strip()
        th_tk = self.cfg.get("threads_access_token", "").strip()
        if th_id and th_tk:
            try:
                me_th = requests.get(
                    f"https://graph.threads.net/v1.0/{th_id}",
                    params={"fields": "username", "access_token": th_tk},
                    timeout=12,
                ).json()
                my_th_user = (me_th.get("username") or "").lower()

                rth = requests.get(
                    f"https://graph.threads.net/v1.0/{th_id}/threads",
                    params={"fields": "id,text,timestamp,permalink,has_replies", "limit": limit_posts, "access_token": th_tk},
                    timeout=20,
                )
                if rth.status_code == 200:
                    for tpost in rth.json().get("data", []):
                        if not tpost.get("has_replies"):
                            continue
                        tid = str(tpost["id"])
                        texcerpt = (tpost.get("text") or "（Threads 串文）").replace("\n", " ")[:45]
                        plink = tpost.get("permalink") or "https://www.threads.net/"
                        rconv = requests.get(
                            f"https://graph.threads.net/v1.0/{tid}/conversation",
                            params={"fields": "id,text,username,timestamp,replied_to", "access_token": th_tk},
                            timeout=15,
                        )
                        if rconv.status_code == 200:
                            conv_items = rconv.json().get("data", [])
                            my_reply_targets = {
                                str((ci.get("replied_to") or {}).get("id", ""))
                                for ci in conv_items
                                if my_th_user and (ci.get("username") or "").lower() == my_th_user
                            }
                            for ci in conv_items:
                                c_uname = ci.get("username") or "脆友"
                                if my_th_user and c_uname.lower() == my_th_user:
                                    continue
                                cid = str(ci["id"])
                                all_comments.append({
                                    "platform": "threads",
                                    "platform_label": "Threads",
                                    "comment_id": cid,
                                    "post_id": tid,
                                    "post_excerpt": texcerpt,
                                    "permalink": plink,
                                    "author": f"@{c_uname}",
                                    "text": ci.get("text", ""),
                                    "timestamp": (ci.get("timestamp") or "")[:16].replace("T", " "),
                                    "replied": (cid in local_replied_ids) or (cid in my_reply_targets),
                                    "existing_replies": [],
                                })
            except Exception as e:
                self.log(f"[留言讀取] Threads 略過: {e}")

        unreplied = [c for c in all_comments if not c["replied"]]
        replied_list = [c for c in all_comments if c["replied"]]
        unreplied.sort(key=lambda x: x["timestamp"], reverse=True)
        replied_list.sort(key=lambda x: x["timestamp"], reverse=True)
        return unreplied + replied_list

    def send_private_reply(self, platform: str, comment_id: str, dm_message: str) -> Tuple[bool, str]:
        """嘗試透過 Meta 官方 Private Replies API 直接私訊留言讀者（需 Token 具訊息權限，無權限時優雅回退）。"""
        if platform not in ("ig", "fb"):
            return False, "該平台不支援留言私訊 API"
        token = (
            (self.cfg.get("ig_access_token") or self.cfg.get("fb_page_access_token") or "").strip()
            if platform == "ig"
            else self.cfg.get("fb_page_access_token", "").strip()
        )
        if not token:
            return False, "缺少 Access Token"
        try:
            r = requests.post(
                f"https://graph.facebook.com/{self.api_ver}/{comment_id}/private_replies",
                data={"message": dm_message.strip(), "access_token": token},
                timeout=25,
            )
            d = r.json()
            if r.status_code == 200 and ("id" in d or "recipient_id" in d):
                return True, f"已成功發送官方私訊 (ID: {d.get('id', 'OK')})"
            return False, d.get("error", {}).get("message", r.text[:100])
        except Exception as e:
            return False, str(e)

    def reply_to_comment(self, platform: str, comment_id: str, message: str) -> Tuple[bool, str]:
        """直接透過官方 API 回覆 FB / IG / Threads 讀者留言！"""
        msg = message.strip()
        if not msg:
            return False, "回覆內容不可為空白"

        if platform == "fb":
            token = self.cfg.get("fb_page_access_token", "").strip()
            if not token:
                return False, "尚未設定 Facebook Page Access Token"
            r = requests.post(
                f"https://graph.facebook.com/{self.api_ver}/{comment_id}/comments",
                data={"message": msg, "access_token": token},
                timeout=30,
            )
            d = r.json()
            if r.status_code == 200 and "id" in d:
                mark_comment_id_replied(comment_id)
                return True, f"Facebook 留言回覆成功！(ID: {d['id']})"
            return False, f"FB 回覆失敗：{d.get('error', {}).get('message', r.text)}"

        if platform == "ig":
            token = (self.cfg.get("ig_access_token") or self.cfg.get("fb_page_access_token") or "").strip()
            if not token:
                return False, "尚未設定 Instagram Access Token"
            r = requests.post(
                f"https://graph.facebook.com/{self.api_ver}/{comment_id}/replies",
                data={"message": msg, "access_token": token},
                timeout=30,
            )
            d = r.json()
            if r.status_code == 200 and "id" in d:
                mark_comment_id_replied(comment_id)
                return True, f"Instagram 留言回覆成功！(ID: {d['id']})"
            return False, f"IG 回覆失敗：{d.get('error', {}).get('message', r.text)}"

        if platform == "threads":
            th_id = self.cfg.get("threads_user_id", "").strip()
            token = self.cfg.get("threads_access_token", "").strip()
            if not th_id or not token:
                return False, "尚未設定 Threads User ID 或 Token"
            r1 = requests.post(
                f"https://graph.threads.net/v1.0/{th_id}/threads",
                data={"media_type": "TEXT", "text": msg[:500], "reply_to_id": comment_id, "access_token": token},
                timeout=30,
            )
            d1 = r1.json()
            if r1.status_code != 200 or "id" not in d1:
                return False, f"Threads 建立回覆失敗：{d1.get('error', {}).get('message', r1.text)}"
            time.sleep(2)
            r2 = requests.post(
                f"https://graph.threads.net/v1.0/{th_id}/threads_publish",
                data={"creation_id": d1["id"], "access_token": token},
                timeout=30,
            )
            d2 = r2.json()
            if r2.status_code == 200 and "id" in d2:
                mark_comment_id_replied(comment_id)
                return True, f"Threads 串文回覆成功！(ID: {d2['id']})"
            return False, f"Threads 發佈回覆失敗：{d2.get('error', {}).get('message', r2.text)}"

        return False, f"不支援的平台類型：{platform}"

    def patrol_and_auto_reply_keywords(self) -> int:
        """自動巡檢三平台未回覆留言，若命中【連結/活動/抽獎/薪水/補助/育兒/房貸/活存】自動私訊本篇官方活動網址＋公開回覆！"""
        comments = self.fetch_all_comments(limit_posts=8)
        unreplied = [c for c in comments if not c["replied"]]
        if not unreplied:
            return 0

        portal = self.cfg.get("website_url", OFFICIAL_PORTAL_URL).strip() or OFFICIAL_PORTAL_URL
        handle = normalize_social_handle(self.cfg.get("social_handle", DEFAULT_SOCIAL_HANDLE))
        handled_count = 0

        for c in unreplied:
            post_ev = lookup_post_event_link(c.get("post_id", ""), c.get("post_excerpt", ""))
            matched = match_keyword_deep_link(c.get("text", ""), portal, post_event=post_ev)
            if not matched:
                continue
            tool_name, deep_link, dm_msg = matched
            plat = c["platform"]
            cid = c["comment_id"]

            dm_ok = False
            if plat in ("ig", "fb"):
                dm_ok, _ = self.send_private_reply(plat, cid, dm_msg)

            if dm_ok:
                pub_msg = f"嗨 {c['author']}！阿算已經把【{tool_name}】直達連結私訊傳到你信箱囉 🔗✨ 沒看到訊息夾的話也可以點主頁 {handle} 傳送門！"
            elif plat == "ig":
                pub_msg = f"嗨 {c['author']}！【{tool_name}】直達網址幫你放這：{deep_link} 🔗（若無法點擊可長按複製，或點阿算主頁 {handle} 連結！）"
            else:
                pub_msg = f"嗨 {c['author']}！你要的【{tool_name}】直達連結在這邊，直接點不用自己搜尋 👇\n{deep_link}"

            ok, detail = self.reply_to_comment(plat, cid, pub_msg)
            if ok:
                handled_count += 1
                self.log(f"[關鍵字自動秒回] 已回覆 {c['platform_label']} 讀者 {c['author']}（直達：{tool_name}｜私訊：{'成功' if dm_ok else '公開附上網址'}）")
            else:
                self.log(f"[自動秒回略過] {detail}")
            time.sleep(1.5)

        return handled_count

    def test_all_connections(self) -> str:
        lines = []
        g_key = self.cfg.get("gemini_api_key", "").strip()
        if g_key:
            try:
                r = requests.get(f"https://generativelanguage.googleapis.com/v1beta/models?key={g_key}", timeout=15)
                if r.status_code == 200:
                    mode_txt = "免費模式 ($0)" if self.cfg.get("billing_mode") == "free" else "付費模式"
                    lines.append(f"[OK] Gemini AI：金鑰有效（{mode_txt}｜主模型 {self.cfg.get('gemini_model')}）")
                else:
                    lines.append(f"[失敗] Gemini AI：{r.json().get('error', {}).get('message', r.status_code)}")
            except Exception as e:
                lines.append(f"[失敗] Gemini AI：連線錯誤 ({e})")
        else:
            lines.append("[未設定] Gemini AI：尚未填入 API Key")

        fb_id = self.cfg.get("fb_page_id", "").strip()
        fb_tk = self.cfg.get("fb_page_access_token", "").strip()
        if fb_id and fb_tk:
            try:
                r = requests.get(f"https://graph.facebook.com/{self.api_ver}/{fb_id}", params={"fields": "name,id", "access_token": fb_tk}, timeout=15).json()
                lines.append(f"[OK] Facebook：{r['name']} (ID: {r['id']})" if "name" in r else f"[失敗] Facebook：{r.get('error', {}).get('message', r)}")
            except Exception as e:
                lines.append(f"[失敗] Facebook：{e}")
        else:
            lines.append("[未設定] Facebook：尚未設定")

        ig_id = self.cfg.get("ig_user_id", "").strip()
        ig_tk = (self.cfg.get("ig_access_token") or fb_tk).strip()
        if ig_id and ig_tk:
            try:
                r = requests.get(f"https://graph.facebook.com/{self.api_ver}/{ig_id}", params={"fields": "username,id", "access_token": ig_tk}, timeout=15).json()
                lines.append(f"[OK] Instagram：@{r.get('username', r['id'])}" if "id" in r else f"[失敗] Instagram：{r.get('error', {}).get('message', r)}")
            except Exception as e:
                lines.append(f"[失敗] Instagram：{e}")
        else:
            lines.append("[未設定] Instagram：尚未設定")

        th_id = self.cfg.get("threads_user_id", "").strip()
        th_tk = self.cfg.get("threads_access_token", "").strip()
        if th_id and th_tk:
            try:
                r = requests.get(f"https://graph.threads.net/v1.0/{th_id}", params={"fields": "id,username", "access_token": th_tk}, timeout=15).json()
                lines.append(f"[OK] Threads：@{r.get('username', r['id'])}" if "id" in r else f"[失敗] Threads：{r.get('error', {}).get('message', r)}")
            except Exception as e:
                lines.append(f"[失敗] Threads：{e}")
        else:
            lines.append("[未設定] Threads：尚未設定")

        lines.append("[OK] ImgBB 圖床：已填入 API Key" if self.cfg.get("imgbb_api_key", "").strip() else "[未設定] ImgBB 圖床：未設定")
        return "\n".join(lines)


def smart_parse_manual_text(raw_text: str) -> Dict[str, str]:
    out = {"fb": "", "ig": "", "threads": ""}
    pats = [
        ("fb", r"(?:^|\n)\s*(?:#{1,4}\s*|[【\[])?\s*(?:Facebook|FB)(?:\s*貼文|\s*文案)?\s*[】\]：:]*\s*\n"),
        ("ig", r"(?:^|\n)\s*(?:#{1,4}\s*|[【\[])?\s*(?:Instagram|IG)(?:\s*貼文|\s*文案)?\s*[】\]：:]*\s*\n"),
        ("threads", r"(?:^|\n)\s*(?:#{1,4}\s*|[【\[])?\s*(?:Threads|Thread|脆)(?:\s*貼文|\s*串文|\s*文案)?\s*[】\]：:]*\s*\n"),
    ]
    found = []
    for k, p in pats:
        m = re.search(p, raw_text, flags=re.IGNORECASE)
        if m:
            found.append((m.start(), m.end(), k))
    found.sort(key=lambda x: x[0])
    for i, (_, end, k) in enumerate(found):
        nxt = found[i + 1][0] if i + 1 < len(found) else len(raw_text)
        chunk = raw_text[end:nxt].strip()
        cut = re.search(r"\n\s*(?:#{1,4}\s*|\*\*|[【\[])\s*(?:圖片|視覺|美編|配圖)", chunk, flags=re.IGNORECASE)
        if cut:
            chunk = chunk[:cut.start()].strip()
        out[k] = chunk
    return out

# ==============================================================================
# 模組 5：整合七大分頁工作台（生成發文＋熱搜榜＋留言自動秒回＋三平台門面中心＋備份管理＋排程＋設定）
# ==============================================================================
class SuanSuanAutoStudio:
    def __init__(self):
        self.cfg = load_config()
        self.current_slide_paths: List[str] = []
        self.current_slide_idx: int = 0
        self.current_image_path: str = ""
        self.current_topic: str = ""
        self.current_event_url: str = ""
        self.current_event_label: str = ""
        self.pending_trend_item: Optional[Dict[str, str]] = None
        self.current_fb_first_comment: str = ""
        self.current_th_first_reply: str = ""
        self.current_meta: Dict[str, Any] = {}
        self.current_card_data: Dict[str, Any] = {}
        self.current_carousel_data: Dict[str, Any] = {}
        self.preview_img_ref = None
        self.hist_img_ref = None
        self.modal_img_ref = None
        self.history_cache: List[Dict[str, Any]] = []
        self.trends_cache: List[Dict[str, Any]] = []
        self.comments_cache: List[Dict[str, Any]] = []
        self.filtered_comments: List[Dict[str, Any]] = []
        self.selected_record_id: Optional[str] = None
        self.selected_comment: Optional[Dict[str, Any]] = None
        self.is_busy = False
        self.last_triggered = set()
        self.last_patrol_ts: float = 0.0
        self.stop_event = threading.Event()

        if USE_CTK:
            ctk.set_appearance_mode("dark")
            ctk.set_default_color_theme("green")
            self.root = ctk.CTk()
            empty_pil = Image.new("RGBA", (2, 2), (0, 0, 0, 0))
            self._empty_ctk_img = ctk.CTkImage(light_image=empty_pil, dark_image=empty_pil, size=(2, 2))
        else:
            self.root = tk.Tk()
            self._empty_ctk_img = None

        self.root.title("算算日子｜全自動爆款內容・活動直達連結自動抓取・4頁輪播美編・三平台導流一體機 v4.1")
        self.root.geometry("1360x960")
        self.root.minsize(1140, 820)
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

        self._build_ui()
        self._sync_model_dropdowns()
        self._refresh_cost_dashboard()
        self._refresh_history()
        self._start_scheduler_loop()

    def _build_ui(self):
        if USE_CTK:
            self.tabs = ctk.CTkTabview(self.root)
            self.tabs.pack(fill="both", expand=True, padx=10, pady=6)
            self.tab_main = self.tabs.add("✨ 生成與同步發文")
            self.tab_trends = self.tabs.add("🔥 流量熱搜排行")
            self.tab_comments = self.tabs.add("💬 留言與自動秒回")
            self.tab_profile = self.tabs.add("🎨 三平台門面中心")
            self.tab_hist = self.tabs.add("🗂️ 貼文備份與刪文")
            self.tab_sched = self.tabs.add("⏰ 自動排程設定")
            self.tab_cfg = self.tabs.add("⚙️ 帳號與模型設定")
        else:
            from tkinter import ttk
            self.tabs = ttk.Notebook(self.root)
            self.tabs.pack(fill="both", expand=True, padx=8, pady=8)
            self.tab_main = tk.Frame(self.tabs)
            self.tab_trends = tk.Frame(self.tabs)
            self.tab_comments = tk.Frame(self.tabs)
            self.tab_profile = tk.Frame(self.tabs)
            self.tab_hist = tk.Frame(self.tabs)
            self.tab_sched = tk.Frame(self.tabs)
            self.tab_cfg = tk.Frame(self.tabs)
            self.tabs.add(self.tab_main, text="✨ 生成與同步發文")
            self.tabs.add(self.tab_trends, text="🔥 流量熱搜排行")
            self.tabs.add(self.tab_comments, text="💬 留言與自動秒回")
            self.tabs.add(self.tab_profile, text="🎨 三平台門面中心")
            self.tabs.add(self.tab_hist, text="🗂️ 貼文備份管理")
            self.tabs.add(self.tab_sched, text="⏰ 自動排程")
            self.tabs.add(self.tab_cfg, text="⚙️ 帳號設定")

        self._build_main_tab()
        self._build_trends_tab()
        self._build_comments_tab()
        self._build_profile_kit_tab()
        self._build_history_manager_tab()
        self._build_schedule_tab()
        self._build_config_tab()

    # ---------- Tab 1: ✨ 生成與同步發文 ----------
    def _build_main_tab(self):
        p = self.tab_main

        cost_bar = ctk.CTkFrame(p, fg_color="#172A24", border_width=1, border_color="#2E5A49") if USE_CTK else tk.Frame(p, bg="#172A24")
        cost_bar.pack(fill="x", padx=8, pady=(2, 5))

        top_row = ctk.CTkFrame(cost_bar, fg_color="transparent") if USE_CTK else tk.Frame(cost_bar)
        top_row.pack(fill="x", padx=10, pady=(5, 2))

        self.var_billing_mode = tk.StringVar(value=self.cfg.get("billing_mode", "free"))
        (ctk.CTkLabel(top_row, text="計費模式：", font=("Microsoft JhengHei", 12, "bold"), text_color="#F4B942") if USE_CTK else tk.Label(top_row, text="計費模式：")).pack(side="left")
        (ctk.CTkRadioButton(top_row, text="免費模式 ($0)", variable=self.var_billing_mode, value="free", command=self._on_billing_mode_changed) if USE_CTK else tk.Radiobutton(top_row, text="免費模式 ($0)", variable=self.var_billing_mode, value="free", command=self._on_billing_mode_changed)).pack(side="left", padx=(6, 10))
        (ctk.CTkRadioButton(top_row, text="付費模式 (全模型)", variable=self.var_billing_mode, value="paid", command=self._on_billing_mode_changed) if USE_CTK else tk.Radiobutton(top_row, text="付費模式", variable=self.var_billing_mode, value="paid", command=self._on_billing_mode_changed)).pack(side="left", padx=(0, 10))

        (ctk.CTkLabel(top_row, text="寫作模型：", font=("Microsoft JhengHei", 12, "bold")) if USE_CTK else tk.Label(top_row, text="寫作模型：")).pack(side="left")
        self.var_model_label = tk.StringVar(value="")
        if USE_CTK:
            self.cmb_model_main = ctk.CTkOptionMenu(
                top_row,
                variable=self.var_model_label,
                values=[m["label"] for m in MODEL_CATALOG],
                width=330,
                command=self._on_model_selected,
            )
            self.cmb_model_main.pack(side="left", padx=(4, 10))
        else:
            from tkinter import ttk
            self.cmb_model_main = ttk.Combobox(top_row, textvariable=self.var_model_label, values=[m["label"] for m in MODEL_CATALOG], width=36, state="readonly")
            self.cmb_model_main.pack(side="left", padx=(4, 10))

        self.var_search_grounding = tk.BooleanVar(value=bool(self.cfg.get("enable_search_grounding", True)))
        (ctk.CTkCheckBox(top_row, text="聯網查證真實數據 (防空洞)", variable=self.var_search_grounding, command=self._quick_save_ai_prefs) if USE_CTK else tk.Checkbutton(top_row, text="聯網查證數據", variable=self.var_search_grounding, command=self._quick_save_ai_prefs)).pack(side="left", padx=(0, 10))

        self.var_auto_fallback = tk.BooleanVar(value=bool(self.cfg.get("auto_fallback", True)))
        (ctk.CTkCheckBox(top_row, text="忙線自動切備援", variable=self.var_auto_fallback, command=self._quick_save_ai_prefs) if USE_CTK else tk.Checkbutton(top_row, text="忙線自動切換", variable=self.var_auto_fallback, command=self._quick_save_ai_prefs)).pack(side="left")

        bot_row = ctk.CTkFrame(cost_bar, fg_color="transparent") if USE_CTK else tk.Frame(cost_bar)
        bot_row.pack(fill="x", padx=10, pady=(2, 5))
        self.lbl_cost_info = ctk.CTkLabel(bot_row, text="費用統計載入中...", font=("Microsoft JhengHei", 12, "bold"), text_color="#A7F3D0") if USE_CTK else tk.Label(bot_row, text="費用統計載入中...")
        self.lbl_cost_info.pack(side="left")

        (ctk.CTkButton(bot_row, text="官方帳單核對", width=100, height=25, fg_color="#374151", command=lambda: webbrowser.open("https://aistudio.google.com/spend")) if USE_CTK else tk.Button(bot_row, text="官方帳單核對", command=lambda: webbrowser.open("https://aistudio.google.com/spend"))).pack(side="right", padx=(6, 0))
        (ctk.CTkButton(bot_row, text="實測目前模型", width=100, height=25, fg_color="#0F766E", command=self._test_gemini_generation) if USE_CTK else tk.Button(bot_row, text="實測目前模型", command=self._test_gemini_generation)).pack(side="right")

        # 任務控制台＋右側 4 頁輪播切換預覽區
        ctrl = ctk.CTkFrame(p) if USE_CTK else tk.Frame(p)
        ctrl.pack(fill="x", padx=8, pady=(0, 5))

        left = ctk.CTkFrame(ctrl, fg_color="transparent") if USE_CTK else tk.Frame(ctrl)
        left.pack(side="left", fill="both", expand=True, padx=10, pady=6)

        # Row 1: 面相 ＋ 爆款鉤子
        r1 = ctk.CTkFrame(left, fg_color="transparent") if USE_CTK else tk.Frame(left)
        r1.pack(fill="x", pady=(0, 5))

        (ctk.CTkLabel(r1, text="內容面相：", font=("Microsoft JhengHei", 12, "bold"), text_color="#FCD34D") if USE_CTK else tk.Label(r1, text="內容面相：")).pack(side="left")
        saved_asp = self.cfg.get("preferred_aspect", "auto_mix")
        default_asp_lbl = ASPECT_BY_ID.get(saved_asp, CONTENT_ASPECTS[0])["label"]
        self.var_aspect_label = tk.StringVar(value=default_asp_lbl)
        if USE_CTK:
            self.cmb_aspect = ctk.CTkOptionMenu(r1, variable=self.var_aspect_label, values=[a["label"] for a in CONTENT_ASPECTS], width=355, command=self._on_aspect_changed)
            self.cmb_aspect.pack(side="left", padx=(4, 10))
        else:
            from tkinter import ttk
            self.cmb_aspect = ttk.Combobox(r1, textvariable=self.var_aspect_label, values=[a["label"] for a in CONTENT_ASPECTS], width=38, state="readonly")
            self.cmb_aspect.pack(side="left", padx=(4, 10))

        (ctk.CTkLabel(r1, text="爆款鉤子：", font=("Microsoft JhengHei", 12, "bold"), text_color="#FCA5A5") if USE_CTK else tk.Label(r1, text="爆款鉤子：")).pack(side="left")
        saved_hook = self.cfg.get("preferred_hook", "auto")
        self.var_hook_label = tk.StringVar(value=HOOK_ID_TO_LABEL.get(saved_hook, HOOK_ARCHETYPES[0]["label"]))
        if USE_CTK:
            self.cmb_hook = ctk.CTkOptionMenu(r1, variable=self.var_hook_label, values=[h["label"] for h in HOOK_ARCHETYPES], width=335, command=self._quick_save_ai_prefs)
            self.cmb_hook.pack(side="left", padx=(4, 4))
        else:
            from tkinter import ttk
            self.cmb_hook = ttk.Combobox(r1, textvariable=self.var_hook_label, values=[h["label"] for h in HOOK_ARCHETYPES], width=36, state="readonly")
            self.cmb_hook.pack(side="left", padx=(4, 4))

        # Row 1B: 可愛插圖 ＋ 品牌色系 ＋ 4頁輪播/演算法導流開關
        r1b = ctk.CTkFrame(left, fg_color="transparent") if USE_CTK else tk.Frame(left)
        r1b.pack(fill="x", pady=(0, 5))

        (ctk.CTkLabel(r1b, text="插圖角色：", font=("Microsoft JhengHei", 12, "bold")) if USE_CTK else tk.Label(r1b, text="插圖角色：")).pack(side="left")
        saved_mascot = self.cfg.get("preferred_mascot", "auto")
        self.var_mascot_label = tk.StringVar(value=MASCOT_ID_TO_LABEL.get(saved_mascot, MASCOT_STYLES[0]["label"]))
        if USE_CTK:
            self.cmb_mascot = ctk.CTkOptionMenu(r1b, variable=self.var_mascot_label, values=[m["label"] for m in MASCOT_STYLES], width=240, command=self._quick_save_ai_prefs)
            self.cmb_mascot.pack(side="left", padx=(4, 10))
        else:
            from tkinter import ttk
            self.cmb_mascot = ttk.Combobox(r1b, textvariable=self.var_mascot_label, values=[m["label"] for m in MASCOT_STYLES], width=24, state="readonly")
            self.cmb_mascot.pack(side="left", padx=(4, 10))

        (ctk.CTkLabel(r1b, text="圖卡色系：", font=("Microsoft JhengHei", 12, "bold")) if USE_CTK else tk.Label(r1b, text="圖卡色系：")).pack(side="left")
        saved_theme = self.cfg.get("preferred_theme", "auto")
        self.var_theme_label = tk.StringVar(value=THEME_ID_TO_LABEL.get(saved_theme, THEME_OPTIONS[0]["label"]))
        if USE_CTK:
            self.cmb_theme = ctk.CTkOptionMenu(r1b, variable=self.var_theme_label, values=[t["label"] for t in THEME_OPTIONS], width=235, command=self._quick_save_ai_prefs)
            self.cmb_theme.pack(side="left", padx=(4, 10))
        else:
            from tkinter import ttk
            self.cmb_theme = ttk.Combobox(r1b, textvariable=self.var_theme_label, values=[t["label"] for t in THEME_OPTIONS], width=24, state="readonly")
            self.cmb_theme.pack(side="left", padx=(4, 10))

        self.var_carousel_mode = tk.BooleanVar(value=bool(self.cfg.get("carousel_mode", True)))
        (ctk.CTkCheckBox(r1b, text="4頁懶人包輪播 (IG/FB高收藏)", variable=self.var_carousel_mode, command=self._quick_save_ai_prefs) if USE_CTK else tk.Checkbutton(r1b, text="4頁輪播模式", variable=self.var_carousel_mode, command=self._quick_save_ai_prefs)).pack(side="left", padx=(2, 8))

        self.var_th_native = tk.BooleanVar(value=bool(self.cfg.get("threads_native_reply_mode", True)))
        (ctk.CTkCheckBox(r1b, text="脆主文純文字＋一樓補圖文連結", variable=self.var_th_native, command=self._quick_save_ai_prefs) if USE_CTK else tk.Checkbutton(r1b, text="脆一樓補連結", variable=self.var_th_native, command=self._quick_save_ai_prefs)).pack(side="left")

        # Row 2: 指定話題 ＋ 查熱榜 ＋ 載入置頂導覽範本
        r2 = ctk.CTkFrame(left, fg_color="transparent") if USE_CTK else tk.Frame(left)
        r2.pack(fill="x", pady=(0, 4))
        (ctk.CTkLabel(r2, text="指定話題：") if USE_CTK else tk.Label(r2, text="指定話題：")).pack(side="left")
        self.entry_custom_topic = (
            ctk.CTkEntry(r2, placeholder_text="留空自動依面相抓時事＋查證硬數據；或點右方『查流量排行』／『載入置頂導覽文』！")
            if USE_CTK
            else tk.Entry(r2)
        )
        self.entry_custom_topic.pack(side="left", fill="x", expand=True, padx=(6, 8))

        (
            ctk.CTkButton(r2, text="📌 載入置頂導覽範本", width=150, height=29, fg_color="#7C3AED", hover_color="#6D28D9", font=("Microsoft JhengHei", 12, "bold"), command=self._load_pinned_welcome_template)
            if USE_CTK
            else tk.Button(r2, text="📌 載入置頂導覽範本", command=self._load_pinned_welcome_template)
        ).pack(side="right", padx=(6, 0))

        (
            ctk.CTkButton(r2, text="🔥 查即時流量排行蹭熱點", width=176, height=29, fg_color="#DC2626", hover_color="#B91C1C", font=("Microsoft JhengHei", 12, "bold"), command=self._jump_to_trends_tab)
            if USE_CTK
            else tk.Button(r2, text="🔥 查即時流量排行", command=self._jump_to_trends_tab)
        ).pack(side="right")

        # Row 2B: 本篇官方活動／查詢直達網址（AI 自動聯網抓出並驗證，亦可手動貼上！）
        r2b = ctk.CTkFrame(left, fg_color="transparent") if USE_CTK else tk.Frame(left)
        r2b.pack(fill="x", pady=(0, 5))
        (ctk.CTkLabel(r2b, text="活動網址：", font=("Microsoft JhengHei", 12, "bold"), text_color="#6EE7B7") if USE_CTK else tk.Label(r2b, text="活動網址：")).pack(side="left")
        self.entry_event_url = (
            ctk.CTkEntry(r2b, placeholder_text="留空由 AI 自動聯網抓出本篇官方活動／中獎查詢網址並附進貼文；也可手動貼上指定連結！")
            if USE_CTK
            else tk.Entry(r2b)
        )
        self.entry_event_url.pack(side="left", fill="x", expand=True, padx=(6, 8))

        (
            ctk.CTkButton(r2b, text="清空", width=52, height=28, fg_color="#4B5563", command=self._clear_event_url)
            if USE_CTK
            else tk.Button(r2b, text="清空", command=self._clear_event_url)
        ).pack(side="right", padx=(4, 0))

        (
            ctk.CTkButton(r2b, text="🔄 套用網址至文案", width=136, height=28, fg_color="#0F766E", hover_color="#115E59", font=("Microsoft JhengHei", 12, "bold"), command=self._reapply_event_url_to_editors)
            if USE_CTK
            else tk.Button(r2b, text="🔄 套用網址至文案", command=self._reapply_event_url_to_editors)
        ).pack(side="right", padx=(4, 0))

        (
            ctk.CTkButton(r2b, text="🌐 開啟驗證", width=96, height=28, fg_color="#2563EB", command=self._test_open_event_url)
            if USE_CTK
            else tk.Button(r2b, text="🌐 開啟驗證", command=self._test_open_event_url)
        ).pack(side="right")

        # Row 3: 主生成按鈕
        r3 = ctk.CTkFrame(left, fg_color="transparent") if USE_CTK else tk.Frame(left)
        r3.pack(fill="x", pady=(0, 5))

        self.btn_gen_only = (
            ctk.CTkButton(r3, text="1. 查證數據＋抓活動網址＋畫 4 頁圖卡（先預覽）", height=38, fg_color="#1F6F54", hover_color="#144D3A", font=("Microsoft JhengHei", 13, "bold"), command=lambda: self._run_pipeline(auto_publish=False))
            if USE_CTK
            else tk.Button(r3, text="1. 查證數據＋抓活動網址＋畫圖", command=lambda: self._run_pipeline(auto_publish=False))
        )
        self.btn_gen_only.pack(side="left", padx=(0, 8))

        self.btn_all_in_one = (
            ctk.CTkButton(r3, text="🚀 全自動一條龍（生成附連結並發佈三平台＋搶一樓）", height=38, fg_color="#D97706", hover_color="#B45309", font=("Microsoft JhengHei", 13, "bold"), command=lambda: self._run_pipeline(auto_publish=True))
            if USE_CTK
            else tk.Button(r3, text="全自動一條龍發佈", command=lambda: self._run_pipeline(auto_publish=True))
        )
        self.btn_all_in_one.pack(side="left", padx=(0, 8))

        self.var_direct_link = tk.BooleanVar(value=bool(self.cfg.get("direct_link_in_post", True)))
        (ctk.CTkCheckBox(r3, text="FB/脆 主文直接附連結 (懶人免查)", variable=self.var_direct_link, command=self._quick_save_ai_prefs) if USE_CTK else tk.Checkbutton(r3, text="主文直接附連結", variable=self.var_direct_link, command=self._quick_save_ai_prefs)).pack(side="left", padx=(0, 8))

        self.var_fb_comment_link = tk.BooleanVar(value=bool(self.cfg.get("fb_link_in_first_comment", True)))
        (ctk.CTkCheckBox(r3, text="一樓雙重補連結", variable=self.var_fb_comment_link, command=self._quick_save_ai_prefs) if USE_CTK else tk.Checkbutton(r3, text="一樓補連結", variable=self.var_fb_comment_link, command=self._quick_save_ai_prefs)).pack(side="left", padx=(0, 8))

        self.var_auto_popup = tk.BooleanVar(value=bool(self.cfg.get("auto_popup_preview", True)))
        (ctk.CTkCheckBox(r3, text="自動彈大圖", variable=self.var_auto_popup, command=self._quick_save_ai_prefs) if USE_CTK else tk.Checkbutton(r3, text="自動彈大圖", variable=self.var_auto_popup, command=self._quick_save_ai_prefs)).pack(side="left")

        # Row 4: 圖卡微調與工具列
        r4 = ctk.CTkFrame(left, fg_color="transparent") if USE_CTK else tk.Frame(left)
        r4.pack(fill="x")
        (ctk.CTkButton(r4, text="放大預覽輪播圖卡", width=132, height=30, fg_color="#2563EB", command=lambda: self._open_image_lightbox(self.current_image_path)) if USE_CTK else tk.Button(r4, text="放大預覽大圖", command=lambda: self._open_image_lightbox(self.current_image_path))).pack(side="left", padx=(0, 6))
        (ctk.CTkButton(r4, text="微調圖卡文字／換插圖色系", width=176, height=30, fg_color="#0F766E", command=self._open_card_editor) if USE_CTK else tk.Button(r4, text="微調圖卡／換插圖", command=self._open_card_editor)).pack(side="left", padx=(0, 6))
        (ctk.CTkButton(r4, text="檢視／編輯一樓導流留言", width=164, height=30, fg_color="#7C3AED", command=self._open_first_comments_editor) if USE_CTK else tk.Button(r4, text="編輯一樓留言", command=self._open_first_comments_editor)).pack(side="left", padx=(0, 6))
        (ctk.CTkButton(r4, text="更換本機配圖", width=106, height=30, fg_color="#4B5563", command=self._pick_custom_image) if USE_CTK else tk.Button(r4, text="更換本機配圖", command=self._pick_custom_image)).pack(side="left", padx=(0, 6))
        (ctk.CTkButton(r4, text="手動貼上文案", width=106, height=30, fg_color="#4B5563", command=self._open_manual_paste) if USE_CTK else tk.Button(r4, text="手動貼上文案", command=self._open_manual_paste)).pack(side="left")

        # 右側可左右翻頁之 4 頁輪播圖卡預覽區
        preview_box = ctk.CTkFrame(ctrl, fg_color="#111827", corner_radius=10) if USE_CTK else tk.Frame(ctrl, bg="#111827")
        preview_box.pack(side="right", padx=10, pady=6)

        self.lbl_img_preview = (
            ctk.CTkLabel(
                preview_box,
                text="點此放大預覽\n4頁懶人包輪播\n(尚未生成)",
                width=164,
                height=205,
                fg_color="#1E293B",
                corner_radius=8,
                cursor="hand2",
            )
            if USE_CTK
            else tk.Label(preview_box, text="點此放大預覽圖卡", width=20, height=11, bg="#1E293B", fg="white", cursor="hand2")
        )
        self.lbl_img_preview.pack(padx=6, pady=(6, 2))
        self.lbl_img_preview.bind("<Button-1>", lambda _e: self._open_image_lightbox(self.current_image_path))

        nav_bar = ctk.CTkFrame(preview_box, fg_color="transparent") if USE_CTK else tk.Frame(preview_box, bg="#111827")
        nav_bar.pack(fill="x", padx=6, pady=(0, 4))
        (ctk.CTkButton(nav_bar, text="◀", width=34, height=24, fg_color="#374151", command=lambda: self._step_carousel_preview(-1)) if USE_CTK else tk.Button(nav_bar, text="◀", width=3, command=lambda: self._step_carousel_preview(-1))).pack(side="left")
        self.lbl_img_hint = ctk.CTkLabel(nav_bar, text="0 / 0 張", font=("Microsoft JhengHei", 11, "bold"), text_color="#93C5FD") if USE_CTK else tk.Label(nav_bar, text="0/0", bg="#111827", fg="#93C5FD")
        self.lbl_img_hint.pack(side="left", expand=True)
        (ctk.CTkButton(nav_bar, text="▶", width=34, height=24, fg_color="#374151", command=lambda: self._step_carousel_preview(1)) if USE_CTK else tk.Button(nav_bar, text="▶", width=3, command=lambda: self._step_carousel_preview(1))).pack(side="right")

        # 三平台文案編輯區
        grid = ctk.CTkFrame(p, fg_color="transparent") if USE_CTK else tk.Frame(p)
        grid.pack(fill="both", expand=True, padx=8, pady=2)
        for c in range(3):
            grid.columnconfigure(c, weight=1)
        grid.rowconfigure(0, weight=1)

        self.var_fb = tk.BooleanVar(value=bool(self.cfg.get("post_to_fb", True)))
        self.var_ig = tk.BooleanVar(value=bool(self.cfg.get("post_to_ig", True)))
        self.var_th = tk.BooleanVar(value=bool(self.cfg.get("post_to_threads", True)))

        self.txt_fb = self._make_editor_box(grid, 0, "Facebook 粉專（多圖＋主文&一樓直達連結）", self.var_fb, None)
        self.txt_ig = self._make_editor_box(grid, 1, "Instagram 商業帳號（4頁輪播＋留言【連結】導流）", self.var_ig, 2200)
        self.txt_th = self._make_editor_box(grid, 2, "Threads 脆體主文（主文直達連結＋一樓圖卡）", self.var_th, 500)

        pub_bar = ctk.CTkFrame(p, fg_color="transparent") if USE_CTK else tk.Frame(p)
        pub_bar.pack(fill="x", padx=8, pady=(4, 3))

        self.var_dry_run = tk.BooleanVar(value=False)
        (ctk.CTkCheckBox(pub_bar, text="測試模式 (Dry Run，僅模擬不實際發出)", variable=self.var_dry_run) if USE_CTK else tk.Checkbutton(pub_bar, text="測試模式 (Dry Run)", variable=self.var_dry_run)).pack(side="left", padx=(4, 14))

        self.btn_pub_now = (
            ctk.CTkButton(pub_bar, text="2. 確認圖文與直達連結無誤，一鍵同步發佈至三平台（自動多圖輪播＋搶一樓導流＋存檔備份）", height=38, font=("Microsoft JhengHei", 14, "bold"), command=self._publish_current_content)
            if USE_CTK
            else tk.Button(pub_bar, text="2. 一鍵同步發佈三平台", height=2, command=self._publish_current_content)
        )
        self.btn_pub_now.pack(side="left", fill="x", expand=True)

        self.txt_log = ctk.CTkTextbox(p, height=100, font=("Consolas", 12)) if USE_CTK else scrolledtext.ScrolledText(p, height=5, font=("Consolas", 10))
        self.txt_log.pack(fill="x", padx=8, pady=(3, 5))
        self._log(f"v4.1 懶人直達連結進化版就緒！品牌代號：{self.cfg.get('social_handle')}｜已啟用官方活動網址自動抓取驗證、防硬湊補助與三平台直達導流！")

    def _make_editor_box(self, parent, col, title, var_flag, limit):
        box = ctk.CTkFrame(parent) if USE_CTK else tk.LabelFrame(parent, text=title)
        box.grid(row=0, column=col, sticky="nsew", padx=4, pady=2)

        hdr = ctk.CTkFrame(box, fg_color="transparent") if USE_CTK else tk.Frame(box)
        hdr.pack(fill="x", padx=8, pady=(5, 2))
        (ctk.CTkCheckBox(hdr, text=title, variable=var_flag, font=("Microsoft JhengHei", 12, "bold")) if USE_CTK else tk.Checkbutton(hdr, text=title, variable=var_flag)).pack(side="left")
        cnt = ctk.CTkLabel(hdr, text="0 字", text_color="#9CA3AF") if USE_CTK else tk.Label(hdr, text="0 字")
        cnt.pack(side="right")

        txt = ctk.CTkTextbox(box, font=("Microsoft JhengHei", 13), wrap="word") if USE_CTK else scrolledtext.ScrolledText(box, wrap="word")
        txt.pack(fill="both", expand=True, padx=8, pady=(2, 6))

        def update_cnt(_e=None):
            n = len(txt.get("1.0", "end-1c"))
            if limit and n > limit:
                s, c = f"超字! {n}/{limit}", "#EF4444"
            elif limit:
                s, c = f"{n}/{limit}", "#9CA3AF"
            else:
                s, c = f"{n} 字", "#9CA3AF"
            if USE_CTK:
                cnt.configure(text=s, text_color=c)
            else:
                cnt.config(text=s, fg=c)

        txt.bind("<KeyRelease>", update_cnt)
        txt._update_cnt = update_cnt
        return txt

    # ---------- Tab 2: 🔥 流量熱搜排行 ----------
    def _build_trends_tab(self):
        p = self.tab_trends
        top = ctk.CTkFrame(p, fg_color="#172A24", border_width=1, border_color="#2E5A49") if USE_CTK else tk.Frame(p)
        top.pack(fill="x", padx=10, pady=(8, 6))

        (
            ctk.CTkLabel(top, text="🔥 台灣即時流量熱搜雷達：抓取最新熱榜與新聞摘要 → 挑選話題 → 自動聯網查證數據並生成 4 頁爆款輪播！", font=("Microsoft JhengHei", 13, "bold"), text_color="#FCD34D")
            if USE_CTK
            else tk.Label(top, text="🔥 台灣即時流量熱搜雷達")
        ).pack(anchor="w", padx=12, pady=(8, 4))

        cat_bar = ctk.CTkFrame(top, fg_color="transparent") if USE_CTK else tk.Frame(top)
        cat_bar.pack(fill="x", padx=10, pady=(2, 10))

        btn_colors = ["#DC2626", "#D97706", "#059669", "#2563EB", "#7C3AED"]
        for idx, (cat_key, cat_info) in enumerate(TREND_RADAR_CATEGORIES.items()):
            col = btn_colors[idx % len(btn_colors)]
            (
                ctk.CTkButton(
                    cat_bar,
                    text=cat_info["label"],
                    height=34,
                    fg_color=col,
                    font=("Microsoft JhengHei", 12, "bold"),
                    command=lambda ck=cat_key: self._load_trends_category(ck),
                )
                if USE_CTK
                else tk.Button(cat_bar, text=cat_info["label"], command=lambda ck=cat_key: self._load_trends_category(ck))
            ).pack(side="left", padx=(0, 8))

        body = ctk.CTkFrame(p, fg_color="transparent") if USE_CTK else tk.Frame(p)
        body.pack(fill="both", expand=True, padx=10, pady=(2, 10))
        body.columnconfigure(0, weight=3)
        body.columnconfigure(1, weight=2)
        body.rowconfigure(0, weight=1)

        left_box = ctk.CTkFrame(body) if USE_CTK else tk.Frame(body)
        left_box.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        self.lb_trends = tk.Listbox(
            left_box, bg="#1E293B", fg="#F8FAFC", selectbackground="#D97706", selectforeground="#FFFFFF",
            font=("Microsoft JhengHei", 12), activestyle="none", borderwidth=0, highlightthickness=0,
        )
        sb = tk.Scrollbar(left_box, orient="vertical", command=self.lb_trends.yview)
        self.lb_trends.configure(yscrollcommand=sb.set)
        self.lb_trends.pack(side="left", fill="both", expand=True, padx=(8, 0), pady=8)
        sb.pack(side="right", fill="y", pady=8)
        self.lb_trends.bind("<<ListboxSelect>>", self._on_trend_select)

        right_box = ctk.CTkFrame(body) if USE_CTK else tk.Frame(body)
        right_box.grid(row=0, column=1, sticky="nsew")

        (ctk.CTkLabel(right_box, text="📌 選中熱點詳情與爆款精算切角預覽", font=("Microsoft JhengHei", 15, "bold"), text_color="#F4B942") if USE_CTK else tk.Label(right_box, text="熱點詳情")).pack(anchor="w", padx=14, pady=(14, 6))

        self.txt_trend_detail = ctk.CTkTextbox(right_box, height=280, font=("Microsoft JhengHei", 13), wrap="word") if USE_CTK else scrolledtext.ScrolledText(right_box, height=12, wrap="word")
        self.txt_trend_detail.pack(fill="x", padx=14, pady=6)
        self.txt_trend_detail.insert("1.0", "👈 請先點擊上方任一分類按鈕載入最新即時排行！")

        (
            ctk.CTkButton(right_box, text="⚡ 1. 帶入此話題至主畫面（可自行微調補充）", height=40, fg_color="#2563EB", font=("Microsoft JhengHei", 13, "bold"), command=lambda: self._apply_selected_trend(run_now=False))
            if USE_CTK
            else tk.Button(right_box, text="⚡ 帶入此話題至主畫面", command=lambda: self._apply_selected_trend(run_now=False))
        ).pack(fill="x", padx=14, pady=(10, 8))

        (
            ctk.CTkButton(right_box, text="🚀 2. 一鍵蹭此熱點！查證真實數據＋生成 4 頁輪播圖文", height=44, fg_color="#1F6F54", hover_color="#144D3A", font=("Microsoft JhengHei", 14, "bold"), command=lambda: self._apply_selected_trend(run_now=True))
            if USE_CTK
            else tk.Button(right_box, text="🚀 一鍵直接蹭此熱點生成圖文", command=lambda: self._apply_selected_trend(run_now=True))
        ).pack(fill="x", padx=14, pady=(0, 12))

    # ---------- Tab 3: 💬 留言觀看與關鍵字自動秒回中心 ----------
    def _build_comments_tab(self):
        p = self.tab_comments
        top = ctk.CTkFrame(p, fg_color="#172A24", border_width=1, border_color="#2E5A49") if USE_CTK else tk.Frame(p)
        top.pack(fill="x", padx=10, pady=(8, 6))

        self.var_auto_reply_patrol = tk.BooleanVar(value=bool(self.cfg.get("auto_reply_patrol_enabled", True)))
        (
            ctk.CTkSwitch(
                top,
                text="啟用背景每 10 分鐘自動巡檢【連結/活動/抽獎/薪水/補助...】留言並私訊本篇活動網址＋公開秒回",
                variable=self.var_auto_reply_patrol,
                font=("Microsoft JhengHei", 12, "bold"),
                command=self._toggle_auto_reply_patrol,
            )
            if USE_CTK
            else tk.Checkbutton(top, text="背景自動巡檢關鍵字秒回", variable=self.var_auto_reply_patrol, command=self._toggle_auto_reply_patrol)
        ).pack(side="left", padx=12, pady=10)

        self.btn_fetch_comments = (
            ctk.CTkButton(top, text="🔄 同步抓取最新留言", width=165, height=34, fg_color="#1F6F54", font=("Microsoft JhengHei", 12, "bold"), command=self._refresh_comments_from_api)
            if USE_CTK
            else tk.Button(top, text="🔄 同步抓取最新留言", command=self._refresh_comments_from_api)
        )
        self.btn_fetch_comments.pack(side="right", padx=10, pady=8)

        (
            ctk.CTkButton(top, text="⚡ 立即一鍵秒回所有關鍵字留言", width=215, height=34, fg_color="#D97706", hover_color="#B45309", font=("Microsoft JhengHei", 12, "bold"), command=self._run_keyword_patrol_now)
            if USE_CTK
            else tk.Button(top, text="⚡ 立即秒回關鍵字留言", command=self._run_keyword_patrol_now)
        ).pack(side="right", padx=4, pady=8)

        self.var_only_unreplied = tk.BooleanVar(value=False)
        (
            ctk.CTkCheckBox(top, text="僅顯示待回 🔴", variable=self.var_only_unreplied, command=self._render_comments_listbox)
            if USE_CTK
            else tk.Checkbutton(top, text="僅顯示待回", variable=self.var_only_unreplied, command=self._render_comments_listbox)
        ).pack(side="right", padx=8)

        body = ctk.CTkFrame(p, fg_color="transparent") if USE_CTK else tk.Frame(p)
        body.pack(fill="both", expand=True, padx=10, pady=(2, 10))
        body.columnconfigure(0, weight=5)
        body.columnconfigure(1, weight=6)
        body.rowconfigure(0, weight=1)

        left_box = ctk.CTkFrame(body) if USE_CTK else tk.Frame(body)
        left_box.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        self.lbl_comments_stat = ctk.CTkLabel(left_box, text="尚未載入留言，請點擊右上角「🔄 同步抓取最新留言」", font=("Microsoft JhengHei", 12, "bold"), text_color="#FCD34D") if USE_CTK else tk.Label(left_box, text="請點擊同步抓取留言")
        self.lbl_comments_stat.pack(anchor="w", padx=10, pady=(8, 4))

        self.lb_comments = tk.Listbox(
            left_box, bg="#1E293B", fg="#F1F5F9", selectbackground="#2563EB", selectforeground="#FFFFFF",
            font=("Microsoft JhengHei", 11), activestyle="none", borderwidth=0, highlightthickness=0,
        )
        sb = tk.Scrollbar(left_box, orient="vertical", command=self.lb_comments.yview)
        self.lb_comments.configure(yscrollcommand=sb.set)
        self.lb_comments.pack(side="left", fill="both", expand=True, padx=(8, 0), pady=(2, 8))
        sb.pack(side="right", fill="y", pady=(2, 8))
        self.lb_comments.bind("<<ListboxSelect>>", self._on_comment_select)

        right_box = ctk.CTkFrame(body) if USE_CTK else tk.Frame(body)
        right_box.grid(row=0, column=1, sticky="nsew")

        (ctk.CTkLabel(right_box, text="📩 留言內容與一鍵回覆工作區（支援精準子工具網址）", font=("Microsoft JhengHei", 15, "bold"), text_color="#F4B942") if USE_CTK else tk.Label(right_box, text="留言回覆區")).pack(anchor="w", padx=12, pady=(10, 4))

        self.txt_comment_context = ctk.CTkTextbox(right_box, height=175, font=("Microsoft JhengHei", 13), wrap="word") if USE_CTK else scrolledtext.ScrolledText(right_box, height=8, wrap="word")
        self.txt_comment_context.pack(fill="x", padx=12, pady=4)
        self.txt_comment_context.insert("1.0", "從左側點選任一則讀者留言，即可在此查看原貼文脈絡並直接回覆！")

        ai_bar = ctk.CTkFrame(right_box, fg_color="transparent") if USE_CTK else tk.Frame(right_box)
        ai_bar.pack(fill="x", padx=12, pady=(6, 4))
        (
            ctk.CTkButton(ai_bar, text="🤖 AI 阿算擬真草擬回覆（自動帶入對應子工具連結）", height=34, fg_color="#7C3AED", hover_color="#6D28D9", font=("Microsoft JhengHei", 12, "bold"), command=self._draft_ai_reply_for_selected)
            if USE_CTK
            else tk.Button(ai_bar, text="🤖 AI 智慧草擬回覆", command=self._draft_ai_reply_for_selected)
        ).pack(side="left", padx=(0, 8))
        (
            ctk.CTkButton(ai_bar, text="開啟該篇貼文網頁", height=34, fg_color="#4B5563", command=self._open_selected_comment_post)
            if USE_CTK
            else tk.Button(ai_bar, text="開啟貼文網頁", command=self._open_selected_comment_post)
        ).pack(side="right")

        quick_bar = ctk.CTkFrame(right_box, fg_color="transparent") if USE_CTK else tk.Frame(right_box)
        quick_bar.pack(fill="x", padx=12, pady=(2, 4))
        (ctk.CTkLabel(quick_bar, text="快捷帶入：", font=("Microsoft JhengHei", 12)) if USE_CTK else tk.Label(quick_bar, text="快捷帶入：")).pack(side="left")

        (
            ctk.CTkButton(quick_bar, text="🔗本篇活動網址", width=114, height=28, fg_color="#D97706", hover_color="#B45309", command=self._insert_post_event_quick_reply)
            if USE_CTK
            else tk.Button(quick_bar, text="🔗本篇活動網址", command=self._insert_post_event_quick_reply)
        ).pack(side="left", padx=2)

        quick_templates = [
            ("💰薪水試算", f"幫你把 2026-2027 薪資實領＆勞退節稅計算機準備好囉！點這裡拉滑桿 5 秒就算出來：{TOOL_DEEP_LINKS['salary']}"),
            ("🏠租屋補助", f"免房東同意！雙薪跟新婚育兒超多人符合資格，點這裡 30 秒查能領多少：{TOOL_DEEP_LINKS['rent']}"),
            ("🐣育兒留停", f"幫爸媽整理好的育兒津貼 vs 公托準公共＆留停 8 成薪試算機在這邊：{TOOL_DEEP_LINKS['childcare']}"),
            ("🏡房貸減壓", f"千萬房貸月付金＆每月多還 $3,000 省息試算機幫你準備好囉：{TOOL_DEEP_LINKS['mortgage']}"),
            ("🎁領$500活存", f"台新 Richart($300)＋永豐大戶($200)＋王道 3.5% 高利活存排行在這邊：{TOOL_DEEP_LINKS['digital_banks']}"),
        ]
        for lbl, tpl in quick_templates:
            (
                ctk.CTkButton(quick_bar, text=lbl, width=96, height=28, fg_color="#0F766E", command=lambda t=tpl: self._set_reply_box_text(t))
                if USE_CTK
                else tk.Button(quick_bar, text=lbl, command=lambda t=tpl: self._set_reply_box_text(t))
            ).pack(side="left", padx=2)

        self.txt_reply_input = ctk.CTkTextbox(right_box, height=140, font=("Microsoft JhengHei", 13), wrap="word") if USE_CTK else scrolledtext.ScrolledText(right_box, height=6, wrap="word")
        self.txt_reply_input.pack(fill="both", expand=True, padx=12, pady=6)

        (
            ctk.CTkButton(right_box, text="📤 確認送出回覆（嘗試私訊連結＋直接發佈公開回覆）", height=42, fg_color="#D97706", hover_color="#B45309", font=("Microsoft JhengHei", 14, "bold"), command=self._send_comment_reply_now)
            if USE_CTK
            else tk.Button(right_box, text="📤 確認送出回覆", height=2, command=self._send_comment_reply_now)
        ).pack(fill="x", padx=12, pady=(4, 12))

    # ---------- Tab 4: 🎨 三平台門面健檢與品牌圖檔中心（全新！） ----------
    def _build_profile_kit_tab(self):
        p = self.tab_profile
        top = ctk.CTkFrame(p, fg_color="#172A24", border_width=1, border_color="#2E5A49") if USE_CTK else tk.Frame(p)
        top.pack(fill="x", padx=12, pady=(8, 6))

        (
            ctk.CTkLabel(
                top,
                text="🎨 三平台（FB / IG / Threads）門面完善中心｜統一品牌帳號：@suansuan_life",
                font=("Microsoft JhengHei", 15, "bold"),
                text_color="#FCD34D",
            )
            if USE_CTK
            else tk.Label(top, text="🎨 三平台門面完善中心 (@suansuan_life)")
        ).pack(anchor="w", padx=14, pady=(8, 4))

        btn_bar = ctk.CTkFrame(top, fg_color="transparent") if USE_CTK else tk.Frame(top)
        btn_bar.pack(fill="x", padx=14, pady=(2, 10))

        (
            ctk.CTkButton(
                btn_bar,
                text="🎨 1. 一鍵生成全套門面高清圖檔包（FB封面橫幅＋柴犬頭像＋8張IG精選限動圖）",
                height=38,
                fg_color="#1F6F54",
                hover_color="#144D3A",
                font=("Microsoft JhengHei", 13, "bold"),
                command=self._generate_profile_kit_action,
            )
            if USE_CTK
            else tk.Button(btn_bar, text="🎨 1. 一鍵生成全套門面圖檔包", command=self._generate_profile_kit_action)
        ).pack(side="left", padx=(0, 10))

        (
            ctk.CTkButton(
                btn_bar,
                text="📌 2. 一鍵載入『新版置頂自我介紹＋4頁輪播總導覽』至發文台（替換舊404置頂文）",
                height=38,
                fg_color="#7C3AED",
                hover_color="#6D28D9",
                font=("Microsoft JhengHei", 13, "bold"),
                command=self._load_pinned_welcome_template,
            )
            if USE_CTK
            else tk.Button(btn_bar, text="📌 2. 載入新版置頂導覽文", command=self._load_pinned_welcome_template)
        ).pack(side="left", padx=(0, 10))

        (
            ctk.CTkButton(
                btn_bar,
                text="📂 開啟門面圖檔資料夾",
                height=38,
                fg_color="#4B5563",
                command=lambda: self._open_dir_in_os(str(PROFILE_KIT_DIR)),
            )
            if USE_CTK
            else tk.Button(btn_bar, text="📂 開啟門面資料夾", command=lambda: self._open_dir_in_os(str(PROFILE_KIT_DIR)))
        ).pack(side="left")

        scroll = ctk.CTkScrollableFrame(p) if USE_CTK else tk.Frame(p)
        scroll.pack(fill="both", expand=True, padx=12, pady=(2, 10))

        handle = normalize_social_handle(self.cfg.get("social_handle", DEFAULT_SOCIAL_HANDLE))
        handle_bare = handle.lstrip("@")
        portal = TOOL_DEEP_LINKS["portal"]

        fb_bio = "幫台灣小家庭把薪資勞健保、300億租屋補助、育兒留停與房貸省息一塊一塊算清楚！免註冊 5 秒拉滑桿免費試算室 🧮✨"
        ig_bio = (
            "🧮 居家工程師幫小家庭把勞退節稅・租屋育兒補助・房貸省息算清楚！\n"
            "💬 留言【薪水】【補助】【育兒】【房貸】【活存】領專屬試算機\n"
            "👇 免註冊 5 秒拉滑桿試算＆新戶領 $500 高利活存排行"
        )
        th_bio = (
            "🧮 居家工程師「阿算」｜每天幫台灣小家庭算清一條省錢帳\n"
            "📊 薪資勞退節稅・300億租補・育兒留停8成薪・房貸減壓實算\n"
            "👇 免註冊 5 秒拉滑桿試算機＆3.5%高利活存領 $500 傳送門"
        )

        cards_spec = [
            (
                "📘 地方一：Facebook 粉絲專頁完善設定（解決空白封面、名稱斷行與舊 404 置頂文）",
                [
                    ("建議粉專顯示名稱（加分隔線不折行）", "算算日子｜阿算精算室"),
                    ("建議自訂用戶名稱（專屬網址 ID）", handle_bare),
                    ("建議類別", "理財網站 ・ 個人理財服務"),
                    ("粉專簡介（Intro）最佳化文案", fb_bio),
                    ("關於 → 網站連結（請勿填根網域！）", portal),
                ],
                "1. 點上方綠色按鈕產出 `01_FB粉專封面橫幅_1640x624.png` 與 `02_三平台高辨識度柴犬頭像_800x800.png` 並上傳至 FB 粉專。\n"
                "2. 點上方紫色按鈕發佈新版「4頁輪播置頂導覽文」，發出後到 FB 粉專將該篇設為「置頂貼文」，並刪除舊的 404 連結貼文！",
            ),
            (
                f"📸 地方二：Instagram 商業帳號完善設定（更改帳號為 {handle} ＋ 補上漏填的主頁網站連結！）",
                [
                    ("用戶名稱（Username 帳號 ID）", handle_bare),
                    ("姓名（搜尋權重最高欄位！）", "算算日子｜阿算・家庭省錢與補助精算室"),
                    ("個人簡介（Bio 零斷點三行文案）", ig_bio),
                    ("外部連結 → 網址（⚠️ 目前漏填，必補！）", portal),
                    ("外部連結 → 連結標題", "🧮 免費薪資・租屋・育兒・房貸 5 秒試算機＆領$500排行"),
                ],
                "1. 手機打開 IG →「編輯個人檔案」→ 將用戶名稱改為 `suansuan_life`（Threads 會自動同步更新！）。\n"
                "2. 點「連結 → 新增外部連結」，貼上上方網址與標題（徹底修好『點主頁連結卻沒網址』的斷點！）。\n"
                "3. 將 `profile_kit` 資料夾內的 4 張 `IG限動導覽卡` 發佈到限時動態（貼上對應連結貼紙），再釘選為 4 個精選限動並換上 `IG精選封面`！",
            ),
            (
                f"🧵 地方三：Threads 帳號完善設定（移除假私訊承諾 ＋ 完成冷啟動權重）",
                [
                    ("Threads 同步帳號 ID", handle),
                    ("Threads 專屬個人簡介（請勿與 IG 共用假私訊文案！）", th_bio),
                    ("Threads 個人檔案連結", portal),
                ],
                "1. 在 Threads 點「編輯個人檔案」，貼上上方 Threads 專屬簡介（因為 Threads 不支援留言自動私訊，改為直指下方連結最真誠高轉化！）。\n"
                "2. 搜尋台灣理財／ETF／省錢／育兒主題，先追蹤 10～15 位活躍創作者完成新手清單，每天挑 2 篇熱門貼文用阿算真實算式回文互動，漲粉速度最快！",
            ),
        ]

        for sec_title, copy_rows, guide_note in cards_spec:
            card = ctk.CTkFrame(scroll, fg_color="#1E293B", corner_radius=12) if USE_CTK else tk.LabelFrame(scroll, text=sec_title)
            card.pack(fill="x", padx=6, pady=8)

            (ctk.CTkLabel(card, text=sec_title, font=("Microsoft JhengHei", 14, "bold"), text_color="#F4B942") if USE_CTK else tk.Label(card, text=sec_title)).pack(anchor="w", padx=14, pady=(10, 6))

            for lbl_txt, val_txt in copy_rows:
                row = ctk.CTkFrame(card, fg_color="#0F172A", corner_radius=8) if USE_CTK else tk.Frame(card)
                row.pack(fill="x", padx=14, pady=3)
                (ctk.CTkLabel(row, text=f"{lbl_txt}：", font=("Microsoft JhengHei", 12, "bold"), text_color="#93C5FD") if USE_CTK else tk.Label(row, text=f"{lbl_txt}：")).pack(side="left", padx=(10, 6), pady=6)
                disp_v = val_txt.replace("\n", "  ↵  ")
                (ctk.CTkLabel(row, text=disp_v, font=("Microsoft JhengHei", 12), text_color="#F8FAFC", anchor="w", justify="left") if USE_CTK else tk.Label(row, text=disp_v)).pack(side="left", fill="x", expand=True, padx=4, pady=6)
                (
                    ctk.CTkButton(row, text="一鍵複製", width=86, height=26, fg_color="#2563EB", command=lambda v=val_txt, l=lbl_txt: self._copy_to_clipboard(v, l))
                    if USE_CTK
                    else tk.Button(row, text="複製", command=lambda v=val_txt, l=lbl_txt: self._copy_to_clipboard(v, l))
                ).pack(side="right", padx=10, pady=5)

            (ctk.CTkLabel(card, text=f"💡 操作步驟：\n{guide_note}", font=("Microsoft JhengHei", 12), text_color="#A7F3D0", justify="left", anchor="w") if USE_CTK else tk.Label(card, text=guide_note, justify="left")).pack(anchor="w", padx=14, pady=(6, 12))

    # ---------- Tab 5: 🗂️ 貼文備份與刪文管理 ----------
    def _build_history_manager_tab(self):
        p = self.tab_hist
        top = ctk.CTkFrame(p, fg_color="transparent") if USE_CTK else tk.Frame(p)
        top.pack(fill="x", padx=10, pady=(6, 4))

        (ctk.CTkLabel(top, text="發佈備份清單（點選任一筆可檢視備份輪播圖文與一樓留言，並執行刪除、隱藏或直達原文）", font=("Microsoft JhengHei", 13, "bold"), text_color="#F4B942") if USE_CTK else tk.Label(top, text="發佈備份與刪文管理中心")).pack(side="left")
        (ctk.CTkButton(top, text="開啟圖卡資料夾", width=124, fg_color="#4B5563", command=self._open_output_dir) if USE_CTK else tk.Button(top, text="開啟圖卡資料夾", command=self._open_output_dir)).pack(side="right", padx=(6, 0))
        (ctk.CTkButton(top, text="重新整理清單", width=114, command=self._refresh_history) if USE_CTK else tk.Button(top, text="重新整理清單", command=self._refresh_history)).pack(side="right")

        body = ctk.CTkFrame(p, fg_color="transparent") if USE_CTK else tk.Frame(p)
        body.pack(fill="both", expand=True, padx=10, pady=(4, 10))
        body.columnconfigure(0, weight=2)
        body.columnconfigure(1, weight=3)
        body.rowconfigure(0, weight=1)

        left_panel = ctk.CTkFrame(body) if USE_CTK else tk.Frame(body)
        left_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        self.lb_history = tk.Listbox(
            left_panel, bg="#1E293B", fg="#F1F5F9", selectbackground="#1F6F54", selectforeground="#FFFFFF",
            font=("Microsoft JhengHei", 11), activestyle="none", borderwidth=0, highlightthickness=0,
        )
        sb = tk.Scrollbar(left_panel, orient="vertical", command=self.lb_history.yview)
        self.lb_history.configure(yscrollcommand=sb.set)
        self.lb_history.pack(side="left", fill="both", expand=True, padx=(6, 0), pady=6)
        sb.pack(side="right", fill="y", pady=6)
        self.lb_history.bind("<<ListboxSelect>>", self._on_history_select)

        right_panel = ctk.CTkScrollableFrame(body) if USE_CTK else tk.Frame(body)
        right_panel.grid(row=0, column=1, sticky="nsew")

        info_row = ctk.CTkFrame(right_panel, fg_color="#172A24") if USE_CTK else tk.Frame(right_panel)
        info_row.pack(fill="x", padx=6, pady=(4, 8))

        info_left = ctk.CTkFrame(info_row, fg_color="transparent") if USE_CTK else tk.Frame(info_row)
        info_left.pack(side="left", fill="both", expand=True, padx=10, pady=8)

        self.lbl_rec_title = ctk.CTkLabel(info_left, text="請先從左側點選一筆發佈紀錄", font=("Microsoft JhengHei", 15, "bold"), anchor="w", justify="left") if USE_CTK else tk.Label(info_left, text="請先點選紀錄")
        self.lbl_rec_title.pack(anchor="w")

        self.lbl_rec_meta = ctk.CTkLabel(info_left, text="發佈時間 / 模型 / 花費將顯示於此", text_color="#A7F3D0", anchor="w", justify="left") if USE_CTK else tk.Label(info_left, text="")
        self.lbl_rec_meta.pack(anchor="w", pady=(4, 8))

        rec_util_bar = ctk.CTkFrame(info_left, fg_color="transparent") if USE_CTK else tk.Frame(info_left)
        rec_util_bar.pack(fill="x")
        (ctk.CTkButton(rec_util_bar, text="載回主畫面重新編輯/重發", height=30, fg_color="#2563EB", command=self._load_selected_to_editor) if USE_CTK else tk.Button(rec_util_bar, text="載回主畫面重發", command=self._load_selected_to_editor)).pack(side="left", padx=(0, 8))
        (ctk.CTkButton(rec_util_bar, text="僅刪除此筆本機紀錄", height=30, fg_color="#6B7280", command=self._delete_selected_local_record) if USE_CTK else tk.Button(rec_util_bar, text="刪除此筆本機紀錄", command=self._delete_selected_local_record)).pack(side="left")

        self.lbl_hist_thumb = ctk.CTkLabel(info_row, text="備份圖卡\n(點此放大)", width=112, height=140, fg_color="#1E293B", corner_radius=8, cursor="hand2") if USE_CTK else tk.Label(info_row, text="備份圖卡", width=15, height=8, bg="#1E293B", fg="white")
        self.lbl_hist_thumb.pack(side="right", padx=10, pady=8)
        self.lbl_hist_thumb.bind("<Button-1>", lambda _e: self._preview_selected_record_image())

        fb_card = ctk.CTkFrame(right_panel) if USE_CTK else tk.LabelFrame(right_panel, text="Facebook 粉專管理")
        fb_card.pack(fill="x", padx=6, pady=4)
        self.lbl_mgr_fb = ctk.CTkLabel(fb_card, text="Facebook：尚未選擇紀錄", font=("Microsoft JhengHei", 13, "bold")) if USE_CTK else tk.Label(fb_card, text="Facebook")
        self.lbl_mgr_fb.pack(anchor="w", padx=10, pady=(8, 4))
        fb_btns = ctk.CTkFrame(fb_card, fg_color="transparent") if USE_CTK else tk.Frame(fb_card)
        fb_btns.pack(fill="x", padx=10, pady=(0, 8))
        (ctk.CTkButton(fb_btns, text="刪除 FB 貼文 (API)", width=140, height=30, fg_color="#DC2626", command=self._mgr_delete_fb) if USE_CTK else tk.Button(fb_btns, text="刪除 FB", command=self._mgr_delete_fb)).pack(side="left", padx=(0, 6))
        (ctk.CTkButton(fb_btns, text="隱藏 FB 貼文 (API)", width=140, height=30, fg_color="#D97706", command=lambda: self._mgr_hide_fb(True)) if USE_CTK else tk.Button(fb_btns, text="隱藏 FB", command=lambda: self._mgr_hide_fb(True))).pack(side="left", padx=(0, 6))
        (ctk.CTkButton(fb_btns, text="恢復顯示 (API)", width=116, height=30, fg_color="#0F766E", command=lambda: self._mgr_hide_fb(False)) if USE_CTK else tk.Button(fb_btns, text="恢復顯示", command=lambda: self._mgr_hide_fb(False))).pack(side="left", padx=(0, 6))
        (ctk.CTkButton(fb_btns, text="開啟原文", width=90, height=30, fg_color="#4B5563", command=lambda: self._mgr_open_permalink("fb")) if USE_CTK else tk.Button(fb_btns, text="開啟原文", command=lambda: self._mgr_open_permalink("fb"))).pack(side="left")

        th_card = ctk.CTkFrame(right_panel) if USE_CTK else tk.LabelFrame(right_panel, text="Threads 串文管理")
        th_card.pack(fill="x", padx=6, pady=4)
        self.lbl_mgr_th = ctk.CTkLabel(th_card, text="Threads：尚未選擇紀錄", font=("Microsoft JhengHei", 13, "bold")) if USE_CTK else tk.Label(th_card, text="Threads")
        self.lbl_mgr_th.pack(anchor="w", padx=10, pady=(8, 4))
        th_btns = ctk.CTkFrame(th_card, fg_color="transparent") if USE_CTK else tk.Frame(th_card)
        th_btns.pack(fill="x", padx=10, pady=(0, 8))
        (ctk.CTkButton(th_btns, text="刪除 Threads 串文 (API)", width=165, height=30, fg_color="#DC2626", command=self._mgr_delete_threads) if USE_CTK else tk.Button(th_btns, text="刪除 Threads", command=self._mgr_delete_threads)).pack(side="left", padx=(0, 6))
        (ctk.CTkButton(th_btns, text="開啟串文原文", width=110, height=30, fg_color="#4B5563", command=lambda: self._mgr_open_permalink("threads")) if USE_CTK else tk.Button(th_btns, text="開啟原文", command=lambda: self._mgr_open_permalink("threads"))).pack(side="left", padx=(0, 6))
        (ctk.CTkButton(th_btns, text="標記已手動刪除", width=120, height=30, fg_color="#374151", command=lambda: self._mgr_manual_mark("threads", "deleted")) if USE_CTK else tk.Button(th_btns, text="標記已刪除", command=lambda: self._mgr_manual_mark("threads", "deleted"))).pack(side="left")

        ig_card = ctk.CTkFrame(right_panel) if USE_CTK else tk.LabelFrame(right_panel, text="Instagram 貼文管理")
        ig_card.pack(fill="x", padx=6, pady=4)
        self.lbl_mgr_ig = ctk.CTkLabel(ig_card, text="Instagram：尚未選擇紀錄", font=("Microsoft JhengHei", 12, "bold"), wraplength=620, justify="left") if USE_CTK else tk.Label(ig_card, text="Instagram")
        self.lbl_mgr_ig.pack(anchor="w", padx=10, pady=(8, 4))
        ig_btns = ctk.CTkFrame(ig_card, fg_color="transparent") if USE_CTK else tk.Frame(ig_card)
        ig_btns.pack(fill="x", padx=10, pady=(0, 8))
        (ctk.CTkButton(ig_btns, text="開啟 IG 原文 (手動典藏/刪除)", width=196, height=30, fg_color="#2563EB", command=lambda: self._mgr_open_permalink("ig")) if USE_CTK else tk.Button(ig_btns, text="開啟 IG 原文", command=lambda: self._mgr_open_permalink("ig"))).pack(side="left", padx=(0, 6))
        (ctk.CTkButton(ig_btns, text="標記已典藏/隱藏", width=136, height=30, fg_color="#D97706", command=lambda: self._mgr_manual_mark("ig", "hidden")) if USE_CTK else tk.Button(ig_btns, text="標記已典藏", command=lambda: self._mgr_manual_mark("ig", "hidden"))).pack(side="left", padx=(0, 6))
        (ctk.CTkButton(ig_btns, text="標記已刪除", width=110, height=30, fg_color="#374151", command=lambda: self._mgr_manual_mark("ig", "deleted")) if USE_CTK else tk.Button(ig_btns, text="標記已刪除", command=lambda: self._mgr_manual_mark("ig", "deleted"))).pack(side="left")

        self.txt_backup_detail = ctk.CTkTextbox(right_panel, height=220, font=("Microsoft JhengHei", 12), wrap="word") if USE_CTK else scrolledtext.ScrolledText(right_panel, height=11, wrap="word")
        self.txt_backup_detail.pack(fill="both", expand=True, padx=6, pady=(6, 8))

    # ---------- Tab 6: ⏰ 自動排程設定 ----------
    def _build_schedule_tab(self):
        p = self.tab_sched
        card = ctk.CTkFrame(p) if USE_CTK else tk.Frame(p)
        card.pack(fill="x", padx=20, pady=18)

        (ctk.CTkLabel(card, text="每日雙黃金檔・爆款 4 頁輪播全自動發文排程", font=("Microsoft JhengHei", 18, "bold")) if USE_CTK else tk.Label(card, text="全自動排程設定")).pack(anchor="w", padx=18, pady=(16, 8))

        desc = (
            "開啟後，只要本程式保持開啟（可縮小至工作列），時間一到就會自動執行：\n"
            "  • 第一時段（預設 09:00）：自動抓取當日最新話題＋查證真實數據＋生成 4 頁輪播發佈三平台並搶一樓放連結\n"
            "  • 第二時段（預設 20:00）：自動錯開主題與鉤子公式，維持帳號高豐富度與收藏率\n"
            "  • 若在「留言中心」開啟自動巡檢，背景每 10 分鐘還會自動秒回索取試算機的讀者留言！"
        )
        (ctk.CTkLabel(card, text=desc, justify="left", text_color="#D1D5DB") if USE_CTK else tk.Label(card, text=desc, justify="left")).pack(anchor="w", padx=18, pady=(0, 14))

        self.var_sched_on = tk.BooleanVar(value=bool(self.cfg.get("auto_schedule_enabled", False)))
        (ctk.CTkSwitch(card, text="啟用每日全自動排程（背景靜默執行）", variable=self.var_sched_on, font=("Microsoft JhengHei", 14, "bold")) if USE_CTK else tk.Checkbutton(card, text="啟用全自動排程", variable=self.var_sched_on)).pack(anchor="w", padx=18, pady=8)

        row_t = ctk.CTkFrame(card, fg_color="transparent") if USE_CTK else tk.Frame(card)
        row_t.pack(fill="x", padx=18, pady=8)
        (ctk.CTkLabel(row_t, text="第一時段 (HH:MM)：") if USE_CTK else tk.Label(row_t, text="第一時段：")).pack(side="left")
        self.entry_morning = ctk.CTkEntry(row_t, width=90) if USE_CTK else tk.Entry(row_t, width=10)
        self.entry_morning.insert(0, self.cfg.get("morning_time", "09:00"))
        self.entry_morning.pack(side="left", padx=(6, 24))

        (ctk.CTkLabel(row_t, text="第二時段 (HH:MM)：") if USE_CTK else tk.Label(row_t, text="第二時段：")).pack(side="left")
        self.entry_evening = ctk.CTkEntry(row_t, width=90) if USE_CTK else tk.Entry(row_t, width=10)
        self.entry_evening.insert(0, self.cfg.get("evening_time", "20:00"))
        self.entry_evening.pack(side="left", padx=6)

        self.var_sched_dry = tk.BooleanVar(value=bool(self.cfg.get("schedule_dry_run", False)))
        (ctk.CTkCheckBox(card, text="排程觸發時僅做「測試演練（不實際發出）」", variable=self.var_sched_dry) if USE_CTK else tk.Checkbutton(card, text="排程僅測試演練", variable=self.var_sched_dry)).pack(anchor="w", padx=18, pady=10)
        (ctk.CTkButton(card, text="儲存並套用排程設定", height=38, command=self._save_schedule_settings) if USE_CTK else tk.Button(card, text="儲存排程設定", command=self._save_schedule_settings)).pack(anchor="w", padx=18, pady=(8, 16))

        self.lbl_sched_status = ctk.CTkLabel(p, text="排程狀態：待機中", font=("Microsoft JhengHei", 13), text_color="#34D399") if USE_CTK else tk.Label(p, text="排程狀態：待機中")
        self.lbl_sched_status.pack(anchor="w", padx=24, pady=6)

    # ---------- Tab 7: ⚙️ 帳號與模型設定 ----------
    def _build_config_tab(self):
        p = self.tab_cfg
        scroll = ctk.CTkScrollableFrame(p) if USE_CTK else tk.Frame(p)
        scroll.pack(fill="both", expand=True, padx=14, pady=10)
        self.cfg_inputs: Dict[str, Any] = {}

        def add_section(title: str):
            (ctk.CTkLabel(scroll, text=title, font=("Microsoft JhengHei", 15, "bold"), text_color="#F4B942") if USE_CTK else tk.Label(scroll, text=title, font=("Microsoft JhengHei", 12, "bold"))).pack(anchor="w", padx=6, pady=(14, 4))

        def add_field(key: str, label: str, secret: bool = False, placeholder: str = ""):
            row = ctk.CTkFrame(scroll, fg_color="transparent") if USE_CTK else tk.Frame(scroll)
            row.pack(fill="x", padx=6, pady=4)
            (ctk.CTkLabel(row, text=label) if USE_CTK else tk.Label(row, text=label)).pack(anchor="w")
            e = ctk.CTkEntry(row, show="*" if secret else "", placeholder_text=placeholder, height=34) if USE_CTK else tk.Entry(row, show="*" if secret else "")
            e.insert(0, str(self.cfg.get(key, "")))
            e.pack(fill="x", pady=(2, 0))
            self.cfg_inputs[key] = e

        add_section("[1] Gemini AI 金鑰與預算餘額設定")
        add_field("gemini_api_key", "Gemini API Key", secret=True, placeholder="AIzaSy...")

        budget_row = ctk.CTkFrame(scroll, fg_color="transparent") if USE_CTK else tk.Frame(scroll)
        budget_row.pack(fill="x", padx=6, pady=6)
        (ctk.CTkLabel(budget_row, text="本月可用額度 (USD)：") if USE_CTK else tk.Label(budget_row, text="本月額度(USD)：")).pack(side="left")
        e_budget = ctk.CTkEntry(budget_row, width=90) if USE_CTK else tk.Entry(budget_row, width=10)
        e_budget.insert(0, str(self.cfg.get("monthly_credit_usd", 10.0)))
        e_budget.pack(side="left", padx=(6, 18))
        self.cfg_inputs["monthly_credit_usd"] = e_budget

        (ctk.CTkLabel(budget_row, text="美金匯率 (TWD)：") if USE_CTK else tk.Label(budget_row, text="匯率(TWD)：")).pack(side="left")
        e_rate = ctk.CTkEntry(budget_row, width=80) if USE_CTK else tk.Entry(budget_row, width=8)
        e_rate.insert(0, str(self.cfg.get("usd_to_twd", 32.5)))
        e_rate.pack(side="left", padx=(6, 18))
        self.cfg_inputs["usd_to_twd"] = e_rate

        self.var_stop_cap = tk.BooleanVar(value=bool(self.cfg.get("stop_on_budget_exceeded", True)))
        (ctk.CTkCheckBox(budget_row, text="花費達本月額度時自動停損", variable=self.var_stop_cap) if USE_CTK else tk.Checkbutton(budget_row, text="達額度自動停損", variable=self.var_stop_cap)).pack(side="left")

        budget_btn_row = ctk.CTkFrame(scroll, fg_color="transparent") if USE_CTK else tk.Frame(scroll)
        budget_btn_row.pack(fill="x", padx=6, pady=(2, 6))
        (ctk.CTkButton(budget_btn_row, text="實測目前 Gemini 模型", fg_color="#0F766E", command=self._test_gemini_generation) if USE_CTK else tk.Button(budget_btn_row, text="實測 Gemini 模型", command=self._test_gemini_generation)).pack(side="left", padx=(0, 8))
        (ctk.CTkButton(budget_btn_row, text="重設本月花費統計歸零", fg_color="#6B7280", command=self._reset_usage_ui) if USE_CTK else tk.Button(budget_btn_row, text="重設本月統計", command=self._reset_usage_ui)).pack(side="left")

        add_section("[2] Facebook 粉專 ＋ Instagram 商業帳號")
        add_field("meta_user_token", "【快速精靈】Meta Graph API User Token：", secret=True, placeholder="EAA...")
        (ctk.CTkButton(scroll, text="一鍵自動抓取 FB 粉專 ID、Page Token 與綁定的 IG ID", fg_color="#2563EB", command=self._wizard_discover_fb_ig) if USE_CTK else tk.Button(scroll, text="一鍵自動抓取 FB 與 IG ID", command=self._wizard_discover_fb_ig)).pack(anchor="w", padx=6, pady=6)
        add_field("fb_page_id", "Facebook 粉絲專頁 ID", secret=False)
        add_field("fb_page_access_token", "Facebook 粉絲專頁 Access Token", secret=True)
        add_field("ig_user_id", "Instagram 商業帳號 ID", secret=False)
        add_field("ig_access_token", "Instagram Token（與 FB 共用時可留空）", secret=True)

        add_section("[3] Threads 帳號連結")
        add_field("threads_access_token", "Threads Access Token", secret=True, placeholder="THQ...")
        (ctk.CTkButton(scroll, text="依上方 Token 自動抓取 Threads User ID", fg_color="#2563EB", command=self._wizard_discover_threads) if USE_CTK else tk.Button(scroll, text="自動抓取 Threads ID", command=self._wizard_discover_threads)).pack(anchor="w", padx=6, pady=6)
        add_field("threads_user_id", "Threads User ID", secret=False)

        add_section("[4] 圖片中繼圖床、品牌名稱與統一帳號代號 (@suansuan_life)")
        add_field("imgbb_api_key", "ImgBB 免費 API Key（多圖輪播上傳必備）", secret=True)
        add_field("brand_name", "圖卡左上角品牌名稱", secret=False)
        add_field("social_handle", "三平台統一品牌帳號代號（顯示於圖卡與門面導流）", secret=False, placeholder="@suansuan_life")
        add_field("website_url", "免費試算與開戶禮總傳送門網址", secret=False)

        btn_row = ctk.CTkFrame(scroll, fg_color="transparent") if USE_CTK else tk.Frame(scroll)
        btn_row.pack(fill="x", padx=6, pady=16)
        (ctk.CTkButton(btn_row, text="儲存全部設定", height=40, command=self._save_all_config) if USE_CTK else tk.Button(btn_row, text="儲存全部設定", command=self._save_all_config)).pack(side="left", padx=(0, 10))
        (ctk.CTkButton(btn_row, text="一鍵檢測 5 項連線狀態", height=40, fg_color="#0D9488", command=self._test_connections) if USE_CTK else tk.Button(btn_row, text="檢測連線狀態", command=self._test_connections)).pack(side="left")

    # ==========================================================================
    # 互動事件：門面中心、流量熱搜排行與留言中心
    # ==========================================================================
    def _copy_to_clipboard(self, text: str, label: str):
        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        self.root.update()
        self._log(f"[已複製] 「{label}」已複製到剪貼簿，可直接至社群後台貼上！")
        messagebox.showinfo("複製成功", f"已將【{label}】複製到剪貼簿！")

    def _open_dir_in_os(self, dir_path: str):
        os.makedirs(dir_path, exist_ok=True)
        if sys.platform.startswith("win"):
            os.startfile(dir_path)
        elif sys.platform == "darwin":
            subprocess.Popen(["open", dir_path])
        else:
            subprocess.Popen(["xdg-open", dir_path])

    def _generate_profile_kit_action(self):
        if self.is_busy:
            return
        self._set_busy(True)

        def worker():
            try:
                res = generate_social_profile_kit(
                    self.cfg.get("brand_name", "算算日子｜阿算精算室"),
                    self.cfg.get("social_handle", DEFAULT_SOCIAL_HANDLE),
                    self.cfg.get("website_url", OFFICIAL_PORTAL_URL),
                    self._log,
                )
                msg = (
                    f"已成功產出 {len(res['files'])} 張高清社群門面圖檔！\n\n"
                    f"包含：\n"
                    f"• 01_FB粉專封面橫幅 (1640x624)\n"
                    f"• 02_三平台柴犬阿算頭像 (800x800)\n"
                    f"• 03~10_IG 四大精選限動封面＆導覽卡 (1080x1920)\n\n"
                    f"檔案位置：{res['dir']}\n（點擊確定後將自動為您開啟資料夾！）"
                )
                self.root.after(0, lambda: [messagebox.showinfo("門面圖檔包生成完畢", msg), self._open_dir_in_os(res["dir"])])
            except Exception as e:
                self.root.after(0, lambda err=str(e): messagebox.showerror("生成失敗", err))
            finally:
                self._set_busy(False)

        threading.Thread(target=worker, daemon=True).start()

    def _load_pinned_welcome_template(self):
        if self.is_busy:
            return
        self._set_busy(True)

        def worker():
            try:
                pkg = build_pinned_welcome_package(self.cfg)
                self.current_topic = pkg["topic"]
                self.current_meta = pkg["_meta"]
                self.current_carousel_data = pkg["carousel"]
                self.current_card_data = {
                    "card_tag": pkg["card_tag"],
                    "card_title": pkg["card_title"],
                    "card_highlight": pkg["card_highlight"],
                    "card_bullets": pkg["card_bullets"],
                    "card_cta": pkg["card_cta"],
                }
                self.current_fb_first_comment = pkg["fb_first_comment"]
                self.current_th_first_reply = pkg["threads_first_reply"]
                self._fill_editors(pkg["fb_post"], pkg["ig_post"], pkg["threads_post"])

                slides = render_brand_carousel(
                    self.current_carousel_data,
                    self.cfg.get("brand_name", "算算日子｜阿算精算室"),
                    self.cfg.get("social_handle", DEFAULT_SOCIAL_HANDLE),
                    self.cfg.get("website_url", OFFICIAL_PORTAL_URL),
                    "品牌置頂導覽",
                    "shiba_calc",
                    "emerald",
                    self._log,
                )
                self._set_slide_paths(slides, popup=False)

                def _switch():
                    if USE_CTK:
                        self.tabs.set("✨ 生成與同步發文")
                    else:
                        self.tabs.select(0)
                    messagebox.showinfo(
                        "置頂導覽範本已就緒",
                        "已載入新版『自我介紹＋四大免費試算機總導覽』三平台文案與 4 張輪播圖卡！\n\n"
                        "您可點右側預覽圖檢視 4 張圖卡，確認無誤後按下方「2. 一鍵同步發佈至三平台」，再至 FB/IG/Threads 設為置頂貼文即可完美替換舊 404 貼文！",
                    )

                self.root.after(0, _switch)
            except Exception as e:
                self._log(f"[置頂範本錯誤] {e}")
            finally:
                self._set_busy(False)

        threading.Thread(target=worker, daemon=True).start()

    def _jump_to_trends_tab(self):
        if USE_CTK:
            self.tabs.set("🔥 流量熱搜排行")
        else:
            self.tabs.select(1)
        if not self.trends_cache:
            self._load_trends_category("google_trends")

    def _load_trends_category(self, category_key: str):
        cat_label = TREND_RADAR_CATEGORIES[category_key]["label"]
        self.lb_trends.delete(0, "end")
        self.lb_trends.insert("end", f"⏳ 正在即時抓取【{cat_label}】最新排行...")

        def worker():
            items = fetch_traffic_rankings(category_key, self._log)

            def _apply():
                self.trends_cache = items
                self.lb_trends.delete(0, "end")
                if not items:
                    self.lb_trends.insert("end", "目前暫無資料，請點選其他熱榜分類重試。")
                    return
                for idx, it in enumerate(items, start=1):
                    asp_badge = ASPECT_BY_ID.get(it["suggested_aspect"], CONTENT_ASPECTS[1])["badge"]
                    line = f"#{idx:02d} [{it['heat']}] {it['keyword']}  ｜  推薦切角：{asp_badge}"
                    self.lb_trends.insert("end", line)
                self.lb_trends.selection_set(0)
                self._on_trend_select()

            self.root.after(0, _apply)

        threading.Thread(target=worker, daemon=True).start()

    def _on_trend_select(self, _evt=None):
        sel = self.lb_trends.curselection()
        if not sel or sel[0] >= len(self.trends_cache):
            return
        it = self.trends_cache[sel[0]]
        asp = ASPECT_BY_ID.get(it["suggested_aspect"], CONTENT_ASPECTS[1])
        mascot_lbl = MASCOT_ID_TO_LABEL.get(asp["mascot"], "")
        src_url = it.get("url") or "（生成時將由 AI 自動聯網抓出官方活動／查詢網址！）"
        detail = (
            f"🔥 熱搜關鍵字：{it['keyword']}\n"
            f"📈 熱度指標：{it['heat']}（來源：{it['source']}）\n"
            f"📰 焦點新聞：{it['headline'] or '台灣即時熱門搜尋話題'}\n"
            f"📝 新聞摘要：{it.get('snippet') or '（點擊下方按鈕將透過 AI 聯網查證最新細節數據與官方網址）'}\n"
            f"🔗 新聞來源連結：{src_url}\n\n"
            f"💡 阿算自動配對爆款策略：\n"
            f"• 建議面相：{asp['label']}\n"
            f"• 懶人直達連結：AI 將自動抓出該活動官方網址並直接附進貼文！\n"
            f"• 備援工具室：{asp['deep_link']}\n"
            f"• 配對可愛插圖：{mascot_lbl}"
        )
        self.txt_trend_detail.delete("1.0", "end")
        self.txt_trend_detail.insert("1.0", detail)

    def _apply_selected_trend(self, run_now: bool = False):
        sel = self.lb_trends.curselection()
        if not sel or sel[0] >= len(self.trends_cache):
            messagebox.showinfo("請先選取話題", "請先在左側熱搜榜點選一筆想蹭流量的話題！")
            return
        it = self.trends_cache[sel[0]]
        asp = ASPECT_BY_ID.get(it["suggested_aspect"], CONTENT_ASPECTS[1])

        self.pending_trend_item = it
        self.var_aspect_label.set(asp["label"])
        self.var_mascot_label.set(MASCOT_STYLES[0]["label"])
        self.entry_custom_topic.delete(0, "end")
        self.entry_custom_topic.insert(0, it["prompt_topic"])
        self.entry_event_url.delete(0, "end")

        if USE_CTK:
            self.tabs.set("✨ 生成與同步發文")
        else:
            self.tabs.select(0)

        self._log(f"[熱搜帶入] 已鎖定話題「{it['keyword']}」（生成時將自動抓出官方活動直達網址並附進貼文）！")
        if run_now:
            self._run_pipeline(auto_publish=False)

    def _toggle_auto_reply_patrol(self):
        self.cfg["auto_reply_patrol_enabled"] = bool(self.var_auto_reply_patrol.get())
        save_config(self.cfg)
        state_s = "已啟用（背景每 10 分鐘自動巡檢關鍵字留言）" if self.cfg["auto_reply_patrol_enabled"] else "已關閉"
        self._log(f"[自動秒回設定] {state_s}")

    def _run_keyword_patrol_now(self):
        pub = SocialPublisher(self.cfg, self._log)
        if USE_CTK:
            self.lbl_comments_stat.configure(text="⚡ 正在巡檢未回覆之關鍵字留言並自動發送試算連結...")

        def worker():
            cnt = pub.patrol_and_auto_reply_keywords()
            items = pub.fetch_all_comments(limit_posts=10)

            def _done():
                self.comments_cache = items
                self._render_comments_listbox()
                messagebox.showinfo("關鍵字秒回完成", f"本次共自動偵測並秒回 {cnt} 則索取工具的讀者留言！")

            self.root.after(0, _done)

        threading.Thread(target=worker, daemon=True).start()

    def _refresh_comments_from_api(self):
        if USE_CTK:
            self.lbl_comments_stat.configure(text="⏳ 正在連線讀取 FB 粉專、IG 與 Threads 最新讀者留言...")
        pub = SocialPublisher(self.cfg, self._log)

        def worker():
            items = pub.fetch_all_comments(limit_posts=10)

            def _apply():
                self.comments_cache = items
                self._render_comments_listbox()

            self.root.after(0, _apply)

        threading.Thread(target=worker, daemon=True).start()

    def _render_comments_listbox(self):
        only_unrep = bool(self.var_only_unreplied.get())
        self.filtered_comments = [
            c for c in self.comments_cache if (not only_unrep or not c["replied"])
        ]
        unrep_cnt = sum(1 for c in self.comments_cache if not c["replied"])
        stat_txt = f"共抓到 {len(self.comments_cache)} 則讀者留言（其中【待回覆 🔴】{unrep_cnt} 則）"
        if USE_CTK:
            self.lbl_comments_stat.configure(text=stat_txt)
        else:
            self.lbl_comments_stat.config(text=stat_txt)

        self.lb_comments.delete(0, "end")
        if not self.filtered_comments:
            self.lb_comments.insert("end", "🎉 目前沒有待處理的讀者留言（或新貼文尚無外部留言）！")
            self.selected_comment = None
            return

        for c in self.filtered_comments:
            tag = "✅已回" if c["replied"] else "🔴待回"
            plat = {"fb": "FB", "ig": "IG", "threads": "脆"}.get(c["platform"], c["platform"])
            snippet = (c["text"] or "").replace("\n", " ")[:24]
            self.lb_comments.insert("end", f"[{tag}][{plat}] {c['author']}: {snippet} ({c['timestamp'][5:]})")

        self.lb_comments.selection_set(0)
        self._on_comment_select()

    def _on_comment_select(self, _evt=None):
        sel = self.lb_comments.curselection()
        if not sel or sel[0] >= len(self.filtered_comments):
            return
        c = self.filtered_comments[sel[0]]
        self.selected_comment = c
        prev_replies = "\n".join(f"  ↳ {r}" for r in c.get("existing_replies", [])) or "  （尚無回覆）"
        ctx = (
            f"【平台】：{c['platform_label']}   ｜   【狀態】：{'✅ 已回覆' if c['replied'] else '🔴 待回覆'}\n"
            f"【原貼文摘要】：{c['post_excerpt']}...\n"
            f"【留言讀者】：{c['author']}   （時間：{c['timestamp']}）\n"
            f"--------------------------------------------------\n"
            f"💬 讀者留言內容：\n{c['text']}\n\n"
            f"📝 目前底下回覆紀錄：\n{prev_replies}"
        )
        self.txt_comment_context.delete("1.0", "end")
        self.txt_comment_context.insert("1.0", ctx)

    def _set_reply_box_text(self, text: str):
        self.txt_reply_input.delete("1.0", "end")
        self.txt_reply_input.insert("1.0", text)

    def _insert_post_event_quick_reply(self):
        ev_pair = None
        if self.selected_comment:
            ev_pair = lookup_post_event_link(
                self.selected_comment.get("post_id", ""),
                self.selected_comment.get("post_excerpt", ""),
            )
        if not ev_pair and self.current_event_url:
            ev_pair = (self.current_event_url, self.current_event_label or "本篇官方活動／查詢入口")
        if ev_pair and ev_pair[0]:
            self._set_reply_box_text(
                f"嗨！你要的【{ev_pair[1]}】官方直達連結幫你準備好囉，直接點不用自己搜尋 👇\n{ev_pair[0]}"
            )
        else:
            portal = self.cfg.get("website_url", OFFICIAL_PORTAL_URL).strip() or OFFICIAL_PORTAL_URL
            self._set_reply_box_text(f"嗨！阿算幫你把免費試算與活動傳送門整理在這邊囉，直接點 👇\n{portal}")

    def _draft_ai_reply_for_selected(self):
        if not self.selected_comment:
            messagebox.showinfo("請先選取留言", "請先從左側點選一則讀者留言！")
            return
        c = self.selected_comment
        self._set_reply_box_text("🤖 阿算 AI 正在依讀者語意草擬溫暖回覆中...")

        def worker():
            try:
                draft = generate_ai_comment_reply(
                    self.cfg,
                    c["platform"],
                    c["post_excerpt"],
                    c["author"],
                    c["text"],
                    self._log,
                    post_id=c.get("post_id", ""),
                )
                self._refresh_cost_dashboard()
                self.root.after(0, lambda: self._set_reply_box_text(draft))
            except Exception as e:
                self.root.after(0, lambda err=str(e): messagebox.showerror("AI 草擬失敗", err))

        threading.Thread(target=worker, daemon=True).start()

    def _open_selected_comment_post(self):
        if self.selected_comment and self.selected_comment.get("permalink"):
            webbrowser.open(self.selected_comment["permalink"])

    def _send_comment_reply_now(self):
        if not self.selected_comment:
            messagebox.showinfo("請先選取留言", "請先從左側清單選擇要回覆的讀者留言！")
            return
        msg = self.txt_reply_input.get("1.0", "end-1c").strip()
        if not msg:
            messagebox.showwarning("內容空白", "請先輸入或使用 AI 草擬回覆內容！")
            return

        c = self.selected_comment
        pub = SocialPublisher(self.cfg, self._log)

        def worker():
            post_ev = lookup_post_event_link(c.get("post_id", ""), c.get("post_excerpt", ""))
            matched = match_keyword_deep_link(
                c.get("text", ""),
                self.cfg.get("website_url", OFFICIAL_PORTAL_URL),
                post_event=post_ev,
            )
            if matched and c["platform"] in ("ig", "fb"):
                pub.send_private_reply(c["platform"], c["comment_id"], matched[2])
            ok, detail = pub.reply_to_comment(c["platform"], c["comment_id"], msg)

            def _done():
                if ok:
                    c["replied"] = True
                    c.setdefault("existing_replies", []).append(msg)
                    self.txt_reply_input.delete("1.0", "end")
                    self._render_comments_listbox()
                    self._log(f"[留言回覆成功] {detail}")
                    messagebox.showinfo("回覆已送出", detail)
                else:
                    self._log(f"[留言回覆失敗] {detail}")
                    messagebox.showerror("回覆失敗", f"{detail}\n\n您也可點「開啟該篇貼文網頁」直接於網頁回覆。")

            self.root.after(0, _done)

        threading.Thread(target=worker, daemon=True).start()

    # ==========================================================================
    # 輪播預覽翻頁器、大圖燈箱、一樓留言編輯器與 4 頁圖卡微調重繪視窗
    # ==========================================================================
    def _set_slide_paths(self, paths: List[str], popup: bool = False):
        valid = [p for p in paths if p and os.path.exists(p)]
        self.current_slide_paths = valid
        self.current_slide_idx = 0
        self.current_image_path = valid[0] if valid else ""
        self._refresh_current_slide_preview(popup=popup)

    def _step_carousel_preview(self, delta: int):
        if not self.current_slide_paths:
            return
        self.current_slide_idx = (self.current_slide_idx + delta) % len(self.current_slide_paths)
        self.current_image_path = self.current_slide_paths[self.current_slide_idx]
        self._refresh_current_slide_preview(popup=False)

    def _refresh_current_slide_preview(self, popup: bool = False):
        path = self.current_image_path
        total = len(self.current_slide_paths)
        idx_disp = (self.current_slide_idx + 1) if total else 0

        def _do():
            if not path or not os.path.exists(path):
                return
            try:
                with Image.open(path) as raw_im:
                    im = raw_im.convert("RGB").copy()
                im.thumbnail((160, 200), Image.Resampling.LANCZOS)
                if USE_CTK:
                    cimg = ctk.CTkImage(light_image=im, dark_image=im, size=im.size)
                    self.preview_img_ref = cimg
                    self.lbl_img_preview.configure(image=cimg, text="")
                    self.lbl_img_hint.configure(text=f"第 {idx_disp}/{total} 頁 (點圖放大)")
                else:
                    timg = ImageTk.PhotoImage(im)
                    self.preview_img_ref = timg
                    self.lbl_img_preview.config(image=timg, text="")
                    self.lbl_img_hint.config(text=f"{idx_disp}/{total}")
                if popup:
                    self._open_image_lightbox(path)
            except Exception as e:
                self._log(f"預覽圖載入失敗: {e}")

        self.root.after(0, _do)

    def _open_file_in_os(self, path: str):
        if not path or not os.path.exists(path):
            messagebox.showinfo("尚未有圖片", "請先生成或選擇一張圖卡檔案。")
            return
        if sys.platform.startswith("win"):
            os.startfile(path)
        elif sys.platform == "darwin":
            subprocess.Popen(["open", path])
        else:
            subprocess.Popen(["xdg-open", path])

    def _open_image_lightbox(self, path: str, custom_slides: Optional[List[str]] = None):
        slides = [p for p in (custom_slides or self.current_slide_paths or ([path] if path else [])) if p and os.path.exists(p)]
        if not slides:
            messagebox.showinfo("尚未有圖片可預覽", "請先按「1. 查證數據＋寫爆款文＋畫 4 頁輪播圖卡」產生圖片。")
            return

        cur_idx = slides.index(path) if (path in slides) else 0
        win = ctk.CTkToplevel(self.root) if USE_CTK else tk.Toplevel(self.root)
        win.title("高清輪播圖卡大圖預覽")
        win.lift()
        win.focus_force()

        scr_h = self.root.winfo_screenheight()
        max_h = max(500, min(770, scr_h - 180))
        max_w = int(max_h * 0.8)
        win.geometry(f"{max_w + 56}x{max_h + 105}")

        lbl_img = ctk.CTkLabel(win, text="") if USE_CTK else tk.Label(win)
        lbl_img.pack(padx=16, pady=(12, 6))

        bar = ctk.CTkFrame(win, fg_color="transparent") if USE_CTK else tk.Frame(win)
        bar.pack(fill="x", padx=16, pady=(2, 10))

        lbl_page = ctk.CTkLabel(bar, text="", font=("Microsoft JhengHei", 13, "bold"), text_color="#FCD34D") if USE_CTK else tk.Label(bar, text="")
        lbl_page.pack(side="left", padx=6)

        state = {"idx": cur_idx}

        def render_slide(new_i: int):
            state["idx"] = new_i % len(slides)
            sp = slides[state["idx"]]
            with Image.open(sp) as raw_im:
                im = raw_im.convert("RGB").copy()
            w_fit = int(max_h * (im.width / max(1, im.height)))
            im_disp = im.resize((w_fit, max_h), Image.Resampling.LANCZOS)
            if USE_CTK:
                cimg = ctk.CTkImage(light_image=im_disp, dark_image=im_disp, size=(w_fit, max_h))
                self.modal_img_ref = cimg
                lbl_img.configure(image=cimg, text="")
                lbl_page.configure(text=f"第 {state['idx'] + 1} / {len(slides)} 頁  ｜  {os.path.basename(sp)}")
            else:
                timg = ImageTk.PhotoImage(im_disp)
                self.modal_img_ref = timg
                lbl_img.config(image=timg)
                lbl_page.config(text=f"{state['idx'] + 1}/{len(slides)}")

        if len(slides) > 1:
            (ctk.CTkButton(bar, text="▶ 下一頁", width=86, fg_color="#2563EB", command=lambda: render_slide(state["idx"] + 1)) if USE_CTK else tk.Button(bar, text="下一頁▶", command=lambda: render_slide(state["idx"] + 1))).pack(side="right", padx=4)
            (ctk.CTkButton(bar, text="◀ 上一頁", width=86, fg_color="#2563EB", command=lambda: render_slide(state["idx"] - 1)) if USE_CTK else tk.Button(bar, text="◀上一頁", command=lambda: render_slide(state["idx"] - 1))).pack(side="right", padx=4)

        (ctk.CTkButton(bar, text="微調圖卡", width=96, fg_color="#0F766E", command=lambda: [win.destroy(), self._open_card_editor()]) if USE_CTK else tk.Button(bar, text="微調圖卡", command=lambda: [win.destroy(), self._open_card_editor()])).pack(side="right", padx=4)
        (ctk.CTkButton(bar, text="系統看原圖", width=102, fg_color="#4B5563", command=lambda: self._open_file_in_os(slides[state["idx"]])) if USE_CTK else tk.Button(bar, text="系統開啟", command=lambda: self._open_file_in_os(slides[state["idx"]]))).pack(side="right", padx=4)

        render_slide(cur_idx)

    def _open_first_comments_editor(self):
        win = ctk.CTkToplevel(self.root) if USE_CTK else tk.Toplevel(self.root)
        win.title("檢視／編輯 FB 與 Threads 自動搶一樓導流留言")
        win.geometry("680x500")
        win.grab_set()

        (ctk.CTkLabel(win, text="📘 Facebook 粉專發佈後自動搶一樓留言（放專屬試算連結，保護主文觸及率）：", font=("Microsoft JhengHei", 13, "bold"), text_color="#93C5FD") if USE_CTK else tk.Label(win, text="FB 一樓留言：")).pack(anchor="w", padx=14, pady=(12, 4))
        tb_fb = ctk.CTkTextbox(win, height=150, font=("Microsoft JhengHei", 13)) if USE_CTK else scrolledtext.ScrolledText(win, height=7)
        tb_fb.pack(fill="x", padx=14, pady=4)
        tb_fb.insert("1.0", self.current_fb_first_comment or f"🧮 免費 5 秒試算機傳送門：\n👉 {OFFICIAL_PORTAL_URL}")

        (ctk.CTkLabel(win, text="🧵 Threads 主串文發佈後自動搶一樓回覆（自動附上對照表圖卡＋試算機連結）：", font=("Microsoft JhengHei", 13, "bold"), text_color="#FCD34D") if USE_CTK else tk.Label(win, text="Threads 一樓回覆：")).pack(anchor="w", padx=14, pady=(10, 4))
        tb_th = ctk.CTkTextbox(win, height=140, font=("Microsoft JhengHei", 13)) if USE_CTK else scrolledtext.ScrolledText(win, height=6)
        tb_th.pack(fill="x", padx=14, pady=4)
        tb_th.insert("1.0", self.current_th_first_reply or f"補上免費 5 秒試算機連結 👇\n{OFFICIAL_PORTAL_URL}")

        def save_fc():
            self.current_fb_first_comment = tb_fb.get("1.0", "end-1c").strip()
            self.current_th_first_reply = tb_th.get("1.0", "end-1c").strip()
            self._log("[一樓導流更新] 已儲存 FB 與 Threads 一樓自動回覆內容！")
            win.destroy()

        (ctk.CTkButton(win, text="儲存一樓導流留言設定", height=38, fg_color="#1F6F54", font=("Microsoft JhengHei", 13, "bold"), command=save_fc) if USE_CTK else tk.Button(win, text="儲存設定", command=save_fc)).pack(fill="x", padx=14, pady=12)

    def _open_card_editor(self):
        win = ctk.CTkToplevel(self.root) if USE_CTK else tk.Toplevel(self.root)
        win.title("微調圖卡文字・切換可愛插圖角色與品牌色系")
        win.geometry("720x740")
        win.grab_set()

        scroll = ctk.CTkScrollableFrame(win) if USE_CTK else tk.Frame(win)
        scroll.pack(fill="both", expand=True, padx=12, pady=(8, 4))

        top_pick = ctk.CTkFrame(scroll, fg_color="transparent") if USE_CTK else tk.Frame(scroll)
        top_pick.pack(fill="x", padx=8, pady=(4, 6))

        cur_mascot_id = self.current_meta.get("mascot") or MASCOT_LABEL_TO_ID.get(self.var_mascot_label.get(), "shiba_calc")
        if cur_mascot_id == "auto":
            cur_mascot_id = "shiba_calc"
        var_edit_mascot = tk.StringVar(value=MASCOT_ID_TO_LABEL.get(cur_mascot_id, MASCOT_STYLES[1]["label"]))

        cur_theme_id = self.current_meta.get("theme") or "emerald"
        var_edit_theme = tk.StringVar(value=THEME_ID_TO_LABEL.get(cur_theme_id, THEME_OPTIONS[1]["label"]))

        (ctk.CTkLabel(top_pick, text="插圖：", font=("Microsoft JhengHei", 12, "bold"), text_color="#FCD34D") if USE_CTK else tk.Label(top_pick, text="插圖：")).pack(side="left")
        if USE_CTK:
            ctk.CTkOptionMenu(top_pick, variable=var_edit_mascot, values=[m["label"] for m in MASCOT_STYLES[1:]], width=275).pack(side="left", padx=(4, 12))
            ctk.CTkLabel(top_pick, text="色系：", font=("Microsoft JhengHei", 12, "bold"), text_color="#93C5FD").pack(side="left")
            ctk.CTkOptionMenu(top_pick, variable=var_edit_theme, values=[t["label"] for t in THEME_OPTIONS[1:]], width=275).pack(side="left", padx=4)
        else:
            from tkinter import ttk
            ttk.Combobox(top_pick, textvariable=var_edit_mascot, values=[m["label"] for m in MASCOT_STYLES[1:]], width=28, state="readonly").pack(side="left", padx=4)
            ttk.Combobox(top_pick, textvariable=var_edit_theme, values=[t["label"] for t in THEME_OPTIONS[1:]], width=28, state="readonly").pack(side="left", padx=4)

        car = self.current_carousel_data or _ensure_valid_carousel_structure({}, CONTENT_ASPECTS[5], OFFICIAL_PORTAL_URL, OFFICIAL_PORTAL_URL)["carousel"]
        cov = car.get("cover") or {}
        tbl = car.get("table_slide") or {}
        rows = list(tbl.get("rows") or [["", "", ""], ["", "", ""], ["", "", ""]])
        while len(rows) < 3:
            rows.append(["", "", ""])
        st_list = list((car.get("steps_slide") or {}).get("steps") or [])
        while len(st_list) < 3:
            st_list.append({"head": "", "desc": ""})
        cta_s = car.get("cta_slide") or {}

        cur_badge = self.current_meta.get("aspect_badge") or cov.get("badge") or "家庭省錢精算"
        fields = [
            ("badge", "右上角專欄徽章：", cur_badge),
            ("tag", "【第1頁封面】左上膠囊小標：", str(cov.get("tag", ""))),
            ("title", "【第1頁封面】超大主標題：", str(cov.get("title", ""))),
            ("shock", "【第1頁封面】正中央視覺衝擊數字：", str(cov.get("shock_stat", ""))),
            ("sub_hook", "【第1頁封面】副標懸念：", str(cov.get("sub_hook", ""))),
            ("tbl_title", "【第2頁對照表】標題：", str(tbl.get("title", ""))),
            ("r1", "【第2頁對照表】第1列（以 | 分隔三欄）：", " | ".join(rows[0][:3])),
            ("r2", "【第2頁對照表】第2列（以 | 分隔三欄）：", " | ".join(rows[1][:3])),
            ("r3", "【第2頁對照表】第3列（以 | 分隔三欄）：", " | ".join(rows[2][:3])),
            ("takeaway", "【第2頁對照表】底部黃金結論：", str(tbl.get("takeaway", ""))),
            ("s1", "【第3頁步驟1】（短標 | 詳細說明）：", f"{st_list[0].get('head', '')} | {st_list[0].get('desc', '')}"),
            ("s2", "【第3頁步驟2】（短標 | 詳細說明）：", f"{st_list[1].get('head', '')} | {st_list[1].get('desc', '')}"),
            ("s3", "【第3頁步驟3】（短標 | 詳細說明）：", f"{st_list[2].get('head', '')} | {st_list[2].get('desc', '')}"),
            ("cta_title", "【第4頁尾卡】主標題：", str(cta_s.get("title", ""))),
            ("act2", "【第4頁尾卡】行動導流說明：", str(cta_s.get("action_secondary", ""))),
        ]

        entries = {}
        for k, label, val in fields:
            (ctk.CTkLabel(scroll, text=label, font=("Microsoft JhengHei", 12, "bold")) if USE_CTK else tk.Label(scroll, text=label)).pack(anchor="w", padx=8, pady=(4, 0))
            e = ctk.CTkEntry(scroll, height=30) if USE_CTK else tk.Entry(scroll)
            e.insert(0, val)
            e.pack(fill="x", padx=8, pady=(1, 1))
            entries[k] = e

        def _parse_row(raw_s: str) -> List[str]:
            parts = [x.strip() for x in raw_s.split("|")]
            while len(parts) < 3:
                parts.append("")
            return parts[:3]

        def _parse_step(raw_s: str, idx_n: int) -> Dict[str, str]:
            if "|" in raw_s:
                h, d = raw_s.split("|", 1)
                return {"head": h.strip() or f"步驟 {idx_n}", "desc": d.strip()}
            return {"head": f"重點 {idx_n}", "desc": raw_s.strip()}

        def apply_redraw():
            chosen_mascot = MASCOT_LABEL_TO_ID.get(var_edit_mascot.get(), "shiba_calc")
            chosen_theme = THEME_LABEL_TO_ID.get(var_edit_theme.get(), "emerald")
            chosen_badge = entries["badge"].get().strip() or "家庭省錢精算"

            new_steps = [_parse_step(entries["s1"].get(), 1), _parse_step(entries["s2"].get(), 2), _parse_step(entries["s3"].get(), 3)]
            new_car = {
                "theme": chosen_theme,
                "cover": {
                    "badge": chosen_badge,
                    "tag": entries["tag"].get().strip(),
                    "title": entries["title"].get().strip(),
                    "shock_stat": entries["shock"].get().strip(),
                    "sub_hook": entries["sub_hook"].get().strip(),
                },
                "table_slide": {
                    "title": entries["tbl_title"].get().strip(),
                    "headers": tbl.get("headers") or ["對照情境", "一般沒注意", "阿算精算作法"],
                    "rows": [_parse_row(entries["r1"].get()), _parse_row(entries["r2"].get()), _parse_row(entries["r3"].get())],
                    "takeaway": entries["takeaway"].get().strip(),
                },
                "steps_slide": {
                    "title": (car.get("steps_slide") or {}).get("title") or "照著做不吃虧｜3 步實戰檢核清單",
                    "steps": new_steps,
                },
                "cta_slide": {
                    "title": entries["cta_title"].get().strip(),
                    "benefit": cta_s.get("benefit") or "免註冊・零廣告・拉動滑桿 5 秒算出結果",
                    "action_primary": cta_s.get("action_primary") or "先按貼文右下角【收藏】隨時拿出來對照",
                    "action_secondary": entries["act2"].get().strip(),
                },
            }
            self.current_carousel_data = new_car
            self.current_card_data = {
                "card_tag": new_car["cover"]["tag"],
                "card_title": new_car["cover"]["title"],
                "card_highlight": new_car["cover"]["shock_stat"],
                "card_bullets": [f"{s['head']}：{s['desc']}" for s in new_steps],
                "card_cta": new_car["cta_slide"]["action_secondary"],
            }
            self.current_meta["mascot"] = chosen_mascot
            self.current_meta["theme"] = chosen_theme
            self.current_meta["aspect_badge"] = chosen_badge

            if bool(self.var_carousel_mode.get()):
                new_paths = render_brand_carousel(
                    new_car,
                    self.cfg.get("brand_name", "算算日子｜阿算精算室"),
                    self.cfg.get("social_handle", DEFAULT_SOCIAL_HANDLE),
                    self.cfg.get("website_url", OFFICIAL_PORTAL_URL),
                    chosen_badge,
                    chosen_mascot,
                    chosen_theme,
                    self._log,
                )
            else:
                single_p = render_brand_infographic(
                    self.current_card_data,
                    self.cfg.get("brand_name", "算算日子｜阿算精算室"),
                    self.cfg.get("website_url", OFFICIAL_PORTAL_URL),
                    chosen_badge,
                    chosen_mascot,
                    self._log,
                    social_handle=self.cfg.get("social_handle", DEFAULT_SOCIAL_HANDLE),
                    theme_id=chosen_theme,
                )
                new_paths = [single_p]

            win.destroy()
            self._set_slide_paths(new_paths, popup=True)

        (
            ctk.CTkButton(win, text="🎨 立即重繪高清圖卡並放大預覽", height=42, fg_color="#1F6F54", font=("Microsoft JhengHei", 14, "bold"), command=apply_redraw)
            if USE_CTK
            else tk.Button(win, text="立即重繪並預覽", command=apply_redraw)
        ).pack(fill="x", padx=14, pady=10)

    # ==========================================================================
    # 模型／面相連動與主管線執行
    # ==========================================================================
    def _on_aspect_changed(self, label_text: str):
        aid = ASPECT_LABEL_TO_ID.get(label_text, "auto_mix")
        self.cfg["preferred_aspect"] = aid
        save_config(self.cfg)

    def _sync_model_dropdowns(self):
        mode = self.var_billing_mode.get()
        allowed = get_allowed_models(mode)
        labels = [m["label"] for m in allowed]
        cur_id = self.cfg.get("gemini_model", "gemini-2.5-flash")
        if cur_id not in [m["id"] for m in allowed]:
            cur_id = allowed[0]["id"]
            self.cfg["gemini_model"] = cur_id
        selected_label = MODEL_BY_ID[cur_id]["label"]

        if USE_CTK:
            self.cmb_model_main.configure(values=labels)
            self.var_model_label.set(selected_label)
        else:
            self.cmb_model_main["values"] = labels
            self.var_model_label.set(selected_label)

    def _on_billing_mode_changed(self):
        mode = self.var_billing_mode.get()
        self.cfg["billing_mode"] = mode
        self._sync_model_dropdowns()
        save_config(self.cfg)
        self._refresh_cost_dashboard()

    def _on_model_selected(self, label_text: str):
        m_id = MODEL_LABEL_TO_ID.get(label_text)
        if m_id:
            self.cfg["gemini_model"] = m_id
            save_config(self.cfg)
            self._refresh_cost_dashboard()

    def _quick_save_ai_prefs(self, _val=None):
        self.cfg["auto_fallback"] = bool(self.var_auto_fallback.get())
        self.cfg["enable_search_grounding"] = bool(self.var_search_grounding.get())
        self.cfg["auto_popup_preview"] = bool(self.var_auto_popup.get())
        self.cfg["carousel_mode"] = bool(self.var_carousel_mode.get())
        self.cfg["direct_link_in_post"] = bool(self.var_direct_link.get())
        self.cfg["fb_link_in_first_comment"] = bool(self.var_fb_comment_link.get())
        self.cfg["threads_native_reply_mode"] = bool(self.var_th_native.get())
        self.cfg["preferred_mascot"] = MASCOT_LABEL_TO_ID.get(self.var_mascot_label.get(), "auto")
        self.cfg["preferred_hook"] = HOOK_LABEL_TO_ID.get(self.var_hook_label.get(), "auto")
        self.cfg["preferred_theme"] = THEME_LABEL_TO_ID.get(self.var_theme_label.get(), "auto")
        save_config(self.cfg)

    def _clear_event_url(self):
        self.entry_event_url.delete(0, "end")
        self.current_event_url = ""
        self.current_event_label = ""
        self._log("[活動網址] 已清空，下次生成將由 AI 自動聯網尋找官方活動網址。")

    def _test_open_event_url(self):
        u = self.entry_event_url.get().strip() or self.current_event_url
        if not u:
            messagebox.showinfo("尚未有活動網址", "目前活動網址欄為空白。\n您可先點「1. 查證數據＋抓活動網址」自動抓出，或手動貼上網址後再點此測試開啟！")
            return
        webbrowser.open(u)

    def _reapply_event_url_to_editors(self):
        u = self.entry_event_url.get().strip()
        if not u.startswith(("http://", "https://")):
            messagebox.showwarning("網址格式提醒", "請先在「活動網址」欄貼上 http:// 或 https:// 開頭的有效連結，再點此套用！")
            return
        old_u = self.current_event_url.strip()
        self.current_event_url = u
        if not self.current_event_label:
            self.current_event_label = self.current_topic or "本篇官方活動／查詢入口"
        self.current_meta["event_url"] = u
        self.current_meta["event_label"] = self.current_event_label

        portal = self.cfg.get("website_url", OFFICIAL_PORTAL_URL).strip() or OFFICIAL_PORTAL_URL
        deep = self.current_meta.get("deep_link") or portal
        kw = self.current_meta.get("keyword") or "連結"
        handle = normalize_social_handle(self.cfg.get("social_handle", DEFAULT_SOCIAL_HANDLE))

        fb_raw = self.txt_fb.get("1.0", "end-1c")
        ig_raw = self.txt_ig.get("1.0", "end-1c")
        th_raw = self.txt_th.get("1.0", "end-1c")
        fc_raw = self.current_fb_first_comment
        fr_raw = self.current_th_first_reply

        if old_u and old_u != u:
            fb_raw = fb_raw.replace(old_u, u)
            th_raw = th_raw.replace(old_u, u)
            fc_raw = fc_raw.replace(old_u, u)
            fr_raw = fr_raw.replace(old_u, u)

        linked = apply_lazy_reader_links_to_texts(
            fb_raw,
            fc_raw,
            ig_raw,
            th_raw,
            fr_raw,
            event_url=u,
            event_label=self.current_event_label,
            deep_link=deep,
            portal_url=portal,
            handle=handle,
            kw=kw,
            direct_in_post=bool(self.var_direct_link.get()),
            event_mode=True,
        )
        self.current_fb_first_comment = linked["fb_first_comment"]
        self.current_th_first_reply = linked["threads_first_reply"]
        self._fill_editors(linked["fb_post"], linked["ig_post"], linked["threads_post"])
        self._log(f"[一鍵套用網址] 已將直達連結 {u} 寫入 FB/Threads 主文、一樓留言與 IG 導流！")
        messagebox.showinfo("套用完成", f"已將活動直達連結植入三平台貼文與一樓留言：\n{u}")

    def _refresh_cost_dashboard(self):
        mode = self.cfg.get("billing_mode", "free")
        m_data = get_month_usage()
        rate = float(self.cfg.get("usd_to_twd", 32.5) or 32.5)
        budget = float(self.cfg.get("monthly_credit_usd", 10.0) or 10.0)
        spent = float(m_data.get("spent_usd", 0.0))
        last_c = float(m_data.get("last_cost_usd", 0.0))
        remain = max(0.0, budget - spent)
        reqs = int(m_data.get("requests", 0))
        lt = m_data.get("last_tokens") or {"in": 0, "out": 0, "think": 0}

        if mode == "free":
            txt = f"費用狀態：免費模式 ($0.00)  ｜  本月呼叫 {reqs} 次  ｜  上次消耗：輸入 {lt['in']} / 輸出 {lt['out']} tokens"
            color = "#6EE7B7"
        else:
            txt = (
                f"付費追蹤 ({_current_month_key()})：上次 ${last_c:.5f} (NT${last_c * rate:.2f})  ｜  "
                f"本月累計 ${spent:.4f} (NT${spent * rate:.1f})  ｜  預估餘額 ${remain:.4f} / ${budget:.2f}"
            )
            color = "#FCD34D" if remain > (budget * 0.2) else "#FCA5A5"

        def _do():
            if USE_CTK:
                self.lbl_cost_info.configure(text=txt, text_color=color)
            else:
                self.lbl_cost_info.config(text=txt, fg=color)

        self.root.after(0, _do)

    def _reset_usage_ui(self):
        if messagebox.askyesno("重設本月花費統計", "確定要將本機記錄的本月花費與次數歸零嗎？"):
            reset_current_month_usage()
            self._refresh_cost_dashboard()

    def _test_gemini_generation(self):
        if self.is_busy:
            return
        self._save_all_config(silent=True)
        self._set_busy(True)

        def worker():
            try:
                txt, used_model, _, cost = call_gemini_with_resilience(
                    self.cfg, "請只回覆繁體中文四個字：連線正常", self._log, expect_json=False, max_retries_per_model=2
                )
                self._refresh_cost_dashboard()
                msg = f"實測成功！\n• 實際回應模型：{used_model}\n• 模型回覆：{txt[:40]}\n• 花費：${cost:.6f} USD"
                self.root.after(0, lambda: messagebox.showinfo("Gemini 實測成功", msg))
            except Exception as e:
                self.root.after(0, lambda err=str(e): messagebox.showerror("Gemini 實測失敗", err))
            finally:
                self._set_busy(False)

        threading.Thread(target=worker, daemon=True).start()

    def _log(self, msg: str):
        line = f"[{datetime.now().strftime('%H:%M:%S')}] {msg}\n"

        def _do():
            self.txt_log.insert("end", line)
            self.txt_log.see("end")

        self.root.after(0, _do)

    def _set_busy(self, busy: bool):
        self.is_busy = busy
        state = "disabled" if busy else "normal"

        def _do():
            for btn in (self.btn_gen_only, self.btn_all_in_one, self.btn_pub_now):
                if USE_CTK:
                    btn.configure(state=state)
                else:
                    btn.config(state=state)

        self.root.after(0, _do)

    def _fill_editors(self, fb: str, ig: str, th: str):
        def _do():
            for widget, text in ((self.txt_fb, fb), (self.txt_ig, ig), (self.txt_th, th)):
                widget.delete("1.0", "end")
                widget.insert("1.0", text)
                if hasattr(widget, "_update_cnt"):
                    widget._update_cnt()

        self.root.after(0, _do)

    def _run_pipeline(
        self,
        auto_publish: bool,
        aspect_override: Optional[str] = None,
        dry_run_override: Optional[bool] = None,
        is_scheduled: bool = False,
    ):
        if self.is_busy:
            self._log("系統正在執行任務中，請稍候...")
            return
        self._quick_save_ai_prefs()
        self._set_busy(True)

        chosen_asp_id = aspect_override or ASPECT_LABEL_TO_ID.get(self.var_aspect_label.get(), "auto_mix")
        custom_topic = "" if is_scheduled else self.entry_custom_topic.get().strip()
        manual_event_url = "" if is_scheduled else self.entry_event_url.get().strip()
        trend_seed = None if is_scheduled else self.pending_trend_item
        if custom_topic and chosen_asp_id == "auto_mix":
            chosen_asp_id = guess_best_aspect(custom_topic)

        aspect = resolve_effective_aspect(chosen_asp_id)
        user_mascot = MASCOT_LABEL_TO_ID.get(self.var_mascot_label.get(), "auto")
        effective_mascot = aspect["mascot"] if user_mascot == "auto" else user_mascot
        user_theme = THEME_LABEL_TO_ID.get(self.var_theme_label.get(), "auto")
        use_carousel = bool(self.var_carousel_mode.get())

        dry_run = self.var_dry_run.get() if dry_run_override is None else dry_run_override
        should_popup = (not is_scheduled) and (not auto_publish) and bool(self.var_auto_popup.get())

        def worker():
            try:
                self._log("=" * 62)
                self._log(f"啟動 v4.1 懶人直達連結創作管線｜面相：{aspect['badge']}｜模式：{'4頁輪播' if use_carousel else '單圖'}｜插圖：{effective_mascot}")
                news = fetch_aspect_news(aspect, self._log)
                if trend_seed and custom_topic and (trend_seed.get("keyword", "") in custom_topic):
                    seed_news = {
                        "title": trend_seed.get("headline") or trend_seed.get("keyword", ""),
                        "source": trend_seed.get("source", "熱搜排行"),
                        "snippet": trend_seed.get("snippet", ""),
                        "url": trend_seed.get("url", ""),
                    }
                    news = [seed_news] + news[:4]

                ai_res = generate_content_with_gemini(
                    self.cfg,
                    aspect,
                    news,
                    custom_topic,
                    self._log,
                    manual_event_url=manual_event_url,
                )
                self._refresh_cost_dashboard()

                self.current_topic = ai_res.get("topic", "每日精選")
                self.current_event_url = ai_res.get("event_url", "")
                self.current_event_label = ai_res.get("event_label", "")
                self.current_meta = ai_res.get("_meta", {})
                self.current_meta["mascot"] = effective_mascot
                self.current_meta["aspect_badge"] = aspect["badge"]
                self.current_carousel_data = ai_res["carousel"]
                self.current_card_data = {
                    "card_tag": ai_res.get("card_tag", ""),
                    "card_title": ai_res.get("card_title", ""),
                    "card_highlight": ai_res.get("card_highlight", ""),
                    "card_bullets": ai_res.get("card_bullets", []),
                    "card_cta": ai_res.get("card_cta", ""),
                }
                fb_txt = ai_res.get("fb_post", "")
                ig_txt = ai_res.get("ig_post", "")
                th_txt = ai_res.get("threads_post", "")
                self.current_fb_first_comment = ai_res.get("fb_first_comment", "")
                self.current_th_first_reply = ai_res.get("threads_first_reply", "")
                self._fill_editors(fb_txt, ig_txt, th_txt)

                if not is_scheduled:
                    def _sync_ev_entry(u_val=self.current_event_url):
                        self.entry_event_url.delete(0, "end")
                        if u_val:
                            self.entry_event_url.insert(0, u_val)
                    self.root.after(0, _sync_ev_entry)

                event_mode_flag = bool(ai_res.get("event_mode", False))
                target_link = (
                    self.current_event_url
                    if self.current_event_url
                    else ("" if event_mode_flag else (aspect.get("deep_link") or self.cfg.get("website_url", OFFICIAL_PORTAL_URL)))
                )
                if use_carousel:
                    slides = render_brand_carousel(
                        self.current_carousel_data,
                        self.cfg.get("brand_name", "算算日子｜阿算精算室"),
                        self.cfg.get("social_handle", DEFAULT_SOCIAL_HANDLE),
                        target_link,
                        aspect["badge"],
                        effective_mascot,
                        user_theme,
                        self._log,
                    )
                else:
                    eff_th = aspect.get("theme", "emerald") if user_theme == "auto" else user_theme
                    p_one = render_brand_infographic(
                        self.current_card_data,
                        self.cfg.get("brand_name", "算算日子｜阿算精算室"),
                        target_link,
                        aspect["badge"],
                        effective_mascot,
                        self._log,
                        social_handle=self.cfg.get("social_handle", DEFAULT_SOCIAL_HANDLE),
                        theme_id=eff_th,
                    )
                    slides = [p_one]

                self.current_meta["theme"] = self.current_carousel_data.get("theme", "emerald") if user_theme == "auto" else user_theme
                self._set_slide_paths(slides, popup=should_popup)

                if event_mode_flag and not self.current_event_url:
                    warn_msg = (
                        "本篇屬於『活動／抽獎／補助』型貼文，但 AI 聯網查證未能自動鎖定主辦單位官方網址。\n\n"
                        "系統已自動移除自家網站連結（避免讀者點進去找不到該活動），並已暫停自動發佈！\n"
                        "👉 請在「活動網址」欄貼上正確的官方活動網址，按「🔄 套用網址至文案」後再發佈。"
                    )
                    self._log("[⚠️ 攔截保護] 活動文缺少官方活動網址，已自動清除自家網站連結並暫停自動發佈！")
                    if not is_scheduled:
                        self.root.after(0, lambda m=warn_msg: messagebox.showwarning("請補上本篇官方活動網址", m))
                    return

                if auto_publish:
                    self._execute_publish(
                        fb_txt,
                        ig_txt,
                        th_txt,
                        slides,
                        dry_run,
                        aspect["badge"],
                        self.current_topic,
                        self.current_meta,
                        self.current_fb_first_comment,
                        self.current_th_first_reply,
                    )
                else:
                    self._log("[完成] 爆款文案與 4 頁輪播圖卡已就緒！可用右側 ◀ ▶ 翻頁預覽或微調內容，滿意再發佈。")
            except Exception as e:
                self._log(f"[錯誤] 管線中斷: {e}")
            finally:
                self._set_busy(False)

        threading.Thread(target=worker, daemon=True).start()

    def _publish_current_content(self):
        if self.is_busy:
            return
        cur_ev_entry = self.entry_event_url.get().strip()
        if cur_ev_entry and not self.current_event_url:
            self.current_event_url = cur_ev_entry
            self.current_meta["event_url"] = cur_ev_entry

        ev_mode = bool(self.current_meta.get("event_mode", False)) or is_event_topic(
            self.current_topic, self.txt_fb.get("1.0", "end-1c")[:200]
        )
        if ev_mode and not (self.current_event_url or cur_ev_entry) and not self.var_dry_run.get():
            proceed = messagebox.askyesno(
                "尚未填入官方活動網址",
                "偵測到本篇為『活動／抽獎／補助』貼文，但「活動網址」欄目前是空白的！\n\n"
                "建議先取消，在上方「活動網址」欄貼上官方網址並按「🔄 套用網址至文案」再發佈。\n\n"
                "確定要在沒有官方活動網址的情況下直接發佈嗎？",
            )
            if not proceed:
                return

        self._set_busy(True)
        deep_fallback = (self.current_event_url or cur_ev_entry) if ev_mode else (
            self.current_meta.get("deep_link") or self.cfg.get("website_url", OFFICIAL_PORTAL_URL)
        )
        fb_txt = sanitize_social_text(self.txt_fb.get("1.0", "end-1c").strip(), "fb", deep_fallback, False)
        ig_txt = sanitize_social_text(self.txt_ig.get("1.0", "end-1c").strip(), "ig", deep_fallback if ev_mode else OFFICIAL_PORTAL_URL, False)
        th_txt = sanitize_social_text(self.txt_th.get("1.0", "end-1c").strip(), "threads", deep_fallback, False)

        slides = list(self.current_slide_paths) if self.current_slide_paths else ([self.current_image_path] if self.current_image_path else [])
        dry_run = self.var_dry_run.get()
        badge = self.current_meta.get("aspect_badge") or "精選專欄"
        topic = self.current_topic or (fb_txt[:18] if fb_txt else "精選發佈")
        meta = self.current_meta
        fb_fc = self.current_fb_first_comment if bool(self.var_fb_comment_link.get()) else ""
        th_fr = self.current_th_first_reply

        def worker():
            try:
                self._execute_publish(fb_txt, ig_txt, th_txt, slides, dry_run, badge, topic, meta, fb_fc, th_fr)
            except Exception as e:
                self._log(f"[發佈錯誤] {e}")
            finally:
                self._set_busy(False)

        threading.Thread(target=worker, daemon=True).start()

    def _execute_publish(
        self,
        fb_txt: str,
        ig_txt: str,
        th_txt: str,
        slide_paths: List[str],
        dry_run: bool,
        aspect_badge: str,
        topic: str,
        meta: Dict[str, Any],
        fb_first_comment: str = "",
        th_first_reply: str = "",
    ):
        use_fb = self.var_fb.get()
        use_ig = self.var_ig.get()
        use_th = self.var_th.get()
        if not (use_fb or use_ig or use_th):
            self._log("請至少勾選一個發佈平台！")
            return

        valid_slides = [p for p in slide_paths if p and os.path.exists(p)]
        self._log(f"開始三平台差異化發佈（{'測試模式' if dry_run else '正式發佈'}｜圖卡數：{len(valid_slides)} 張）...")

        ready_imgs: List[str] = []
        public_urls: List[str] = []
        for idx_s, sp in enumerate(valid_slides, start=1):
            ready_imgs.append(prepare_external_image_for_meta(sp, self._log, idx_suffix=f"s{idx_s}"))

        if ready_imgs and (use_ig or use_th):
            if dry_run:
                public_urls = [f"https://example.com/dry-run-slide-{i}.jpg" for i in range(1, len(ready_imgs) + 1)]
            else:
                public_urls = upload_multiple_to_imgbb(ready_imgs, self.cfg.get("imgbb_api_key", "").strip(), self._log)

        pub = SocialPublisher(self.cfg, self._log)
        platforms_res = {
            "fb": {"status": "skipped", "post_id": "", "photo_id": "", "permalink": "", "message": "未勾選或無文案"},
            "ig": {"status": "skipped", "post_id": "", "photo_id": "", "permalink": "", "message": "未勾選或無文案"},
            "threads": {"status": "skipped", "post_id": "", "photo_id": "", "permalink": "", "message": "未勾選或無文案"},
        }

        # 1. Facebook：多圖貼文 ＋ 自動搶一樓放專屬試算連結
        if use_fb and fb_txt:
            platforms_res["fb"] = pub.publish_facebook(
                fb_txt,
                local_images=ready_imgs,
                image_url=public_urls[0] if public_urls else None,
                first_comment=fb_first_comment if bool(self.var_fb_comment_link.get()) else "",
                dry_run=dry_run,
            )

        # 2. Instagram：原生 CAROUSEL 4 頁滑動輪播（或單圖）
        if use_ig and ig_txt:
            platforms_res["ig"] = pub.publish_instagram(
                ig_txt,
                public_image_urls=public_urls,
                dry_run=dry_run,
            )

        # 3. Threads：預設「純脆體主串文（零廣告味）＋ 自動搶一樓附上第 2 頁真實算式對照圖＆試算連結」
        if use_th and th_txt:
            native_mode = bool(self.var_th_native.get())
            if native_mode:
                main_th_img = None
                # 優先拿第 2 張「真實算式對照表」放在一樓回覆，最具乾貨說服力！
                reply_img = public_urls[1] if len(public_urls) >= 2 else (public_urls[0] if public_urls else None)
                if th_first_reply:
                    reply_txt = th_first_reply
                elif meta.get("event_url"):
                    reply_txt = f"🔗 官方活動／查詢連結放這裡，直接點不用自己搜尋 👇\n{meta['event_url']}"
                elif meta.get("event_mode"):
                    reply_txt = "👇 附上本篇重點對照表圖卡，實際資格與得獎名單依主辦單位官方公告為準！"
                else:
                    reply_txt = f"補上阿算整理的免費 5 秒試算機傳送門 👇\n{meta.get('deep_link', OFFICIAL_PORTAL_URL)}"
            else:
                main_th_img = public_urls[0] if public_urls else None
                reply_img = None
                reply_txt = th_first_reply

            platforms_res["threads"] = pub.publish_threads(
                th_txt,
                public_image_url=main_th_img,
                first_reply_text=reply_txt,
                first_reply_image_url=reply_img,
                dry_run=dry_run,
            )

        first_img = valid_slides[0] if valid_slides else ""
        ev_u_save = (meta.get("event_url") or self.current_event_url or "").strip()
        ev_lbl_save = (meta.get("event_label") or self.current_event_label or "").strip()
        rec = append_history({
            "record_id": uuid.uuid4().hex[:10],
            "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "aspect_badge": aspect_badge,
            "topic": topic,
            "event_url": ev_u_save,
            "event_label": ev_lbl_save,
            "hook_used": meta.get("hook_used", ""),
            "model": meta.get("model", ""),
            "cost_usd": meta.get("cost_usd", 0.0),
            "dry_run": dry_run,
            "image": os.path.basename(first_img) if first_img else "",
            "image_path": first_img,
            "slide_paths": valid_slides,
            "texts": {
                "fb": fb_txt,
                "ig": ig_txt,
                "threads": th_txt,
                "fb_first_comment": fb_first_comment,
                "threads_first_reply": th_first_reply,
            },
            "card_data": self.current_card_data,
            "carousel_data": self.current_carousel_data,
            "platforms": platforms_res,
        })
        self.selected_record_id = rec["record_id"]
        self.root.after(0, self._refresh_history)
        summary = " | ".join(f"{k.upper()}: {STATUS_LABELS.get(v['status'], v['status'])}" for k, v in platforms_res.items())
        self._log(f"[發佈完成並已備份] {summary}")

    def _pick_custom_image(self):
        paths = filedialog.askopenfilenames(
            title="選擇要使用的圖片（可多選組成輪播！）",
            filetypes=[("圖片檔", "*.jpg *.jpeg *.png *.webp"), ("全部檔案", "*.*")],
        )
        if paths:
            chosen = list(paths)[:10]
            self._set_slide_paths(chosen, popup=bool(self.var_auto_popup.get()))
            self._log(f"已手動載入 {len(chosen)} 張本機圖片。")

    def _open_manual_paste(self):
        win = ctk.CTkToplevel(self.root) if USE_CTK else tk.Toplevel(self.root)
        win.title("手動貼上三平台文宣")
        win.geometry("680x480")
        win.grab_set()
        (ctk.CTkLabel(win, text="貼上含【Facebook】【Instagram】【Threads】的文案，自動拆解填入：") if USE_CTK else tk.Label(win, text="貼上三平台文案：")).pack(anchor="w", padx=12, pady=8)
        tb = ctk.CTkTextbox(win) if USE_CTK else scrolledtext.ScrolledText(win)
        tb.pack(fill="both", expand=True, padx=12, pady=4)

        def parse_now():
            parsed = smart_parse_manual_text(tb.get("1.0", "end-1c"))
            if any(parsed.values()):
                self._fill_editors(parsed["fb"], parsed["ig"], parsed["threads"])
                win.destroy()
            else:
                messagebox.showwarning("格式提醒", "未偵測到【Facebook】【Instagram】【Threads】標題標記。", parent=win)

        (ctk.CTkButton(win, text="拆解填入", command=parse_now) if USE_CTK else tk.Button(win, text="拆解填入", command=parse_now)).pack(fill="x", padx=12, pady=10)

    # ==========================================================================
    # 貼文備份與刪文管理 (Tab 5)
    # ==========================================================================
    def _refresh_history(self):
        self.history_cache = load_history()
        self.lb_history.delete(0, "end")
        select_idx = 0
        for idx, rec in enumerate(self.history_cache):
            p = rec["platforms"]
            fb_s = STATUS_LABELS.get(p["fb"]["status"], p["fb"]["status"])
            ig_s = STATUS_LABELS.get(p["ig"]["status"], p["ig"]["status"])
            th_s = STATUS_LABELS.get(p["threads"]["status"], p["threads"]["status"])
            mode_tag = "[測試]" if rec.get("dry_run") else "[正式]"
            scnt = len(rec.get("slide_paths") or [])
            s_tag = f"({scnt}圖)" if scnt > 1 else ""
            line = f"{mode_tag} {rec.get('time', '')[5:16]} | {rec.get('topic', '未命名')[:13]}{s_tag} | FB:{fb_s}/IG:{ig_s}/Th:{th_s}"
            self.lb_history.insert("end", line)
            if rec.get("record_id") == self.selected_record_id:
                select_idx = idx

        if self.history_cache:
            self.lb_history.selection_clear(0, "end")
            self.lb_history.selection_set(select_idx)
            self.lb_history.see(select_idx)
            self._display_history_record(self.history_cache[select_idx])
        else:
            self.selected_record_id = None
            if USE_CTK:
                self.lbl_rec_title.configure(text="目前尚無發佈備份紀錄")
                self.lbl_rec_meta.configure(text="發佈一次後即可在此進行刪文、隱藏與備份管理")
            self.txt_backup_detail.delete("1.0", "end")

    def _on_history_select(self, _evt=None):
        sel = self.lb_history.curselection()
        if sel and 0 <= sel[0] < len(self.history_cache):
            self._display_history_record(self.history_cache[sel[0]])

    def _get_selected_record(self) -> Optional[Dict[str, Any]]:
        for rec in self.history_cache:
            if rec.get("record_id") == self.selected_record_id:
                return rec
        return None

    def _display_history_record(self, rec: Dict[str, Any]):
        self.selected_record_id = rec.get("record_id")
        p = rec["platforms"]

        badge = rec.get("aspect_badge") or "精選專欄"
        slides_n = len(rec.get("slide_paths") or [])
        title_str = f"[{badge}] {rec.get('topic', '未命名')} （共 {slides_n or 1} 張圖卡）"
        c_val = float(rec.get("cost_usd", 0.0) or 0.0)
        meta_str = (
            f"時間：{rec.get('time', '')}  ｜  模式：{'測試演練' if rec.get('dry_run') else '正式發佈'}"
            f"  ｜  模型：{rec.get('model') or '未知'}  ｜  花費：{'免費 $0' if c_val <= 0 else f'${c_val:.5f}'}"
        )

        fb_st = f"Facebook：{STATUS_LABELS.get(p['fb']['status'], p['fb']['status'])}  |  ID: {p['fb']['post_id'] or '無'}"
        th_st = f"Threads：{STATUS_LABELS.get(p['threads']['status'], p['threads']['status'])}  |  ID: {p['threads']['post_id'] or '無'}"
        ig_st = f"Instagram：{STATUS_LABELS.get(p['ig']['status'], p['ig']['status'])}  |  ID: {p['ig']['post_id'] or '無'}（可點下方直達原文）"

        if USE_CTK:
            self.lbl_rec_title.configure(text=title_str)
            self.lbl_rec_meta.configure(text=meta_str)
            self.lbl_mgr_fb.configure(text=fb_st)
            self.lbl_mgr_th.configure(text=th_st)
            self.lbl_mgr_ig.configure(text=ig_st)
        else:
            self.lbl_rec_title.config(text=title_str)
            self.lbl_rec_meta.config(text=meta_str)

        img_p = rec.get("image_path") or ""
        if img_p and os.path.exists(img_p):
            try:
                with Image.open(img_p) as raw_im:
                    im = raw_im.convert("RGB").copy()
                im.thumbnail((108, 135), Image.Resampling.LANCZOS)
                if USE_CTK:
                    cimg = ctk.CTkImage(light_image=im, dark_image=im, size=im.size)
                    self.hist_img_ref = cimg
                    self.lbl_hist_thumb.configure(image=cimg, text="")
                else:
                    timg = ImageTk.PhotoImage(im)
                    self.hist_img_ref = timg
                    self.lbl_hist_thumb.config(image=timg, text="")
            except Exception:
                if USE_CTK:
                    self.lbl_hist_thumb.configure(image=self._empty_ctk_img, text="圖卡載入失敗")
        else:
            if USE_CTK:
                self.lbl_hist_thumb.configure(image=self._empty_ctk_img, text="無備份圖卡")

        texts = rec.get("texts") or {}
        ev_line = f"【本篇綁定活動直達網址】\n{rec.get('event_url') or '（無額外外部活動網址，使用阿算試算工具室）'}\n\n"
        full_backup = (
            ev_line
            + f"【Facebook 備份文案】\n{texts.get('fb') or '（無備份全文）'}\n\n"
            f"【FB 一樓導流留言】\n{texts.get('fb_first_comment') or '（無）'}\n\n"
            f"【Instagram 備份文案】\n{texts.get('ig') or '（無備份全文）'}\n\n"
            f"【Threads 備份文案】\n{texts.get('threads') or '（無備份全文）'}\n\n"
            f"【Threads 一樓導流回覆】\n{texts.get('threads_first_reply') or '（無）'}"
        )
        self.txt_backup_detail.delete("1.0", "end")
        self.txt_backup_detail.insert("1.0", full_backup)

    def _preview_selected_record_image(self):
        rec = self._get_selected_record()
        if rec:
            slides = [p for p in (rec.get("slide_paths") or []) if p and os.path.exists(p)]
            first = rec.get("image_path") or (slides[0] if slides else "")
            self._open_image_lightbox(first, custom_slides=slides)

    def _load_selected_to_editor(self):
        rec = self._get_selected_record()
        if not rec:
            return
        texts = rec.get("texts") or {}
        self._fill_editors(texts.get("fb", ""), texts.get("ig", ""), texts.get("threads", ""))
        self.current_fb_first_comment = texts.get("fb_first_comment", "")
        self.current_th_first_reply = texts.get("threads_first_reply", "")
        self.current_topic = rec.get("topic", "")
        self.current_event_url = rec.get("event_url", "")
        self.current_event_label = rec.get("event_label", "")
        self.entry_event_url.delete(0, "end")
        if self.current_event_url:
            self.entry_event_url.insert(0, self.current_event_url)
        if rec.get("card_data"):
            self.current_card_data = rec["card_data"]
        if rec.get("carousel_data"):
            self.current_carousel_data = rec["carousel_data"]
        slides = [p for p in (rec.get("slide_paths") or []) if p and os.path.exists(p)]
        if not slides and rec.get("image_path") and os.path.exists(rec["image_path"]):
            slides = [rec["image_path"]]
        if slides:
            self._set_slide_paths(slides, popup=False)
        if USE_CTK:
            self.tabs.set("✨ 生成與同步發文")
        else:
            self.tabs.select(0)

    def _delete_selected_local_record(self):
        rec = self._get_selected_record()
        if rec and messagebox.askyesno("刪除本機備份紀錄", "確定只從本機清單移除這筆紀錄嗎？"):
            delete_history_record_local(rec["record_id"])
            self.selected_record_id = None
            self._refresh_history()

    def _mgr_delete_fb(self):
        rec = self._get_selected_record()
        if not rec:
            return
        fb_info = rec["platforms"]["fb"]
        pid = fb_info.get("post_id", "")
        if not pid:
            messagebox.showwarning("無法刪除", "此筆紀錄沒有可刪除的 Facebook 正式貼文 ID。")
            return
        if not messagebox.askyesno("確認刪除 Facebook 貼文", f"確定要永久刪除這篇 FB 貼文嗎？\n主題：{rec.get('topic')}"):
            return
        pub = SocialPublisher(self.cfg, self._log)

        def worker():
            ok, msg = pub.delete_facebook_post(pid, fb_info.get("photo_id", ""))
            if ok:
                update_history_platform(rec["record_id"], "fb", {"status": "deleted", "message": msg})
                self.root.after(0, self._refresh_history)
                self.root.after(0, lambda: messagebox.showinfo("刪除成功", msg))
            else:
                self.root.after(0, lambda: messagebox.showerror("刪除失敗", msg))

        threading.Thread(target=worker, daemon=True).start()

    def _mgr_hide_fb(self, hide: bool):
        rec = self._get_selected_record()
        if not rec:
            return
        pid = rec["platforms"]["fb"].get("post_id", "")
        if not pid:
            messagebox.showwarning("無法操作", "此筆紀錄沒有 Facebook 正式貼文 ID。")
            return
        action = "隱藏" if hide else "恢復顯示"
        pub = SocialPublisher(self.cfg, self._log)

        def worker():
            ok, msg = pub.set_facebook_post_hidden(pid, hide=hide)
            if ok:
                update_history_platform(rec["record_id"], "fb", {"status": "hidden" if hide else "published", "message": msg})
                self.root.after(0, self._refresh_history)
                self.root.after(0, lambda: messagebox.showinfo(f"{action}成功", msg))
            else:
                self.root.after(0, lambda: messagebox.showerror(f"{action}失敗", msg))

        threading.Thread(target=worker, daemon=True).start()

    def _mgr_delete_threads(self):
        rec = self._get_selected_record()
        if not rec:
            return
        tid = rec["platforms"]["threads"].get("post_id", "")
        if not tid:
            messagebox.showwarning("無法刪除", "此筆紀錄沒有可刪除的 Threads 串文 ID。")
            return
        if not messagebox.askyesno("確認刪除 Threads 串文", f"確定要永久刪除這篇 Threads 串文嗎？\n主題：{rec.get('topic')}"):
            return
        pub = SocialPublisher(self.cfg, self._log)

        def worker():
            ok, msg = pub.delete_threads_post(tid)
            if ok:
                update_history_platform(rec["record_id"], "threads", {"status": "deleted", "message": msg})
                self.root.after(0, self._refresh_history)
                self.root.after(0, lambda: messagebox.showinfo("刪除成功", msg))
            else:
                self.root.after(0, lambda: messagebox.showerror("刪除失敗", msg))

        threading.Thread(target=worker, daemon=True).start()

    def _mgr_open_permalink(self, platform: str):
        rec = self._get_selected_record()
        if not rec:
            return
        p_info = rec["platforms"][platform]
        url = p_info.get("permalink") or ""
        if not url:
            url = {"fb": f"https://www.facebook.com/{p_info.get('post_id', '')}", "ig": "https://www.instagram.com/", "threads": "https://www.threads.net/"}.get(platform, "")
        if url:
            webbrowser.open(url)

    def _mgr_manual_mark(self, platform: str, status: str):
        rec = self._get_selected_record()
        if rec:
            label = STATUS_LABELS.get(status, status)
            update_history_platform(rec["record_id"], platform, {"status": status, "message": f"已標記為「{label}」"})
            self._refresh_history()

    # ==========================================================================
    # 設定存取與自動排程＋自動留言巡檢迴圈
    # ==========================================================================
    def _save_all_config(self, silent: bool = False):
        for k, widget in self.cfg_inputs.items():
            val = widget.get().strip()
            if k in ("monthly_credit_usd", "usd_to_twd"):
                try:
                    self.cfg[k] = float(val)
                except ValueError:
                    pass
            elif k == "social_handle":
                self.cfg[k] = normalize_social_handle(val)
            elif k == "website_url":
                self.cfg[k] = sanitize_social_text(val, "generic", OFFICIAL_PORTAL_URL, False) or OFFICIAL_PORTAL_URL
            else:
                self.cfg[k] = val
        self.cfg["billing_mode"] = self.var_billing_mode.get()
        self.cfg["auto_fallback"] = bool(self.var_auto_fallback.get())
        self.cfg["enable_search_grounding"] = bool(self.var_search_grounding.get())
        self.cfg["auto_popup_preview"] = bool(self.var_auto_popup.get())
        self.cfg["carousel_mode"] = bool(self.var_carousel_mode.get())
        self.cfg["direct_link_in_post"] = bool(self.var_direct_link.get())
        self.cfg["fb_link_in_first_comment"] = bool(self.var_fb_comment_link.get())
        self.cfg["threads_native_reply_mode"] = bool(self.var_th_native.get())
        self.cfg["auto_reply_patrol_enabled"] = bool(self.var_auto_reply_patrol.get())
        self.cfg["stop_on_budget_exceeded"] = bool(self.var_stop_cap.get())
        self.cfg["post_to_fb"] = self.var_fb.get()
        self.cfg["post_to_ig"] = self.var_ig.get()
        self.cfg["post_to_threads"] = self.var_th.get()
        save_config(self.cfg)
        self._refresh_cost_dashboard()
        if not silent:
            messagebox.showinfo("儲存成功", f"設定已儲存！目前品牌帳號代號：{self.cfg['social_handle']}")

    def _save_schedule_settings(self):
        m_t = self.entry_morning.get().strip()
        e_t = self.entry_evening.get().strip()
        for label, val in (("第一時段", m_t), ("第二時段", e_t)):
            if not re.match(r"^\d{2}:\d{2}$", val):
                messagebox.showerror("格式錯誤", f"{label} 格式須為 HH:MM（例如 09:00 或 20:00）")
                return
        self.cfg["auto_schedule_enabled"] = self.var_sched_on.get()
        self.cfg["morning_time"] = m_t
        self.cfg["evening_time"] = e_t
        self.cfg["schedule_dry_run"] = self.var_sched_dry.get()
        save_config(self.cfg)
        messagebox.showinfo("排程已更新", "自動排程設定已生效！")

    def _wizard_discover_fb_ig(self):
        token = self.cfg_inputs["meta_user_token"].get().strip()
        pub = SocialPublisher(self.cfg, self._log)

        def worker():
            try:
                info = pub.auto_discover_fb_and_ig(token)

                def _apply():
                    self.cfg_inputs["fb_page_id"].delete(0, "end")
                    self.cfg_inputs["fb_page_id"].insert(0, info["fb_page_id"])
                    self.cfg_inputs["fb_page_access_token"].delete(0, "end")
                    self.cfg_inputs["fb_page_access_token"].insert(0, info["fb_page_access_token"])
                    if info["ig_user_id"]:
                        self.cfg_inputs["ig_user_id"].delete(0, "end")
                        self.cfg_inputs["ig_user_id"].insert(0, info["ig_user_id"])
                    self._save_all_config(silent=True)
                    messagebox.showinfo("自動抓取成功", f"已綁定粉專：{info['fb_page_name']} 與 IG：@{info['ig_username']}")

                self.root.after(0, _apply)
            except Exception as e:
                self.root.after(0, lambda err=str(e): messagebox.showerror("抓取失敗", err))

        threading.Thread(target=worker, daemon=True).start()

    def _wizard_discover_threads(self):
        token = self.cfg_inputs["threads_access_token"].get().strip()
        pub = SocialPublisher(self.cfg, self._log)

        def worker():
            try:
                info = pub.auto_discover_threads(token)

                def _apply():
                    self.cfg_inputs["threads_user_id"].delete(0, "end")
                    self.cfg_inputs["threads_user_id"].insert(0, info["threads_user_id"])
                    self._save_all_config(silent=True)
                    messagebox.showinfo("自動抓取成功", f"已綁定 Threads：@{info['threads_username']}")

                self.root.after(0, _apply)
            except Exception as e:
                self.root.after(0, lambda err=str(e): messagebox.showerror("抓取失敗", err))

        threading.Thread(target=worker, daemon=True).start()

    def _test_connections(self):
        self._save_all_config(silent=True)
        pub = SocialPublisher(self.cfg, self._log)

        def worker():
            report = pub.test_all_connections()
            self.root.after(0, lambda: messagebox.showinfo("5 項連線狀態檢測結果", report))

        threading.Thread(target=worker, daemon=True).start()

    def _open_output_dir(self):
        self._open_dir_in_os(str(OUTPUT_DIR))

    def _start_scheduler_loop(self):
        def loop():
            while not self.stop_event.is_set():
                now = datetime.now()
                hhmm = now.strftime("%H:%M")
                today = now.strftime("%Y-%m-%d")

                enabled = bool(self.cfg.get("auto_schedule_enabled", False))
                patrol_on = bool(self.cfg.get("auto_reply_patrol_enabled", False))
                m_time = self.cfg.get("morning_time", "09:00")
                e_time = self.cfg.get("evening_time", "20:00")
                dry = bool(self.cfg.get("schedule_dry_run", False))

                patrol_txt = "｜留言自動秒回：運作中" if patrol_on else ""
                status_text = (
                    f"排程狀態：[運作中] 目前時間 {now.strftime('%H:%M:%S')}｜第一檔 {m_time}／第二檔 {e_time}｜{'測試演練' if dry else '正式發文'}{patrol_txt}"
                    if enabled
                    else f"排程狀態：[未啟用] 目前時間 {now.strftime('%H:%M:%S')}{patrol_txt}"
                )
                self.root.after(
                    0,
                    lambda t=status_text: (
                        self.lbl_sched_status.configure(text=t) if USE_CTK else self.lbl_sched_status.config(text=t)
                    ),
                )

                if enabled and not self.is_busy:
                    if hhmm == m_time and f"{today}_slot1" not in self.last_triggered:
                        self.last_triggered.add(f"{today}_slot1")
                        self._log(f"[自動排程] 觸發今日第一時段 ({m_time}) 爆款 4 頁輪播任務！")
                        self._run_pipeline(auto_publish=True, aspect_override="auto_mix", dry_run_override=dry, is_scheduled=True)
                    elif hhmm == e_time and f"{today}_slot2" not in self.last_triggered:
                        self.last_triggered.add(f"{today}_slot2")
                        self._log(f"[自動排程] 觸發今日第二時段 ({e_time}) 爆款 4 頁輪播任務！")
                        self._run_pipeline(auto_publish=True, aspect_override="auto_mix", dry_run_override=dry, is_scheduled=True)

                # 背景每 10 分鐘自動巡檢關鍵字留言並秒回
                if patrol_on and not self.is_busy and (time.time() - self.last_patrol_ts >= 600):
                    self.last_patrol_ts = time.time()
                    try:
                        pub = SocialPublisher(self.cfg, self._log)
                        pub.patrol_and_auto_reply_keywords()
                    except Exception:
                        pass

                self.stop_event.wait(10)

        threading.Thread(target=loop, daemon=True).start()

    def _on_close(self):
        self.stop_event.set()
        self.root.destroy()

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    app = SuanSuanAutoStudio()
    app.run()
