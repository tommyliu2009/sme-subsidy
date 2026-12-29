#!/usr/bin/env python3
"""中小微補助王（sme.subsidyking.tw）靜態網站產生器。
資料取自補助王資料庫（source_records.json 為擷取快照）與主管機關公開頁面；
補助王沒有獨立詳情頁的法規項目，只附官方條文連結。"""
import json, html, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
HOST = open(os.path.join(HERE, "CNAME"), encoding="utf-8").read().strip()
SITE = f"https://{HOST}/"
NAME = "中小微補助王"
FULL = "中小微補助王｜中小微企業八年千億方案與中小企業補助總整理"
DESC = ("整理中小微企業八年千億方案（支持及壯大中小微企業方案）的政策規劃、修法進度與現有服務，"
        "並依數位轉型、淨零轉型、通路發展、群聚共榮、新創拔尖五大策略，整理 SBIR、SIIR、CITD、單店導入、"
        "小型企業人力提升、低碳輔導、海外通路、專案貸款等中小微企業可申請的補助與貸款，附資格、額度、時程與官方來源。")
UPDATED = "2026-12-29"
CHECKED = "2026 年 12 月 29 日"
esc = lambda s: html.escape(str(s), quote=True)
SRC = json.load(open(os.path.join(HERE, "source_records.json"), encoding="utf-8"))
GUIDES = json.load(open(os.path.join(HERE, "guides_data.json"), encoding="utf-8"))
BK = "https://www.subsidyking.tw/p/{}.html"

# 官方來源
PLAN = ("經濟部中小及新創企業署：支持及壯大中小微企業方案新聞稿", "https://www.sme.gov.tw/article-tw-2276-15109")
PLAN_EY = ("行政院重要政策：支持及壯大中小微企業方案", "https://www.ey.gov.tw/Page/5A8A0CB5B41DA11E/d27383f6-371b-46f7-b2a6-f7298e71269f")
DRAFT_EY = ("行政院：政院通過「中小微企業轉型升級發展條例」草案", "https://www.ey.gov.tw/Page/9277F759E41CCD91/78254ce1-3da5-47c0-883b-e4a64a874424")
DRAFT_SME = ("經濟部中小及新創企業署：行政院院會通過條例草案新聞稿", "https://www.sme.gov.tw/article-tw-2276-15193")
LY_IVOD = ("立法院議事轉播：經濟委員會 12 月 16 日會議", "https://ivod.ly.gov.tw/Demand/ListCommittee/ListVideo/5/2026-12-16?page=1")
CNA_REVIEW = ("中央社：立院初審中小企業發展條例，關鍵條文保留協商", "https://www.cna.com.tw/news/afe/202612160319.aspx")
PROCURE = ("中企署：116 年度中小微企業 AI 創新應用輔導計畫政府採購預告", "https://www.sme.gov.tw/article-tw-2277-15256")
AI115 = ("中企署：115 年度中小微企業 AI 創新應用輔導受理申請", "https://www.sme.gov.tw/article-tw-2815-14427")
SMEAI = ("SME AI 資源平台", "https://www.smeai.tw/service/index")
NEWSLIST = ("經濟部中小及新創企業署業務消息", "https://www.sme.gov.tw/list-tw-2275")
WP_NEWS = ("經濟部中小及新創企業署新聞稿：《2026中小企業白皮書》發布", "https://www.sme.gov.tw/article-tw-2276-15471")
WP_DL = ("中企署：2026 年中小企業白皮書官方下載頁", "https://www.sme.gov.tw/article-tw-2345-15463")

STRATS = [
 ("digital", "數位轉型", "除建構數位能力、促進服務業轉型及推動服務業 AI 運用外，並推出「算力保障機制」，降低中小微企業導入 AI 的門檻。"),
 ("netzero", "淨零轉型", "除擴大減碳輔導、推動節能改善及協助購買綠電外，新增委外「研發支出」及購置智慧機械、數位及淨零轉型之「轉型設備」抵減，協助企業接軌國際。"),
 ("channel", "通路發展", "除促進在地經濟、拓展海外市場外，新增「在地加值」、「農企協助」、「全球布局」與「商圈市場 AI 轉型」，協助開拓多元高價值通路。"),
 ("cluster", "群聚共榮（新增）", "提供進駐產業園區、共享空間的補助及費用減免，並推動標竿企業、產業聚落及大型企業「以大帶小」合作模式，協助傳統產業切入高科技供應鏈及企業技術傳承。"),
 ("startup", "新創拔尖（新增）", "修法增訂「新創企業培育」專章以完善法制基礎，致力打造新創雨林生態系；提供新創企業及創育機構豐沛資源，營造創新實驗環境並帶動海外行銷。"),
]
STRAT_NAME = {k: n for k, n, _ in STRATS}

LOCAL_IDS = [3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 20, 21, 23, 24]

# slug, 補助王 id, 策略, 顯示狀態, 一句話
PROGRAMS = [
 ("sbir", 93, ["digital", "cluster"], None, "中小企業創新研發補助，全年受理、隨到隨審。"),
 ("siir", 48803, ["digital", "netzero"], None, "商業服務業服務研發補助，116 年度 1 月 27 日截止。"),
 ("citd", 2, ["cluster"], None, "傳統產業中小企業技術開發補助，116 年度 1 月 22 日截止。"),
 ("digital-tools", 37, ["digital"], None, "媒合 POS、會員、庫存、行銷或生成式 AI 工具，政府支應使用費。"),
 ("single-store", 88, ["digital"], None, "補助商業服務業店家導入 AI 及智慧轉型方案，上限 10 萬元。"),
 ("cloud-ai", 44, ["digital"], None, "中小型製造業以點數折抵 AI 方案費用。"),
 ("rainforest-mfg", 48817, ["digital", "cluster"], None, "南部四縣市製造業者導入 AI，116 年 1 月 20 日截止。"),
 ("rainforest-biz", 48818, ["digital", "cluster"], None, "南部四縣市商業服務業 AI 智慧化，116 年 1 月 20 日截止。"),
 ("small-hr", 53, ["digital", "netzero"], None, "就保投保 50 人以下企業，輔導顧問協助規劃員工訓練。"),
 ("hr-upgrade", 48815, ["digital", "netzero"], None, "就保投保 51 人以上單位的員工在職訓練補助。"),
 ("lowcarbon", 97, ["netzero"], None, "中小型製造業碳盤查、節能診斷等輔導。"),
 ("carbon-check", 54, ["netzero"], None, "中小微企業碳健檢報告、ESG 自評表與減碳建議。"),
 ("esco", 99, ["netzero"], None, "以節能績效保證專案改善能源使用。"),
 ("power-equipment", 48819, ["netzero"], None, "補助購置高效率空壓機、風機、泵等設備。"),
 ("overseas-market", 87, ["channel"], None, "協助受美國關稅影響廠商拓銷非美市場。"),
 ("overseas-channel", 46, ["channel"], None, "補助企業布建海外通路。"),
 ("local-sbir", None, ["cluster", "digital"], "已截止", "各縣市政府辦理，對象為設籍該縣市的中小企業。"),
 ("taipei-siti", 95, ["cluster", "startup"], None, "臺北市以 SITI 取代地方型 SBIR，一般項目隨時受理。"),
 ("cross-rd", 48682, ["cluster", "digital"], None, "至少 2 家中小企業組成跨域研發聯盟。"),
 ("tiip", 96, ["digital", "startup"], None, "廠商自訂題目、隨到隨審的研發補助。"),
 ("rd-transform", 72, ["digital", "netzero"], None, "受美國關稅影響之中小製造業研發轉型補助。"),
 ("startup-empower", 48800, ["startup", "digital", "netzero"], None, "新創企業帶動中小微企業數位與淨零轉型。"),
 ("ustart", 48820, ["startup"], None, "青年創業團隊與學校育成單位共同申請。"),
 ("youth-loan", 1812, ["startup"], "常設貸款", "青年創業所需資金貸款，由金融機構核貸。"),
 ("sme-loan", 1815, ["digital", "netzero", "channel"], "貸款受理中", "對應數位、淨零、通路三大策略的專案貸款。"),
]

def rec(i):
    return SRC[str(i)]

STATUS_LABEL = {"開放中": "開放中", "已截止": "已截止", "常態性/依公告": "常態性／依公告"}

def status_of(p):
    slug, sid, _, override, _ = p
    if override:
        return override
    return STATUS_LABEL.get(rec(sid)["status"], rec(sid)["status"])

def status_class(s):
    if s in ("開放中", "貸款受理中"): return "open"
    if s == "已截止": return "closed"
    return "rolling"

def title_of(p):
    if p[0] == "local-sbir":
        return "地方型 SBIR（地方產業創新研發推動計畫）各縣市總覽"
    return rec(p[1])["name"]

def org_of(p):
    if p[0] == "local-sbir":
        return "各縣市政府"
    return rec(p[1])["org"]

def king_links(p):
    if p[0] == "local-sbir":
        return []
    r = rec(p[1])
    return [(BK.format(p[1]), "補助王詳情頁")] if r["page"] else []

def official_links(p):
    if p[0] == "local-sbir":
        return []
    r = rec(p[1])
    label = "官方條文" if r["sourceType"] == "法規資料庫" else "官方來源"
    return [(r["url"], label)]

CSS = """
:root{--brand:#1d4e89;--brand2:#12355b;--gold:#c47a12;--bg:#f6f8fb;--ink:#1c2330;--muted:#4d5666;--line:#d3dbe6;--card:#ffffff}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;font-family:"Noto Sans TC","PingFang TC","Microsoft JhengHei",sans-serif;font-size:19px;line-height:1.75;color:var(--ink);background:var(--bg);overflow-wrap:anywhere}
body.large{font-size:23px}
a{color:#0f4c81;overflow-wrap:anywhere;word-break:break-word}
img,svg{max-width:100%}
.wrap{max-width:1180px;margin:0 auto;padding:0 18px}
header.top{background:var(--brand2);color:#fff;position:sticky;top:0;z-index:20;box-shadow:0 2px 6px rgba(0,0,0,.15)}
header.top .wrap{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;padding-top:10px;padding-bottom:10px}
.brand{font-size:1.5rem;font-weight:800;color:#fff;text-decoration:none}
.brand small{display:block;font-size:.75rem;font-weight:500;opacity:.95}
nav.main{display:flex;flex-wrap:wrap;gap:6px 14px;align-items:center}
nav.main a{color:#fff;text-decoration:none;font-weight:600;border-bottom:2px solid transparent}
nav.main a:hover,nav.main a:focus{border-bottom-color:#f6c56b}
.fontbtn{font:inherit;font-size:.9rem;font-weight:700;padding:6px 12px;border-radius:999px;border:2px solid #f6c56b;background:#f6c56b;color:#2b2208;cursor:pointer}
.hero{background:linear-gradient(135deg,#12355b,#1d4e89 60%,#2f6fb0);color:#fff;padding:38px 0 30px}
.hero h1{font-size:2.2rem;line-height:1.3;margin:0 0 10px}
.hero p{font-size:1.08rem;margin:0 0 18px;max-width:920px}
.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin-bottom:18px}
.stat{background:rgba(255,255,255,.14);border:1px solid rgba(255,255,255,.35);border-radius:12px;padding:10px 14px}
.stat b{display:block;font-size:1.6rem;line-height:1.2}
.stat span{font-size:.9rem}
.hero form{display:flex;gap:8px;flex-wrap:wrap}
.hero input[type=search]{flex:1 1 320px;min-width:0;font:inherit;padding:12px 14px;border-radius:10px;border:2px solid #fff}
.hero button{font:inherit;font-weight:800;padding:12px 20px;border-radius:10px;border:2px solid #f6c56b;background:#f6c56b;color:#2b2208;cursor:pointer}
section{padding:34px 0}
section.alt{background:#eaf0f7}
h2{font-size:1.7rem;color:var(--brand2);margin:0 0 14px;border-left:8px solid var(--gold);padding-left:12px;line-height:1.35}
h3{line-height:1.45}
.lead{margin:0 0 16px}
.three{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}
.panel{background:#fff;border:2px solid var(--line);border-top:8px solid var(--brand);border-radius:14px;padding:16px 18px}
.panel h3{margin:4px 0 8px;color:var(--brand2);font-size:1.25rem}
.panel ul{margin:6px 0;padding-left:1.2em}
.badge{display:inline-block;border-radius:999px;padding:2px 12px;font-size:.85rem;font-weight:800;margin:2px 4px 2px 0}
.b-plan{background:#fff1d6;color:#6b4300;border:1px solid #e2b25a}
.b-closed{background:#8a3b2e;color:#fff}
.b-proc{background:#5b4a8a;color:#fff}
.b-now{background:#1d7a3a;color:#fff}
.strat-grid{display:grid;grid-template-columns:repeat(2,1fr);gap:16px}
.strat{background:#fff;border:2px solid var(--line);border-radius:14px;padding:16px 18px}
.strat h3{margin:0 0 6px;color:var(--brand2)}
.strat ul.plist{list-style:none;padding:0;margin:10px 0 0}
.strat ul.plist li{padding:6px 0;border-top:1px dashed var(--line)}
.check-grid{display:grid;grid-template-columns:repeat(5,1fr);gap:12px}
button.need{font:inherit;font-weight:800;padding:14px 10px;border-radius:12px;border:2px solid var(--brand);background:#fff;color:var(--brand2);cursor:pointer}
button.need[aria-pressed=true]{background:var(--brand);color:#fff}
#need-result{margin-top:14px;background:#fff;border:2px solid var(--line);border-radius:12px;padding:12px 16px}
#need-result ul{margin:6px 0;padding-left:1.2em}
.filters{display:grid;grid-template-columns:repeat(3,1fr) auto;gap:12px;align-items:end;background:#fff;border:2px solid var(--line);border-radius:14px;padding:14px;margin-bottom:12px}
.filters label{display:flex;flex-direction:column;font-weight:700;gap:4px;font-size:.95rem}
select,input[type=search]{font:inherit;padding:9px 10px;border:2px solid #8a97a8;border-radius:8px;background:#fff;width:100%;min-width:0}
button.reset{font:inherit;font-weight:700;padding:9px 14px;border-radius:8px;border:2px solid var(--brand);background:#fff;color:var(--brand);cursor:pointer;white-space:nowrap}
#count{font-weight:700;margin:6px 0 12px}
.grid{display:grid;grid-template-columns:repeat(2,1fr);gap:16px}
.grant{background:var(--card);border:2px solid var(--line);border-radius:14px;padding:16px 18px;scroll-margin-top:90px}
.grant h3{font-size:1.2rem;margin:6px 0 10px;color:var(--brand2)}
.tags{display:flex;flex-wrap:wrap;gap:6px}
.tag{display:inline-block;border-radius:999px;padding:1px 12px;font-size:.85rem;font-weight:700}
.tag.theme{background:#e1ebf7;color:#12355b}
.tag.scope{background:#f6ecd8;color:#5a3a08}
.status{display:inline-block;border-radius:999px;padding:1px 12px;font-size:.85rem;font-weight:800;color:#fff}
.status.open{background:#1d7a3a}
.status.closed{background:#8a3b2e}
.status.rolling{background:#3d5a80}
dl{display:grid;grid-template-columns:7.5em 1fr;gap:6px 10px;margin:0}
dt{font-weight:800;color:var(--muted)}
dd{margin:0}
dd ul{margin:0;padding-left:1.2em}
.links{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}
a.btn{display:inline-block;padding:6px 12px;border-radius:8px;text-decoration:none;font-weight:700;font-size:.92rem;border:2px solid}
a.btn.king{background:var(--brand);border-color:var(--brand);color:#fff}
a.btn.guide{background:#fff;border-color:var(--gold);color:#7a4a08}
a.btn.official{background:#fff;border-color:#3d5a80;color:#23395b}
.note{font-size:.85rem;color:var(--muted);margin:8px 0 0}
#empty{display:none;background:#fff;border:2px dashed var(--line);border-radius:12px;padding:18px;text-align:center;font-weight:700}
.tablewrap{overflow-x:auto;max-width:100%}
table{width:100%;border-collapse:collapse;background:#fff}
th,td{border:1px solid var(--line);padding:10px 12px;text-align:left;vertical-align:top}
thead th{background:#e1ebf7;color:#12355b}
ol.check{padding-left:1.4em}
ol.check li{margin:6px 0}
details{background:#fff;border:2px solid var(--line);border-radius:12px;padding:10px 14px;margin:10px 0}
summary{font-weight:800;cursor:pointer;color:var(--brand2)}
.sisters{display:grid;grid-template-columns:repeat(4,1fr);gap:14px}
.sisters a{display:block;background:#fff;border:2px solid var(--line);border-radius:14px;padding:14px;text-decoration:none;color:var(--ink)}
.sisters strong{display:block;color:var(--brand2);font-size:1.1rem}
.small{font-size:.9rem;color:var(--muted)}
footer{background:var(--brand2);color:#fff;padding:24px 0;margin-top:10px}
footer a{color:#fff}
.ad{margin-top:10px;display:inline-block;background:#fff;color:#1d241d;border-radius:10px;padding:10px 16px;line-height:1.7;font-weight:600}
ol.timeline{list-style:none;padding:0;margin:0;border-left:4px solid var(--brand)}
ol.timeline li{position:relative;padding:4px 0 18px 22px}
ol.timeline li:before{content:"";position:absolute;left:-11px;top:12px;width:16px;height:16px;border-radius:50%;background:var(--gold);border:3px solid #fff}
ol.timeline .when{font-weight:800;color:var(--brand2)}
.crumb{margin:16px 0 6px;color:var(--muted)}
main.narrow{max-width:980px}
main.narrow h1{font-size:1.7rem;line-height:1.4;color:var(--brand2)}
.toc{background:#fff;border:1px solid var(--line);border-radius:12px;padding:10px 16px;margin:14px 0}
.toc ol{margin:6px 0}
section.block{background:#fff;border:1px solid var(--line);border-radius:14px;padding:8px 20px 16px;margin:16px 0}
section.block h2{font-size:1.3rem;border-left:0;border-bottom:2px solid #e1e7f0;padding:0 0 4px}
.related{display:grid;grid-template-columns:repeat(2,1fr);gap:10px}
.related a{display:block;background:#fff;border:1px solid var(--line);border-radius:10px;padding:10px 12px;text-decoration:none}
.wpstats{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin:12px 0}
.wpstat{background:#f1f6fc;border:2px solid var(--line);border-top:6px solid var(--brand);border-radius:12px;padding:10px 14px}
.wpstat b{display:block;font-size:1.6rem;line-height:1.25;color:var(--brand2)}
.wpstat span{display:block;font-weight:700}
.wpstat small{display:block;color:var(--muted);font-size:.85rem}
.wpgrid{display:grid;grid-template-columns:repeat(2,1fr);gap:14px;margin-top:10px}
.wpgrid .panel p{margin:0}
.wpbanner{display:flex;flex-wrap:wrap;gap:10px 18px;align-items:center;justify-content:space-between;background:#fff;border:2px solid var(--line);border-left:8px solid var(--gold);border-radius:14px;padding:14px 18px}
.wpbanner h2{margin:0 0 6px;font-size:1.4rem}
.wpbanner p{margin:0}
.callout{background:#fff8ea;border-left:6px solid var(--gold);padding:10px 14px;border-radius:8px;margin:12px 0}
@media (max-width:980px){.wpstats{grid-template-columns:repeat(2,1fr)}.wpgrid{grid-template-columns:1fr}.three{grid-template-columns:1fr}.strat-grid{grid-template-columns:1fr}.check-grid{grid-template-columns:repeat(3,1fr)}.stats{grid-template-columns:repeat(2,1fr)}.filters{grid-template-columns:repeat(2,1fr)}.grid{grid-template-columns:1fr}.sisters{grid-template-columns:repeat(2,1fr)}}
@media (max-width:560px){.wpstats{grid-template-columns:1fr}body{font-size:18px}body.large{font-size:21px}.hero h1{font-size:1.7rem}.check-grid{grid-template-columns:repeat(2,1fr)}.filters{grid-template-columns:1fr}dl{grid-template-columns:1fr}dt{margin-top:4px}.sisters{grid-template-columns:1fr}.related{grid-template-columns:1fr}section.block{padding:6px 14px 12px}
.tablewrap table,.tablewrap thead,.tablewrap tbody,.tablewrap tr,.tablewrap th,.tablewrap td{display:block}
.tablewrap thead{position:absolute;left:-9999px}
.tablewrap tr{border:1px solid var(--line);border-radius:10px;margin:0 0 10px;background:#fff}
.tablewrap td,.tablewrap th{border:0;border-bottom:1px dashed var(--line)}
.tablewrap td:before{content:attr(data-label);display:block;font-weight:800;color:var(--muted);font-size:.85rem}}
"""

JS_FONT = """
  var fb=document.getElementById('fontbtn');
  function setLarge(on){
    document.body.classList.toggle('large', on);
    fb.textContent = on ? '標準字體' : '字體放大';
    fb.setAttribute('aria-pressed', on ? 'true' : 'false');
    try { localStorage.setItem('sme-large', on ? '1' : '0'); } catch(e) {}
  }
  var saved=false;
  try { saved = localStorage.getItem('sme-large') === '1'; } catch(e) {}
  setLarge(saved);
  fb.addEventListener('click', function(){ setLarge(!document.body.classList.contains('large')); });
"""

GA = """<script async src="https://www.googletagmanager.com/gtag/js?id=G-7374EDFKBH"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}gtag('js',new Date());gtag('config','G-7374EDFKBH');</script>"""

FOOTER = """<footer><div class="wrap">
<p>本網站僅供參考，非政府官方網站。各項補助與貸款的資格、額度與期限，請以主管機關最新公告為準。</p>
<div>維護：仁禾資訊管理</div>
<div class="ad">仁禾資訊管理<br><a href="mailto:tommyliu2009@gmail.com">tommyliu2009@gmail.com</a><br>Line 帳號: tommyliu2009</div>
</div></footer>"""

def head(title, desc, url, ld, icon="favicon.svg"):
    return f"""<!DOCTYPE html>
<html lang="zh-Hant-TW">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:locale" content="zh_TW">
<meta property="og:site_name" content="{NAME}">
<meta name="twitter:card" content="summary">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="robots" content="index,follow">
<link rel="icon" href="{icon}" type="image/svg+xml">
{GA}
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<style>{CSS}</style>
</head>
"""

def header(prefix, home_anchor=True):
    h = prefix + "index.html"
    return f"""<header class="top"><div class="wrap">
<a class="brand" href="{h}">{NAME}<small>中小微企業補助・貸款・輔導資源</small></a>
<nav class="main" aria-label="主選單">
<a href="{h}#three">三件事分清楚</a><a href="{prefix}progress.html">修法進度</a><a href="{prefix}whitepaper-2026.html">2026 白皮書</a><a href="{h}#strategy">五大策略</a><a href="{h}#check">需求自查</a><a href="{h}#list">補助查詢</a><a href="{h}#faq">常見問題</a>
<button type="button" class="fontbtn" id="fontbtn" aria-pressed="false">字體放大</button>
</nav>
</div></header>"""

def deadline_text(r):
    dt = r.get("deadlineText") or ""
    if r.get("deadline") and re.fullmatch(r"\d{4}-\d{2}-\d{2}", r["deadline"]):
        y, m, d = r["deadline"].split("-")
        return f"{int(y) - 1911} 年 {int(m)} 月 {int(d)} 日"
    return dt or "依公告"

def card(p):
    slug = p[0]
    st = status_of(p)
    if slug == "local-sbir":
        target = "設籍各縣市之中小企業（各縣市規定不同）"
        summary = "地方型 SBIR 由各縣市政府辦理。補助王收錄的 20 個縣市 115 年度計畫皆已截止，116 年度尚未公告；臺北市未辦地方型 SBIR，以 SITI 取代。"
        when = "各縣市 115 年度截止日介於 3 月底至 7 月中；116 年度時程依各縣市政府公告。"
        verified = "2026-12-23"
    else:
        r = rec(p[1])
        target = r["target"]
        summary = r["summary"]
        when = deadline_text(r)
        if r.get("cycle"):
            when += "。" + r["cycle"]
        verified = r["verified"]
    strat_names = [STRAT_NAME[s].replace("（新增）", "") for s in p[2]]
    search = " ".join([title_of(p), org_of(p), target, summary, " ".join(strat_names)])
    h = [f'<article class="grant" id="{slug}" data-strat="{esc("|".join(p[2]))}" data-status="{esc(st)}" data-search="{esc(search)}">']
    h.append('<div class="tags">' + "".join(f'<span class="tag theme">{esc(s)}</span>' for s in strat_names) + f'<span class="status {status_class(st)}">{esc(st)}</span></div>')
    h.append(f'<h3><a href="programs/{slug}.html">{esc(title_of(p))}</a></h3>')
    h.append('<dl>')
    h.append(f'<dt>主辦機關</dt><dd>{esc(org_of(p))}</dd>')
    h.append(f'<dt>適用對象</dt><dd>{esc(target)}</dd>')
    h.append(f'<dt>重點</dt><dd>{esc(summary)}</dd>')
    h.append(f'<dt>申請期限</dt><dd>{esc(when)}</dd>')
    h.append('</dl>')
    links = [f'<a class="btn guide" href="programs/{slug}.html">閱讀完整指南</a>']
    for url, label in king_links(p):
        links.append(f'<a class="btn king" href="{url}" target="_blank" rel="noopener">{esc(label)}</a>')
    for url, label in official_links(p):
        links.append(f'<a class="btn official" href="{esc(url)}" target="_blank" rel="noopener">{esc(label)}</a>')
    h.append('<div class="links">' + "".join(links) + '</div>')
    if slug in ("youth-loan", "sme-loan"):
        h.append('<p class="note">補助王資料庫收錄此法規，無獨立詳情頁，改附官方條文。</p>')
    h.append(f'<p class="note">資料核實日期：{esc(verified)}</p>')
    h.append('</article>')
    return "\n".join(h)

FAQ = [
 ("八年千億方案是只補助 AI 嗎？", "不是。官方方案的五大策略是數位轉型、淨零轉型、通路發展、群聚共榮、新創拔尖，AI 導入只是其中一部分。對象是全國 171.6 萬家中小微企業，每家公司要做的事不一樣，可以先看自己缺的是哪一塊。"),
 ("八年千億方案現在可以申請了嗎？", "修法草案仍待立法院完成程序。立法院經濟委員會 12 月 16 日初審，行政院版 30 條照案通過，部分條文保留交黨團協商，尚未三讀。還沒公告的資格和申請期間不要自己先猜，等官方公告再說。"),
 ("看到「116 年度中小微企業 AI 創新應用輔導計畫」是可以申請補助嗎？", "中企署網站上的 116 年度「中小微企業 AI 創新應用輔導計畫」頁面是政府採購預告，不是企業補助申請。115 年度中小微企業 AI 輔導的企業申請已截止。企業要申請，要等新的申請公告。"),
 ("現在可以先做什麼？", "想做 AI 導入的企業主，可以先到 SME AI 資源平台盤點需求，平台會協助銜接輔導資源；也可以定期查看經濟部中小及新創企業署的業務消息，追蹤新的申請公告。有問題可撥服務專線 0800-280-280。"),
 ("中央型 SBIR 和地方型 SBIR 有什麼不同？", "中央型 SBIR 由經濟部中小及新創企業署辦理，全年受理、隨到隨審；地方型 SBIR 由各縣市政府辦理，對象是設籍該縣市的中小企業，各縣市公告與截止時間不同。臺北市未辦地方型 SBIR，以 SITI 取代。"),
 ("小型企業人力提升計畫和大人提怎麼選？", "小型企業人力提升計畫的對象是就保投保人數 50 人以下企業；企業人力資源提升計畫（大人提）的對象是就業保險投保人數 51 人以上之民營事業單位、非營利法人或團體。"),
 ("補助金額可以直接當作申請依據嗎？", "不可以。本站依補助王已核實的資料與官方頁面整理，各年度可能調整；實際資格、額度與期限請以主辦機關最新公告為準。"),
]

CHECKLIST = [
 "先分清楚手上的資訊屬於政策規劃、現有服務，還是企業申請，不要把規劃中的方案當成已經開放的補助。",
 "對照五大策略，想清楚自己缺的是數位、淨零、通路、群聚合作，還是新創資源。",
 "想做 AI 導入的，先到 SME AI 資源平台做診斷，盤點自己需要什麼。",
 "查看下方補助查詢，找出目前開放中、而且符合自己身分的既有計畫，例如 SBIR、SIIR、CITD、單店導入、小型企業人力提升計畫。",
 "需要資金的，可了解中小微企業多元發展專案貸款、青年創業貸款等貸款措施，貸款由承貸金融機構核貸。",
 "定期查看經濟部中小及新創企業署業務消息，等新的申請公告；還沒公告的資格和申請期間不要自己先猜。",
]

by_slug = {p[0]: p for p in PROGRAMS}

def prog_link(slug, prefix=""):
    return f'<a href="{prefix}programs/{slug}.html">{esc(title_of(by_slug[slug]))}</a>'

# ---------------- 首頁 ----------------
three_html = f"""
<div class="three">
<div class="panel"><span class="badge b-plan">規劃中・待三讀</span><h3>政策規劃｜八年千億不是只補助 AI</h3>
<p>官方方案寫的是，未來 8 年加碼投入 1,000 億元，對象是全國 171.6 萬家中小微企業，占全體企業 98.9%，裡面包含 102.9 萬家微型店家。方案的正式名稱是「支持及壯大中小微企業方案」。</p>
<p>五大策略是數位轉型、淨零轉型、通路發展、群聚共榮、新創拔尖。AI 導入只是其中一部分，不要把整個方案看成只補助 AI。對象母體這麼大，也不等於全部企業都會導入 AI。每家公司要做的事不一樣，先看自己缺的是哪一塊。</p>
<p><a href="{PLAN_EY[1]}" target="_blank" rel="noopener">{esc(PLAN_EY[0])}</a><br><a href="{PLAN[1]}" target="_blank" rel="noopener">{esc(PLAN[0])}</a></p></div>
<div class="panel"><span class="badge b-plan">規劃中・待三讀</span><h3>修法進度｜還沒全面實施</h3>
<p>行政院 12/2 說明，修法草案仍待立法院三讀後全面實施。立法院經濟委員會 12/16–17 排審。之後的公開報導指出，經濟委員會 12 月 16 日初審，行政院版 30 條照案通過，部分條文保留交黨團協商。</p>
<p>所以現在看到的是規劃和草案方向。還沒公告的資格和申請期間，不要自己先猜，等官方公告再說。</p>
<p><a href="progress.html">查看修法進度時間軸</a><br><a href="{DRAFT_EY[1]}" target="_blank" rel="noopener">{esc(DRAFT_EY[0])}</a></p></div>
<div class="panel"><span class="badge b-closed">已截止</span><span class="badge b-proc">採購預告非補助</span><h3>企業申請｜先分清楚哪個能申請</h3>
<p>115 年度中小微企業 AI 輔導，企業申請已截止。116 年度 AI 輔導計畫頁是政府採購預告，不是企業補助申請。</p>
<p>這兩個很容易看錯。看到 116 年度就以為能申請，其實那是採購預告。企業要申請，要等新的申請公告。</p>
<p><a href="{AI115[1]}" target="_blank" rel="noopener">{esc(AI115[0])}</a><br><a href="{PROCURE[1]}" target="_blank" rel="noopener">{esc(PROCURE[0])}</a></p></div>
</div>
<div class="panel" style="margin-top:16px"><span class="badge b-now">現在可用</span><h3>現有服務｜現在可以先做的查詢</h3>
<p>SME AI 資源平台可協助盤點需求，並銜接輔導資源。想做 AI 導入的企業主，可以先去盤點自己需要什麼。</p>
<p>經濟部中小及新創企業署（負責中小企業政策與服務的政府單位）的業務消息列表，可追蹤新申請公告。服務專線 0800-280-280。先查清楚再等公告，比較不會白忙一場。</p>
<p><a href="{SMEAI[1]}" target="_blank" rel="noopener">{esc(SMEAI[0])}</a>　<a href="{NEWSLIST[1]}" target="_blank" rel="noopener">{esc(NEWSLIST[0])}</a></p></div>
"""

strat_html = []
for key, name, desc in STRATS:
    lis = []
    for p in PROGRAMS:
        if key in p[2]:
            st = status_of(p)
            lis.append(f'<li>{prog_link(p[0])} <span class="status {status_class(st)}">{esc(st)}</span></li>')
    strat_html.append(f'<div class="strat" id="s-{key}"><h3>{esc(name)}</h3><p>{esc(desc)}</p><ul class="plist">{"".join(lis)}</ul></div>')

need_buttons = "".join(f'<button type="button" class="need" data-need="{k}" aria-pressed="false">{esc(n.replace("（新增）",""))}</button>' for k, n, _ in STRATS)

status_values = []
for p in PROGRAMS:
    s = status_of(p)
    if s not in status_values:
        status_values.append(s)

cards_html = "\n".join(card(p) for p in PROGRAMS)
faq_html = "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in FAQ)
check_html = "".join(f"<li>{esc(c)}</li>" for c in CHECKLIST)

n_open = sum(1 for p in PROGRAMS if status_class(status_of(p)) == "open")

ld_index = {
  "@context": "https://schema.org",
  "@graph": [
    {"@type": "WebSite", "@id": SITE + "#site", "name": NAME, "alternateName": FULL, "url": SITE, "inLanguage": "zh-Hant-TW",
     "description": DESC, "publisher": {"@id": SITE + "#org"}, "dateModified": UPDATED},
    {"@type": "Organization", "@id": SITE + "#org", "name": "仁禾資訊管理", "url": SITE, "email": "tommyliu2009@gmail.com"},
    {"@type": "CollectionPage", "@id": SITE + "#page", "url": SITE, "name": FULL, "isPartOf": {"@id": SITE + "#site"}, "inLanguage": "zh-Hant-TW",
     "mainEntity": {"@type": "ItemList", "numberOfItems": len(PROGRAMS), "itemListElement": [
        {"@type": "ListItem", "position": n + 1, "name": title_of(p), "url": f"{SITE}programs/{p[0]}.html"} for n, p in enumerate(PROGRAMS)]}},
    {"@type": "FAQPage", "@id": SITE + "#faq", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]},
  ],
}

index = head(FULL, DESC, SITE, ld_index) + f"""<body>
{header("")}
<main id="top">
<div class="hero"><div class="wrap">
<h1>中小微補助王</h1>
<p>中小微企業八年千億方案公布了，企業主現在能做什麼？本站先把政策規劃、現有服務、企業申請三件事分清楚，再依五大策略整理中小微企業目前可以申請或了解的補助、貸款與輔導資源。</p>
<div class="stats">
<div class="stat"><b>1,000 億元</b><span>未來 8 年加碼投入</span></div>
<div class="stat"><b>171.6 萬家</b><span>全國中小微企業</span></div>
<div class="stat"><b>{len(PROGRAMS)}</b><span>收錄補助、貸款與輔導（項）</span></div>
<div class="stat"><b>{n_open}</b><span>目前開放或受理中（項）</span></div>
</div>
<form id="hero-search" role="search">
<label for="hero-q" style="position:absolute;left:-9999px">搜尋補助</label>
<input type="search" id="hero-q" placeholder="輸入關鍵字，例如：SBIR、單店、碳健檢、貸款">
<button type="submit">搜尋</button>
</form>
</div></div>

<section id="whitepaper" style="padding:22px 0 0"><div class="wrap">
<div class="wpbanner"><div><h2>新發布：《2026中小企業白皮書》重點</h2><p>經濟部中小及新創企業署 2026 年 12 月 29 日發布。2025 年中小企業有 173.9 萬家，就業人數 922.4 萬人，銷售額 32.4 兆元。本站整理關鍵數據、調查發現，以及企業主可以對應的補助資源。</p></div><a class="btn guide" href="whitepaper-2026.html">閱讀白皮書重點</a></div>
</div></section>

<section id="three"><div class="wrap">
<h2>先把三件事分清楚：政策規劃、現有服務、企業申請</h2>
<p class="lead">八年千億方案目前仍在修法程序中。看資訊時先確認它屬於哪一類，比較不會把規劃或採購預告誤認為可以申請的補助。</p>
{three_html}
</div></section>

<section id="strategy" class="alt"><div class="wrap">
<h2>五大策略與目前可對應的補助資源</h2>
<p class="lead">以下策略說明引自行政院「支持及壯大中小微企業方案」。各策略下方列出補助王已收錄、方向相近的既有計畫；這些是現行計畫，不等於八年千億方案上路後的新補助。狀態依補助王 {CHECKED} 資料。</p>
<div class="strat-grid">{"".join(strat_html)}</div>
</div></section>

<section id="now"><div class="wrap">
<h2>企業主現在能做什麼</h2>
<ol class="check">{check_html}</ol>
</div></section>

<section id="check" class="alt"><div class="wrap">
<h2>需求自查：先看自己缺的是哪一塊</h2>
<p class="lead">點選你最想改善的方向，下方會列出相關的補助、貸款與輔導資源。</p>
<div class="check-grid" role="group" aria-label="需求方向">{need_buttons}</div>
<div id="need-result" aria-live="polite">請先點選一個方向。</div>
<noscript><p>未啟用 JavaScript 時，請直接使用下方補助查詢的策略篩選。</p></noscript>
</div></section>

<section id="list"><div class="wrap">
<h2>補助查詢</h2>
<p class="lead">可依策略、狀態與關鍵字篩選。點選計畫名稱可進入完整指南頁。</p>
<div class="filters">
<label for="f-strat">五大策略<select id="f-strat"><option value="">全部策略</option>{"".join(f'<option value="{k}">{esc(n.replace("（新增）",""))}</option>' for k, n, _ in STRATS)}</select></label>
<label for="f-status">狀態<select id="f-status"><option value="">全部狀態</option>{"".join(f'<option value="{esc(s)}">{esc(s)}</option>' for s in status_values)}</select></label>
<label for="f-q">關鍵字<input type="search" id="f-q" placeholder="例如：服務業、製造業、貸款"></label>
<button type="button" class="reset" id="f-reset">清除條件</button>
</div>
<p id="count" aria-live="polite"></p>
<div class="grid">
{cards_html}
</div>
<p id="empty">沒有符合條件的項目，請清除條件再試。</p>
</div></section>

<section id="progress" class="alt"><div class="wrap">
<h2>修法進度</h2>
<p>「中小企業發展條例」修正草案將更名為「中小微企業轉型升級發展條例」。立法院經濟委員會 12 月 16 日初審後，部分條文保留交黨團協商，尚未三讀。</p>
<p><a class="btn guide" href="progress.html">查看完整修法進度時間軸</a></p>
</div></section>

<section id="faq"><div class="wrap">
<h2>常見問題</h2>
{faq_html}
</div></section>

<section id="sources" class="alt"><div class="wrap">
<h2>資料來源</h2>
<ul>
<li><a href="{PLAN[1]}" target="_blank" rel="noopener">{esc(PLAN[0])}</a></li>
<li><a href="{PLAN_EY[1]}" target="_blank" rel="noopener">{esc(PLAN_EY[0])}</a></li>
<li><a href="{DRAFT_EY[1]}" target="_blank" rel="noopener">{esc(DRAFT_EY[0])}</a></li>
<li><a href="{DRAFT_SME[1]}" target="_blank" rel="noopener">{esc(DRAFT_SME[0])}</a></li>
<li><a href="{LY_IVOD[1]}" target="_blank" rel="noopener">{esc(LY_IVOD[0])}</a></li>
<li><a href="{CNA_REVIEW[1]}" target="_blank" rel="noopener">{esc(CNA_REVIEW[0])}</a></li>
<li><a href="{PROCURE[1]}" target="_blank" rel="noopener">{esc(PROCURE[0])}</a></li>
<li><a href="{SMEAI[1]}" target="_blank" rel="noopener">{esc(SMEAI[0])}</a></li>
<li><a href="{NEWSLIST[1]}" target="_blank" rel="noopener">{esc(NEWSLIST[0])}</a></li>
<li><a href="whitepaper-2026.html">2026 中小企業白皮書重點</a>（整理自<a href="{WP_NEWS[1]}" target="_blank" rel="noopener">{esc(WP_NEWS[0])}</a>）</li>
<li><a href="https://www.subsidyking.tw/" target="_blank" rel="noopener">補助王</a>：各計畫的補助王詳情頁連結列在各張卡片與指南頁。</li>
</ul>
<p class="small">本站資料核對日：{CHECKED}。</p>
</div></section>

<section id="sisters"><div class="wrap">
<h2>姐妹站導覽</h2>
<div class="sisters">
<a href="https://www.subsidyking.tw/"><strong>補助王</strong><span>中央與地方補助總查詢</span></a>
<a href="https://web12.subsidyking.tw/"><strong>長青樂齡補助王</strong><span>長青樂齡族群補助總整理</span></a>
<a href="https://web33.subsidyking.tw/"><strong>高齡自主學習補助網</strong><span>高齡自主學習團體補助</span></a>
<a href="https://home.subsidyking.tw/"><strong>網站總覽</strong><span>仁禾資訊管理網站一覽</span></a>
</div>
</div></section>
</main>
{FOOTER}
<script>
(function(){{
  var cards = Array.prototype.slice.call(document.querySelectorAll('.grant'));
  var fs = document.getElementById('f-strat'), fst = document.getElementById('f-status'), fq = document.getElementById('f-q');
  var count = document.getElementById('count'), empty = document.getElementById('empty');
  function apply(){{
    var s = fs.value, st = fst.value, q = fq.value.trim().toLowerCase();
    var shown = 0;
    cards.forEach(function(c){{
      var ok = (!s || c.dataset.strat.split('|').indexOf(s) >= 0) && (!st || c.dataset.status === st) && (!q || c.dataset.search.toLowerCase().indexOf(q) >= 0);
      c.hidden = !ok;
      if (ok) shown++;
    }});
    count.textContent = '符合條件：' + shown + ' 項（共 ' + cards.length + ' 項）';
    empty.style.display = shown ? 'none' : 'block';
  }}
  [fs, fst].forEach(function(el){{ el.addEventListener('change', apply); }});
  fq.addEventListener('input', apply);
  document.getElementById('f-reset').addEventListener('click', function(){{ fs.value=''; fst.value=''; fq.value=''; document.getElementById('hero-q').value=''; apply(); }});
  document.getElementById('hero-search').addEventListener('submit', function(e){{
    e.preventDefault();
    fs.value=''; fst.value='';
    fq.value = document.getElementById('hero-q').value;
    apply();
    document.getElementById('list').scrollIntoView();
  }});
  var names = {json.dumps({k: n.replace("（新增）", "") for k, n, _ in STRATS}, ensure_ascii=False)};
  var result = document.getElementById('need-result');
  document.querySelectorAll('button.need').forEach(function(b){{
    b.addEventListener('click', function(){{
      var k = b.dataset.need;
      document.querySelectorAll('button.need').forEach(function(x){{ x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); }});
      var items = cards.filter(function(c){{ return c.dataset.strat.split('|').indexOf(k) >= 0; }});
      var html = '<strong>「' + names[k] + '」相關資源 ' + items.length + ' 項：</strong><ul>';
      items.forEach(function(c){{
        var a = c.querySelector('h3 a');
        var st = c.querySelector('.status');
        html += '<li><a href="' + a.getAttribute('href') + '">' + a.textContent + '</a>（' + st.textContent + '）</li>';
      }});
      html += '</ul><p class="small">狀態依補助王資料整理，申請前請以主辦機關最新公告為準。</p>';
      result.innerHTML = html;
    }});
  }});
{JS_FONT}
  apply();
}})();
</script>
</body>
</html>
"""
open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(index)

# ---------------- 修法進度 ----------------
TIMELINE = [
 ("2026 年 9 月 10 日", "行政院第 4020 次院會", "經濟部提出「支持及壯大中小微企業方案」專案報告。方案將原「中小微多元振興計畫」全面升級並法制化，預計未來 8 年由政府加碼投入 1,000 億元預算。同日經濟部預告「中小企業發展條例」修正草案。", [PLAN]),
 ("2026 年 10 月 8 日", "行政院院會通過草案", "行政院會通過經濟部擬具之「中小企業發展條例」修正草案，法案名稱修正為「中小微企業轉型升級發展條例」，函請立法院審議。", [DRAFT_EY, DRAFT_SME]),
 ("2026 年 12 月 2 日", "行政院說明", "行政院 12/2 說明，修法草案仍待立法院三讀後全面實施。", []),
 ("2026 年 12 月 16 日至 17 日", "立法院經濟委員會排審", "立法院經濟委員會第 11 次全體委員會議排審「中小企業發展條例修正草案」等 14 案，議程載明 12 月 16 日及 12 月 17 日二天一次會。", [LY_IVOD]),
 ("2026 年 12 月 16 日", "委員會初審", "中央社報導，經濟委員會初審通過「中小企業發展條例修正草案」：行政院版草案 30 條照案通過，8 條保留，另保留台灣民眾黨團提案 2 條，後續提報院會討論並交由黨團協商。保留條文涉及基金財源、研發投資抵減、轉型升級投資抵減、融資授信、加薪租稅優惠、施行日期等。", [CNA_REVIEW]),
 ("2026 年 12 月 29 日", "《2026中小企業白皮書》發布", "經濟部中小及新創企業署舉辦《2026中小企業白皮書》發布記者會。白皮書以 2025 年統計呈現中小企業家數、就業、銷售額與出口額，並依五大策略說明政策方向。新聞稿再次提到「中小企業發展條例」修法與更名，但白皮書發布不代表修法已完成。重點整理見本站<a href='whitepaper-2026.html'>2026 中小企業白皮書重點</a>。", [WP_NEWS, WP_DL]),
 ("目前狀態", "尚未三讀", "截至 2026 年 12 月 29 日，未查到三讀通過的公開消息。還沒公告的資格和申請期間，不要自己先猜，等官方公告再說。", []),
]
tl = "".join(
    f'<li><div class="when">{esc(w)}｜{esc(t)}</div><p>{esc(txt)}</p>' +
    ("".join(f'<p><a href="{u}" target="_blank" rel="noopener">{esc(l)}</a></p>' for l, u in srcs)) + '</li>'
    for w, t, txt, srcs in TIMELINE)
prog_url = SITE + "progress.html"
prog_title = "八年千億方案修法進度時間軸｜中小微補助王"
prog_desc = "整理中小微企業八年千億方案與「中小微企業轉型升級發展條例」草案的修法進度：行政院院會、12 月 2 日說明、立法院經濟委員會 12 月 16 日至 17 日審查與初審結果。"
ld_prog = {"@context": "https://schema.org", "@graph": [
  {"@type": "Article", "headline": "八年千億方案修法進度時間軸", "description": prog_desc, "inLanguage": "zh-Hant-TW", "dateModified": UPDATED,
   "mainEntityOfPage": prog_url, "author": {"@type": "Organization", "name": "仁禾資訊管理"}, "publisher": {"@type": "Organization", "name": "仁禾資訊管理"}},
  {"@type": "BreadcrumbList", "itemListElement": [
    {"@type": "ListItem", "position": 1, "name": NAME, "item": SITE},
    {"@type": "ListItem", "position": 2, "name": "修法進度", "item": prog_url}]}]}
progress = head(prog_title, prog_desc, prog_url, ld_prog) + f"""<body>
{header("")}
<main class="wrap narrow">
<p class="crumb"><a href="index.html">首頁</a> ／ 修法進度</p>
<h1>八年千億方案修法進度時間軸</h1>
<p class="meta"><span class="badge b-plan">規劃中・待三讀</span>　資料核對日：{CHECKED}</p>
<p>中小微企業八年千億方案要配合「中小企業發展條例」修正，修正後更名為「中小微企業轉型升級發展條例」。以下依時間列出公開進度，之後有新進度時會在這裡更新。</p>
<ol class="timeline">{tl}</ol>
<div class="callout">現在看到的是規劃和草案方向。還沒公告的資格和申請期間，不要自己先猜，等官方公告再說。新公告可到<a href="{NEWSLIST[1]}" target="_blank" rel="noopener">{esc(NEWSLIST[0])}</a>追蹤。</div>
<p><a class="btn guide" href="index.html#three">回首頁看三件事分清楚</a> <a class="btn guide" href="whitepaper-2026.html">閱讀 2026 中小企業白皮書重點</a></p>
</main>
{FOOTER}
<script>(function(){{{JS_FONT}}})();</script>
</body>
</html>
"""
open(os.path.join(HERE, "progress.html"), "w", encoding="utf-8").write(progress)

# ---------------- 指南頁 ----------------
def ul(lines):
    return "<ul>" + "".join(f"<li>{esc(x)}</li>" for x in lines) + "</ul>" if lines else ""

def local_guide():
    rows = []
    for i in LOCAL_IDS:
        r = rec(i)
        county = r["name"].replace("115年度", "").split("地方型SBIR")[0]
        king = f'<a href="{BK.format(i)}" target="_blank" rel="noopener">補助王詳情頁</a>' if r["page"] else ""
        off = f'<a href="{esc(r["url"])}" target="_blank" rel="noopener">官方公告</a>'
        rows.append(f'<tr><td data-label="縣市">{esc(county)}</td><td data-label="115 年度截止">{esc(deadline_text(r))}</td><td data-label="摘要">{esc(r["summary"])}</td><td data-label="連結">{king}　{off}</td></tr>')
    return f"""<div class="tablewrap"><table><thead><tr><th>縣市</th><th>115 年度截止</th><th>摘要</th><th>連結</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>
<p>臺北市未辦地方型 SBIR，以 <a href="taipei-siti.html">臺北市產業發展獎勵補助計畫（SITI）</a>取代。</p>"""

LOCAL = {
 "intro": "地方型 SBIR（地方產業創新研發推動計畫）由各縣市政府辦理，協助設籍當地的中小企業投入創新研發。各縣市的主題、補助上限與收件方式不同。",
 "why": "補助王資料顯示，各縣市地方型 SBIR 每年約在上半年公告並收件，115 年度截止日介於 3 月底至 7 月中，屬於每年辦理的計畫。",
 "who": ["設籍各該縣市之中小企業（各縣市規定不同）。"],
 "limits": ["補助王收錄的 20 個縣市 115 年度計畫皆已截止，多數註明 116 年度尚未公告。", "部分縣市限定產業主題，例如雲林縣限農產品加工、紡織、文創、工業 4.0。"],
 "money": ["多個縣市的個別申請上限為 100 萬元，聯合或共同申請上限 200 萬元；實際金額依各縣市公告。"],
 "schedule": ["115 年度各縣市截止日見下表。", "116 年度時程依各縣市政府公告；補助王所列的下次時程多為依往年推估。"],
 "steps": ["確認企業設籍的縣市。", "查看該縣市 115 年度公告，了解主題與規定。", "留意該縣市政府 116 年度公告。"],
 "docs": ["應備文件依各縣市申請須知。"],
 "impl": [],
 "faq": [["地方型 SBIR 現在可以申請嗎？", "補助王收錄的 20 個縣市 115 年度計畫皆已截止，116 年度尚未公告。"], ["臺北市要去哪裡申請？", "臺北市未辦地方型 SBIR，以臺北市產業發展獎勵補助計畫（SITI）取代。"]],
 "contact": ["各縣市政府承辦單位，聯絡方式見各縣市官方公告。"],
}

TOC = [("intro", "計畫簡介與定位"), ("who", "補助對象與申請資格"), ("money", "補助額度、經費項目與自籌規定"),
       ("time", "週期性申請時程與提前準備節奏"), ("steps", "申請步驟與必備文件清單"), ("cases", "辦理重點"),
       ("faq", "常見問題"), ("contact", "承辦窗口與資料來源")]

os.makedirs(os.path.join(HERE, "programs"), exist_ok=True)

def render_guide(p):
    slug = p[0]
    d = LOCAL if slug == "local-sbir" else GUIDES[slug]
    url = f"{SITE}programs/{slug}.html"
    t = title_of(p)
    title = f"{t}｜申請資格、補助額度、時程與步驟｜{NAME}"
    desc = f"{t}完整指南：計畫定位、申請資格、額度與自籌、申請時程、步驟與文件、辦理重點、常見問題與承辦窗口。"
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "Article", "@id": url + "#article", "headline": t, "description": desc, "inLanguage": "zh-Hant-TW",
         "dateModified": UPDATED, "mainEntityOfPage": url, "author": {"@type": "Organization", "name": "仁禾資訊管理"},
         "publisher": {"@type": "Organization", "name": "仁禾資訊管理"}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": NAME, "item": SITE},
            {"@type": "ListItem", "position": 2, "name": t, "item": url}]},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in d["faq"]]},
    ]}
    toc = "".join(f'<li><a href="#{i}">{n}</a></li>' for i, n in TOC)
    st = status_of(p)
    parts = []
    parts.append(f'<section class="block" id="intro"><h2>1. 計畫簡介與定位</h2><p>{esc(d["intro"])}</p><p><strong>辦理節奏：</strong>{esc(d["why"])}</p><p>對應策略：{esc("、".join(STRAT_NAME[s].replace("（新增）","") for s in p[2]))}</p></section>')
    lim = f'<p><strong>排除或限制條件</strong></p>{ul(d["limits"])}' if d["limits"] else ""
    parts.append(f'<section class="block" id="who"><h2>2. 補助對象與申請資格</h2>{ul(d["who"])}{lim}</section>')
    parts.append(f'<section class="block" id="money"><h2>3. 補助額度、經費項目與自籌規定</h2>{ul(d["money"])}<p>金額與比率如有年度調整，依當年度主辦機關公告為準。</p></section>')
    parts.append(f'<section class="block" id="time"><h2>4. 週期性申請時程與提前準備節奏</h2><p>目前狀態：<span class="status {status_class(st)}">{esc(st)}</span></p>{ul(d["schedule"])}</section>')
    parts.append(f'<section class="block" id="steps"><h2>5. 申請步驟與必備文件清單</h2><ol>{"".join(f"<li>{esc(x)}</li>" for x in d["steps"])}</ol><p><strong>必備文件</strong></p>{ul(d["docs"])}</section>')
    c = [f'<section class="block" id="cases"><h2>6. 辦理重點</h2>']
    if slug == "local-sbir":
        c.append(local_guide())
    if d["impl"]:
        c.append(ul(d["impl"]))
    elif slug != "local-sbir":
        c.append("<p>本次整理未找到可公開核對的個案成果，因此不列未經查證的案例。申請前請以主辦機關公告的申請須知為準。</p>")
    c.append("</section>")
    parts.append("".join(c))
    parts.append(f'<section class="block" id="faq"><h2>7. 常見問題</h2>' + "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in d["faq"]) + "</section>")
    srcs = king_links(p) + official_links(p)
    sl = "".join(f'<a class="btn {"king" if "補助王" in l else "official"}" href="{esc(u)}" target="_blank" rel="noopener">{esc(l)}</a>' for u, l in srcs)
    note = '<p class="note">補助王資料庫收錄此法規，無獨立詳情頁，改附官方條文。</p>' if slug in ("youth-loan", "sme-loan") else ""
    parts.append(f'<section class="block" id="contact"><h2>8. 承辦窗口與資料來源</h2>{ul(d["contact"])}<div class="links">{sl}</div>{note}</section>')
    same = [x for x in PROGRAMS if x[0] != slug and set(x[2]) & set(p[2])][:4]
    rel = "".join(f'<a href="{x[0]}.html">{esc(title_of(x))}</a>' for x in same)
    parts.append(f'<section class="block" id="related"><h2>相關計畫</h2><div class="related">{rel}</div></section>')
    page = head(title, desc, url, ld, icon="../favicon.svg") + f"""<body>
{header("../")}
<main class="wrap narrow">
<p class="crumb"><a href="../index.html">首頁</a> ／ <a href="../index.html#list">補助查詢</a> ／ 計畫指南</p>
<h1>{esc(t)}</h1>
<p class="meta">主辦機關：{esc(org_of(p))}　｜　資料核對日：{CHECKED}</p>
<nav class="toc" aria-label="本頁目錄"><strong>本頁內容</strong><ol>{toc}</ol></nav>
{"".join(parts)}
<p class="meta">本頁整理自補助王資料庫與主管機關公開資料，僅供參考，非政府官方網站。規定可能調整，申請前請以主辦機關最新公告為準。</p>
</main>
{FOOTER}
<script>(function(){{{JS_FONT}}})();</script>
</body>
</html>
"""
    return page

for p in PROGRAMS:
    open(os.path.join(HERE, "programs", p[0] + ".html"), "w", encoding="utf-8").write(render_guide(p))


# ===== 2026 中小企業白皮書（GB-118 加入）=====
WP_LIST = ("中企署：歷年中小企業白皮書", "https://www.sme.gov.tw/list-tw-2345")
WP_CNA = ("中央社：中小微企業扛8成就業機會，經部盼AI紅利外溢帶動升級", "https://www.cna.com.tw/news/afe/202612290116.aspx")
WP_RTI = ("中央廣播電臺：2026中小企業白皮書出爐，經部：助產業升級轉型、導入AI解缺工", "https://www.rti.org.tw/news?uid=3&pid=1060250")
WP_UPDATED = "2026-12-30"
WP_CHECKED = "2026 年 12 月 30 日"
wp_url = SITE + "whitepaper-2026.html"
wp_title = "2026 中小企業白皮書重點｜關鍵數據、主要發現與企業主現在能做什麼｜" + NAME
wp_desc = ("整理經濟部中小及新創企業署 2026 年 12 月 29 日發布的《2026中小企業白皮書》：2025 年中小企業家數、就業、銷售額與出口額等關鍵數據，"
           "AI、數位與淨零轉型的調查發現，五大策略的政策方向，以及中小微企業主現在可以對應的補助與輔導資源。")

def pl(slug):
    st = status_of(by_slug[slug])
    return f'{prog_link(slug)}<span class="status {status_class(st)}">{esc(st)}</span>'

wp_stats = [
    ("173.9 萬家", "2025 年中小企業家數", "占全體企業 98.85%，較 2024 年成長 1.4%"),
    ("922.4 萬人", "2025 年中小企業就業人數", "占全國就業人數 79.34%，近 8 成"),
    ("32.4 兆元", "2025 年中小企業銷售額", "占全體企業銷售額 50.41%，年增 4.27%"),
    ("3.8 兆元", "2025 年中小企業出口額", "較 2024 年成長 19.3%"),
    ("80.08%", "服務業部門家數占比", "批發及零售業最多，占 44.21%"),
    ("51.3 萬家", "經營 20 年以上的中小企業", "占 29.49%，顯示長期經營的韌性"),
]
wp_stats_html = "".join(f'<div class="wpstat"><b>{esc(a)}</b><span>{esc(b)}</span><small>{esc(c)}</small></div>' for a, b, c in wp_stats)

wp_findings = [
    ("營運回溫，但展望審慎", "營運觀測調查中，中小企業營運觀測總指數和上一季相比，由第 1 次調查的 47.6 升到第 2 次的 51.3，站上 50 的榮枯線。兩次調查的景氣展望總指數分別是 50.7 與 50.2，白皮書形容業者對未來維持審慎樂觀。服務業（52.7、51.8）比製造業（48.5、47.8）樂觀。"),
    ("製造業怕成本與訂單，服務業缺工", "中小型製造業的首要挑戰是成本上升與競爭壓力，兩次調查都約有 8 成填答；市場與訂單面向由 53.2% 升到 61.6%。中小型服務業以人力短缺或人事成本上升最突出，由 63.5% 升到 72.1%。"),
    ("成本轉嫁不易", "在「臺灣中小微企業現況與輔導需求調查」（回收 2,346 份有效問卷）中，原物料價格上漲是受訪企業認為對獲利衝擊最大的成本項目；59% 的受訪企業表示無法轉嫁成本，或只能轉嫁 5% 以內。"),
    ("數位化程度因規模而異", "36.0% 的受訪中小微企業已進入數位優化或數位轉型階段。微型與小型企業仍以試算表等基礎工具記錄營運資料為主，分別占 60.0% 與 58.6%；中型企業則有 83.4% 已使用管理資訊系統或串接不同系統的資料。"),
    ("AI 多用在行銷與客服", "已使用 AI 工具的企業中，訂閱生成式 AI 是最常見的方式，占 74.4%；最常見的應用場景是行銷銷售或客戶服務，占 63.2%。"),
    ("淨零以節能與碳盤查為優先", "已將淨零措施導入營運，或正在測試、研發的比例，中型企業為 27.6%，小型企業 5.6%，微型企業 2.6%。考慮採行淨零措施的企業中，最常被提到的是節能服務與碳盤查。"),
    ("高科技供應鏈的門檻在技術", "受訪企業中，5.9% 已直接或間接參與高科技供應鏈，另有 2% 尚未進入但有高度意願。回答對接門檻的 143 家業者中，42% 指出技術精度與製程能力不足，37.8% 反映缺乏相關領域的知識與專業。"),
]
wp_findings_html = "".join(f'<div class="panel"><h3>{esc(t)}</h3><p>{esc(x)}</p></div>' for t, x in wp_findings)

wp_policy = [
    ("數位轉型", f"白皮書指出，未來數位轉型政策會在既有的診斷輔導與工具導入基礎上，進一步深化到 AI 技術開發、驗證與產業應用，並依企業數位成熟度提供不同程度的支持，同時降低 AI 算力取得門檻。可先參考：{pl('digital-tools')}、{pl('single-store')}、{pl('cloud-ai')}。"),
    ("淨零轉型", f"未來會深化減碳健檢診斷與實地訪廠，擴大支持汰換節能設備，並新增「轉型設備投資抵減」與「接軌國際供應鏈」兩個面向。草案中的轉型設備投資抵減門檻為 25 萬元，仍待修法完成。可先參考：{pl('carbon-check')}、{pl('lowcarbon')}、{pl('esco')}、{pl('power-equipment')}。"),
    ("通路發展", f"從深化在地經濟與拓展海外市場兩方面著手，未來推動在地加值、農企業協助與品牌培力；修法草案也新增通路布建的法源依據。可先參考：{pl('overseas-channel')}、{pl('overseas-market')}。"),
    ("群聚共榮", f"協助傳統產業切入高科技供應鏈，推動「以大帶小」技術升級，並對進駐產業園區或聚落的中小微企業提供租金、管理費減免或優惠。可先參考：{pl('citd')}、{pl('cross-rd')}。"),
    ("新創拔尖", f"修法草案增訂新創企業培育專章，白皮書第三篇也以專章說明新創拔尖的現行作法與未來方向。可先參考：{pl('startup-empower')}。"),
]
wp_policy_html = "".join(f'<div class="strat"><h3>{esc(t)}</h3><p>{x}</p></div>' for t, x in wp_policy)

wp_actions = [
    f"先確認自己的數位程度。還在用紙本或試算表記帳、接單的，可以從基礎工具開始，例如 {pl('digital-tools')}；已經有管理系統的，再考慮串接資料或導入 AI。",
    f"想用 AI 的，先從行銷、客服這類最常見的場景試起，也可以到 <a href=\"{SMEAI[1]}\" target=\"_blank\" rel=\"noopener\">{esc(SMEAI[0])}</a> 盤點需求。製造業可參考 {pl('cloud-ai')}，店家可參考 {pl('single-store')}。",
    f"電費或客戶的減碳要求讓你有壓力，可以先做碳健檢或節能診斷，例如 {pl('carbon-check')}、{pl('lowcarbon')}，或了解 {pl('power-equipment')}。",
    f"缺工或缺人才的，可了解員工訓練輔導：{pl('small-hr')}、{pl('hr-upgrade')}。",
    f"想開發新客源或海外市場的，可參考 {pl('overseas-channel')}、{pl('overseas-market')}；需要資金周轉的，可了解 {pl('sme-loan')}。",
    "白皮書是統計與政策說明，不是補助申請公告。修法草案仍待立法院完成程序，新的申請資格與期間請以主管機關公告為準。",
]
wp_actions_html = "".join(f"<li>{x}</li>" for x in wp_actions)

ld_wp = {"@context": "https://schema.org", "@graph": [
  {"@type": "Article", "@id": wp_url + "#article", "headline": "2026 中小企業白皮書重點", "description": wp_desc, "inLanguage": "zh-Hant-TW",
   "datePublished": WP_UPDATED, "dateModified": WP_UPDATED, "mainEntityOfPage": wp_url,
   "author": {"@type": "Organization", "name": "仁禾資訊管理"}, "publisher": {"@type": "Organization", "name": "仁禾資訊管理"},
   "about": {"@type": "Report", "name": "2026中小企業白皮書", "datePublished": "2026-12-29",
             "publisher": {"@type": "GovernmentOrganization", "name": "經濟部中小及新創企業署"}, "url": WP_DL[1]},
   "citation": [WP_NEWS[1], WP_DL[1], WP_CNA[1]]},
  {"@type": "BreadcrumbList", "itemListElement": [
    {"@type": "ListItem", "position": 1, "name": NAME, "item": SITE},
    {"@type": "ListItem", "position": 2, "name": "2026 中小企業白皮書重點", "item": wp_url}]}]}

whitepaper = head(wp_title, wp_desc, wp_url, ld_wp) + f"""<body>
{header("")}
<main class="wrap narrow">
<p class="crumb"><a href="index.html">首頁</a> ／ 2026 中小企業白皮書重點</p>
<h1>2026 中小企業白皮書重點</h1>
<p class="meta"><span class="badge b-now">2026 年 12 月 29 日發布</span>　資料核對日：{WP_CHECKED}</p>
<p>經濟部中小及新創企業署在 2026 年 12 月 29 日舉辦《2026中小企業白皮書》發布記者會。《中小企業白皮書》從 1992 年起每年編印，記錄我國中小微企業的發展與挑戰，也整理政府的政策作法與成果。這一頁把白皮書和官方新聞稿中可以核對的重點整理出來，並對應到本站收錄的補助與輔導資源。</p>

<section class="block" id="info"><h2>發布資訊</h2>
<dl>
<dt>發布日期</dt><dd>2026 年 12 月 29 日（發布記者會）</dd>
<dt>發布機關</dt><dd>經濟部中小及新創企業署</dd>
<dt>統計年度</dt><dd>白皮書中的企業家數、就業、銷售額與出口額，是 2025 年的統計資料。</dd>
<dt>全書架構</dt><dd>共三篇。第一篇看國內外環境與企業營運表現；第二篇用 2026 年度的抽樣調查掌握營運現況、輔導需求與輔導成效；第三篇說明數位轉型、淨零轉型、通路發展、群聚共榮、新創拔尖與配套措施。</dd>
<dt>哪裡取得</dt><dd><a href="{WP_DL[1]}" target="_blank" rel="noopener">{esc(WP_DL[0])}</a>，可下載白皮書全文、目錄、各篇與附錄。</dd>
</dl></section>

<section class="block" id="stats"><h2>關鍵數據（2025 年統計）</h2>
<div class="wpstats">{wp_stats_html}</div>
<p class="note">資料來源：《2026中小企業白皮書》第一篇第二章與中企署 12 月 29 日新聞稿。家數、銷售額與出口額整理自財政部營業稅資料，就業人數整理自行政院主計總處人力資源調查。</p>
<div class="callout">本站首頁寫的「全國 171.6 萬家中小微企業」，是八年千億方案公布時引用的數字。對照白皮書的統計表，2024 年中小企業家數是 171 萬 5,528 家，約 171.6 萬家；白皮書公布的 2025 年家數是 173.9 萬家。兩個數字的統計年度不同，並不衝突。</div>
</section>

<section class="block" id="findings"><h2>主要發現</h2>
<p>白皮書的調查顯示，不同規模的業者在 AI、數位應用與淨零轉型的進度不一樣，中型企業的導入比例高於還在基礎階段的小微型企業，所以輔導資源需要分階段投入。</p>
<div class="wpgrid">{wp_findings_html}</div>
</section>

<section class="block" id="policy"><h2>政策方向與五大策略</h2>
<p>白皮書第三篇依五大策略說明政府的現行作法與未來方向。經濟部在 2026 年 9 月提出「支持及壯大中小微企業方案」，在原本的數位轉型、淨零轉型、通路發展之外，新增群聚共榮與新創拔尖，並規劃未來 8 年加碼投入 1,000 億元。同步推動的「中小企業發展條例」修法，將更名為「中小微企業轉型升級發展條例」，目前仍待立法院完成程序。</p>
<div class="strat-grid">{wp_policy_html}</div>
<p>據中央社與中央廣播電臺報導，發布記者會上經濟部表示會和勞動部協調增加製造業外籍移工的來源，並輔導服務業進行雙軸轉型、善用 AI，以因應缺工缺才。</p>
</section>

<section class="block" id="meaning"><h2>對企業主的意義：現在能做什麼</h2>
<ol class="check">{wp_actions_html}</ol>
<p><a class="btn guide" href="index.html#list">到首頁補助查詢，依策略與狀態篩選</a> <a class="btn guide" href="progress.html">查看修法進度時間軸</a></p>
</section>

<section class="block" id="sources"><h2>資料來源</h2>
<ul>
<li><a href="{WP_NEWS[1]}" target="_blank" rel="noopener">{esc(WP_NEWS[0])}</a></li>
<li><a href="{WP_DL[1]}" target="_blank" rel="noopener">{esc(WP_DL[0])}</a></li>
<li><a href="{WP_LIST[1]}" target="_blank" rel="noopener">{esc(WP_LIST[0])}</a></li>
<li><a href="{WP_CNA[1]}" target="_blank" rel="noopener">{esc(WP_CNA[0])}</a></li>
<li><a href="{WP_RTI[1]}" target="_blank" rel="noopener">{esc(WP_RTI[0])}</a></li>
</ul>
<p class="note">本頁整理自上述公開資料，僅供參考。數字如與主管機關最新發布內容不同，以主管機關為準。</p>
</section>
</main>
{FOOTER}
<script>(function(){{{JS_FONT}}})();</script>
</body>
</html>
"""
open(os.path.join(HERE, "whitepaper-2026.html"), "w", encoding="utf-8").write(whitepaper)
# ===== 白皮書結束 =====

# ---------------- 其他檔案 ----------------
urls = [SITE, prog_url, wp_url] + [f"{SITE}programs/{p[0]}.html" for p in PROGRAMS]
sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
sm += [f"  <url><loc>{u}</loc><lastmod>{WP_UPDATED if u in (SITE, prog_url, wp_url) else UPDATED}</lastmod></url>" for u in urls]
sm.append("</urlset>")
open(os.path.join(HERE, "sitemap.xml"), "w", encoding="utf-8").write("\n".join(sm) + "\n")
open(os.path.join(HERE, "robots.txt"), "w", encoding="utf-8").write(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}sitemap.xml\n")
lines = [f"# {NAME}", "", f"> {DESC}", "",
         "- 八年千億方案正式名稱：支持及壯大中小微企業方案。未來 8 年加碼投入 1,000 億元，對象全國 171.6 萬家中小微企業（占全體企業 98.9%），含 102.9 萬家微型店家。",
         "- 五大策略：數位轉型、淨零轉型、通路發展、群聚共榮、新創拔尖。",
         "- 修法進度：立法院經濟委員會 2026 年 12 月 16 日初審，尚未三讀。",
         f"- 收錄補助、貸款與輔導：{len(PROGRAMS)} 項，每項有完整指南頁。", "",
         "## 頁面", f"- [首頁]({SITE})：三件事分清楚、五大策略、企業主現在能做什麼、需求自查、補助查詢、常見問題",
         f"- [修法進度時間軸]({prog_url})",
         f"- [2026 中小企業白皮書重點]({wp_url})：中企署 2026 年 12 月 29 日發布。2025 年中小企業 173.9 萬家（占全體企業 98.85%）、就業 922.4 萬人（占 79.34%）、銷售額 32.4 兆元、出口額 3.8 兆元（年增 19.3%）。", "", "## 計畫完整指南"]
for p in PROGRAMS:
    lines.append(f"- [{title_of(p)}]({SITE}programs/{p[0]}.html)（{org_of(p)}，{status_of(p)}）")
lines += ["", "## 姐妹站", "- [補助王](https://www.subsidyking.tw/)", "- [長青樂齡補助王](https://web12.subsidyking.tw/)",
          "- [高齡自主學習補助網](https://web33.subsidyking.tw/)", "- [網站總覽](https://home.subsidyking.tw/)", "", "維護：仁禾資訊管理", ""]
open(os.path.join(HERE, "llms.txt"), "w", encoding="utf-8").write("\n".join(lines))
open(os.path.join(HERE, "favicon.svg"), "w", encoding="utf-8").write(
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="12" fill="#12355b"/>'
    '<rect x="12" y="30" width="40" height="22" rx="3" fill="#ffffff"/><path d="M24 30v-6a4 4 0 0 1 4-4h8a4 4 0 0 1 4 4v6" fill="none" stroke="#ffffff" stroke-width="4"/>'
    '<rect x="12" y="38" width="40" height="4" fill="#f6c56b"/></svg>\n')
open(os.path.join(HERE, ".nojekyll"), "w").write("")
print("built", HOST, "programs", len(PROGRAMS), "open", n_open, "urls", len(urls))
