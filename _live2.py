from playwright.sync_api import sync_playwright
import time

BASE = "https://sourabh835.github.io/support-funnels/dating/"
IPHONE = "Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1"
ANDROID = "Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Mobile Safari/537.36"
PC = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
VAR = ["apple", "peacock-charge", "peacock-login", "hbo-charge", "hbo-login"]
p = f = 0
def ok(c, l):
    global p, f
    if c: p += 1
    else: f += 1; print("  FAIL", l)

with sync_playwright() as pw:
    b = pw.chromium.launch()
    for dev, ua, w, h in [("iPhone", IPHONE, 390, 844), ("Android", ANDROID, 412, 915), ("PC", PC, 1440, 900)]:
        for v in VAR:
            ctx = b.new_context(viewport={"width": w, "height": h}, user_agent=ua, device_scale_factor=2,
                                is_mobile=(dev != "PC"), has_touch=(dev != "PC"))
            pg = ctx.new_page(); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.goto(f"{BASE}?popup={v}&debug=1&delay=99", wait_until="domcontentloaded")
            pg.wait_for_timeout(900)
            ok(pg.evaluate("()=>document.querySelectorAll('#grid .pc').length") == 12, f"{dev}/{v} 12 cards")
            pg.evaluate("()=>window.LeadPopup.open(true)")
            pg.wait_for_timeout(500)
            early = pg.evaluate("()=>{const a=document.querySelector('.lp-al');return getComputedStyle(a).opacity}")
            pg.wait_for_timeout(2000)
            st = pg.evaluate("""()=>{const a=document.querySelector('.lp-al'),r=a.getBoundingClientRect();
              return {al:getComputedStyle(a).opacity, x:document.querySelectorAll('.lp-x').length,
                      sec:document.querySelectorAll('.lp-btn.sec').length,
                      btn:document.querySelectorAll('.lp-btn').length,
                      tel:document.querySelector('.lp-btn.pri').getAttribute('href'),
                      logo:(()=>{const i=document.querySelector('.lp-al-logo img');return i?i.naturalWidth:0})(),
                      w:Math.round(r.width), h:Math.round(r.height)};}""")
            ok(float(early) < 0.2, f"{dev}/{v}: alert hidden at 0.5s ({early})")
            ok(float(st["al"]) > 0.9, f"{dev}/{v}: alert visible after 2s")
            ok(st["x"] == 0 and st["sec"] == 0 and st["btn"] == 1, f"{dev}/{v}: 1 button, no X/no Not now")
            ok(st["tel"].startswith("tel:+1"), f"{dev}/{v}: tel link")
            ok(st["logo"] > 0 if v != "apple" else True, f"{dev}/{v}: brand logo")
            ok(not errs, f"{dev}/{v}: no JS errors {errs}")
            ctx.close()

    # production timing: 10s fixed, bina click
    ctx = b.new_context(viewport={"width": 390, "height": 844}, user_agent=IPHONE, device_scale_factor=2, is_mobile=True, has_touch=True)
    pg = ctx.new_page()
    pg.goto(BASE + "?popup=peacock-charge&debug=1", wait_until="domcontentloaded")
    pg.wait_for_timeout(1000)
    pg.evaluate("()=>window.scrollTo(0, document.body.scrollHeight*0.5)")
    t0 = time.time(); seen = None
    for _ in range(40):
        pg.wait_for_timeout(500)
        if pg.evaluate("()=>{const w=document.querySelector('.lp-wrap');return !!w&&w.classList.contains('on')}"):
            seen = round(time.time() - t0, 1); break
    print("live auto popup at", seen, "sec (target 10)")
    ok(seen is not None and 9.0 <= seen <= 12.0, f"auto delay ~10s (got {seen})")
    pg.wait_for_timeout(2500)
    pg.screenshot(path="shots/live_final_alert.png")
    ctx.close(); b.close()

print(f"live: {p} passed, {f} failed")
