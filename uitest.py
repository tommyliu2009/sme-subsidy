import sys, json, glob, os
from playwright.sync_api import sync_playwright
base = sys.argv[1].rstrip("/") + "/"
tag = sys.argv[2] if len(sys.argv) > 2 else "local"
pages = ["", "progress.html"] + sorted("programs/" + os.path.basename(p) for p in glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "programs", "*.html")))
res = {}
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome", headless=True)
    for name, vp in (("pc", {"width": 1280, "height": 900}), ("mobile", {"width": 390, "height": 844})):
        out = {"pages": {}, "problems": []}
        pg = b.new_page(viewport=vp)
        errs = []
        pg.on("console", lambda m: errs.append("console:" + m.text) if m.type == "error" else None)
        pg.on("pageerror", lambda e: errs.append("pageerror:" + str(e)))
        for path in pages:
            errs.clear()
            resp = pg.goto(base + path, wait_until="networkidle", timeout=60000)
            pg.wait_for_timeout(300)
            hs = pg.evaluate("document.documentElement.scrollWidth > document.documentElement.clientWidth + 1")
            st = resp.status if resp else None
            out["pages"][path or "index"] = {"status": st, "hscroll": hs, "errors": list(errs)}
            if st != 200 or hs or errs:
                out["problems"].append(path or "index")
        # homepage interactions
        pg.goto(base, wait_until="networkidle")
        vis = lambda: pg.locator(".grant:visible").count()
        out["total"] = pg.locator(".grant").count()
        pg.select_option("#f-strat", "netzero")
        out["strat_netzero"] = vis()
        pg.select_option("#f-strat", "")
        pg.select_option("#f-status", "已截止")
        out["status_closed"] = vis()
        pg.select_option("#f-status", "")
        pg.fill("#f-q", "貸款")
        out["search_貸款"] = vis()
        pg.fill("#f-q", "zzzzqqq")
        out["empty_shown"] = pg.locator("#empty").is_visible()
        pg.click("#f-reset")
        out["after_reset"] = vis()
        pg.fill("#hero-q", "SBIR")
        pg.click("#hero-search button")
        pg.wait_for_timeout(500)
        out["hero_SBIR"] = vis()
        pg.click("#f-reset")
        pg.locator("button.need[data-need=startup]").click()
        out["need_startup_items"] = pg.locator("#need-result li").count()
        pg.locator("details").first.locator("summary").click()
        out["faq_open"] = pg.locator("details").first.get_attribute("open") is not None
        base_font = pg.evaluate("getComputedStyle(document.body).fontSize")
        pg.click("#fontbtn")
        out["font"] = [base_font, pg.evaluate("getComputedStyle(document.body).fontSize")]
        pg.click("#fontbtn")
        out["ad"] = pg.locator(".ad").inner_text()
        out["badges"] = pg.locator(".badge").all_inner_texts()
        pg.evaluate("window.scrollTo(0,0)")
        pg.screenshot(path=f"shot_{tag}_{name}.png", full_page=False)
        pg.screenshot(path=f"shot_{tag}_{name}_full.png", full_page=True)
        pg.goto(base + "programs/local-sbir.html", wait_until="networkidle")
        pg.screenshot(path=f"shot_{tag}_{name}_local.png", full_page=True)
        res[name] = out
    b.close()
print(json.dumps(res, ensure_ascii=False, indent=1))
