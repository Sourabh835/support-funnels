# -*- coding: utf-8 -*-
"""Final acceptance suite: 5 variants x 3 devices + fullscreen/centering + stray-click + auto-arm."""
import os, sys, pathlib
from playwright.sync_api import sync_playwright

BASE = "file:///" + str(pathlib.Path("dating/index.html").resolve()).replace("\\", "/")
OUT = pathlib.Path("shots"); OUT.mkdir(exist_ok=True)

IPHONE = "Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1"
ANDROID = "Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Mobile Safari/537.36"
PC = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"

VARIANTS = ["apple", "peacock-charge", "peacock-login", "hbo-charge", "hbo-login"]
p = f = 0; fails = []

def ok(cond, label):
    global p, f
    if cond: p += 1; print("  PASS", label)
    else: f += 1; fails.append(label); print("  FAIL", label)

def newpage(b, ua, w, h, mobile=True):
    ctx = b.new_context(viewport={"width": w, "height": h}, user_agent=ua,
                        device_scale_factor=2, is_mobile=mobile, has_touch=mobile)
    pg = ctx.new_page(); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    return ctx, pg, errs

def rect(pg, sel):
    return pg.evaluate("""(s)=>{const e=document.querySelector(s);if(!e)return null;const r=e.getBoundingClientRect();
      return {x:r.x,y:r.y,w:r.width,h:r.height};}""", sel)

with sync_playwright() as pw:
    b = pw.chromium.launch()

    # ---------- A. har variant x har device ----------
    for devname, ua, w, h in [("iPhone", IPHONE, 390, 844), ("Android", ANDROID, 412, 915), ("PC", PC, 1440, 900)]:
        print(f"\n== {devname} ==")
        for v in VARIANTS:
            ctx, pg, errs = newpage(b, ua, w, h, mobile=(devname != "PC"))
            pg.goto(f"{BASE}?popup={v}&debug=1")
            pg.wait_for_timeout(500)
            pg.evaluate("()=>window.LeadPopup.open(true)"); pg.wait_for_timeout(700)
            vis = pg.evaluate("()=>{const w=document.querySelector('.lp-wrap');return w&&w.classList.contains('on')}")
            title = pg.evaluate("()=>{const t=document.querySelector('.lp-al-t');return t?t.textContent:''}")
            logo = pg.evaluate("()=>{const i=document.querySelector('.lp-al-logo img');return i?(i.complete&&i.naturalWidth):0}")
            tel = pg.evaluate("()=>{const a=document.querySelector('.lp-btn.pri');return a?a.getAttribute('href'):''}")
            rw, ra = rect(pg, ".lp-wrap"), rect(pg, ".lp-al")
            covers = bool(rw) and rw["w"] >= w - 1 and rw["h"] >= h - 1
            centered = bool(ra) and abs((ra["y"] + ra["h"] / 2) - h / 2) <= h * 0.12
            inside = bool(ra) and ra["y"] >= -1 and ra["y"] + ra["h"] <= h + 1
            ok(vis and title, f"{v}: popup opens ({title!r})")
            ok(covers, f"{v}: overlay covers full viewport {rw and (round(rw['w']), round(rw['h']))}")
            ok(centered and inside, f"{v}: alert centered+fits {ra and (round(ra['y']), round(ra['h']))}")
            ok(logo > 0 if v != "apple" else True, f"{v}: brand logo rendered ({logo}px)")
            ok(tel.startswith("tel:+1"), f"{v}: tel link {tel}")
            btns = pg.evaluate("()=>document.querySelectorAll('.lp-btn').length")
            sec = pg.evaluate("()=>document.querySelectorAll('.lp-btn.sec').length")
            ok(btns == 1 and sec == 0, f"{v}: only ONE button (Call Now), no 'Not now' ({btns})")
            ok(not errs, f"{v}: no JS errors {errs}")
            if devname != "PC" or v == "apple":
                pg.screenshot(path=str(OUT / f"f_{devname.lower()}_{v}.png"))
            # close -> overlay gone, page scrollable again
            pg.click(".lp-x"); pg.wait_for_timeout(300)
            ok(not pg.evaluate("()=>document.querySelector('.lp-wrap').classList.contains('on')"),
               f"{v}: 'x' closes")
            ok(pg.evaluate("()=>document.documentElement.style.overflow===''"), f"{v}: scroll restored")
            ctx.close()

    # ---------- B. click trigger khatam: profile/CTA click par popup nahi ----------
    print("\n== click trigger removed ==")
    for devname, ua, w, h in [("iPhone", IPHONE, 390, 844), ("Android", ANDROID, 412, 915), ("PC", PC, 1440, 900)]:
        ctx, pg, errs = newpage(b, ua, w, h, mobile=(devname != "PC"))
        pg.goto(f"{BASE}?popup=peacock-charge&debug=1&delay=99")   # auto door hai, click ka test
        pg.wait_for_timeout(500)
        pg.click("#grid .pc"); pg.wait_for_timeout(400)
        pg.click("#findBtn"); pg.wait_for_timeout(400)
        vis = pg.evaluate("()=>{const w=document.querySelector('.lp-wrap');return !!w&&w.classList.contains('on')}")
        ok(not vis, f"{devname}: profile/CTA click se popup NAHI khulta")
        ok(not errs, f"{devname}: no JS errors {errs}")
        ctx.close()

    # ---------- B2. stray click: koi random click par popup/fullscreen nahi ----------
    print("\n== stray click on PC + Android ==")
    for devname, ua, w, h in [("PC", PC, 1440, 900), ("Android", ANDROID, 412, 915)]:
        ctx, pg, errs = newpage(b, ua, w, h, mobile=(devname == "Android"))
        pg.goto(f"{BASE}?popup=rotate&debug=1")  # rotate on desktop = iOS gate -> popup nahi
        pg.wait_for_timeout(400)
        pg.click("h1"); pg.wait_for_timeout(300)
        fs = pg.evaluate("()=>!!(document.fullscreenElement||document.webkitFullscreenElement)")
        vis = pg.evaluate("()=>{const w=document.querySelector('.lp-wrap');return !!w&&w.classList.contains('on')}")
        ok(not fs, f"{devname}: header click -> no stray fullscreen")
        ok(not vis, f"{devname}: header click -> no stray popup")
        ok(not errs, f"{devname}: no JS errors {errs}")
        ctx.close()

    # ---------- C. auto-arm (8s -> yahan delay=1) ----------
    print("\n== auto arm (no click) ==")
    for devname, ua, w, h in [("iPhone", IPHONE, 390, 844), ("Android", ANDROID, 412, 915), ("PC", PC, 1440, 900)]:
        ctx, pg, errs = newpage(b, ua, w, h, mobile=(devname != "PC"))
        pg.goto(f"{BASE}?popup=peacock-charge&debug=1&delay=1")
        pg.evaluate("()=>window.scrollTo(0,document.documentElement.scrollHeight)"); pg.wait_for_timeout(2200)
        vis = pg.evaluate("()=>{const w=document.querySelector('.lp-wrap');return !!w&&w.classList.contains('on')}")
        ok(vis, f"{devname}: popup auto-opens after delay+scroll, bina click")
        pg.screenshot(path=str(OUT / f"auto_{devname.lower()}.png"))
        ctx.close()

    # ---------- D. production gate: rotate par desktop par TV popup nahi ----------
    print("\n== production gate (rotate) ==")
    ctx, pg, _ = newpage(b, PC, 1440, 900, mobile=False)
    pg.goto(f"{BASE}?popup=rotate&debug=0&os=ios&delay=1")
    pg.evaluate("()=>window.scrollTo(0,document.documentElement.scrollHeight)"); pg.wait_for_timeout(1800)
    ok(not pg.evaluate("()=>{const w=document.querySelector('.lp-wrap');return !!w&&w.classList.contains('on')}"),
       "rotate+os=ios on PC: TV popup suppressed (iPhone-only)")
    ctx.close()

    b.close()

print(f"\n===== {p} passed, {f} failed =====")
if fails:
    print("FAILED:"); [print(" -", x) for x in fails]
sys.exit(1 if f else 0)
