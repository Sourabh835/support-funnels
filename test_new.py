import asyncio, os, sys
from playwright.async_api import async_playwright

BASE = "file:///C:/Users/Sourabh%20Antil/Desktop/support-funnels"
OUT = r"C:\Users\Sourabh Antil\Desktop\support-funnels\shots"
os.makedirs(OUT, exist_ok=True)

IPHONE = {"viewport": {"width": 390, "height": 844}, "device_scale_factor": 3, "is_mobile": True, "has_touch": True,
          "user_agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1"}
DESK = {"viewport": {"width": 1440, "height": 900}}

results = []
def ok(name, cond, extra=""):
    results.append((name, bool(cond), extra))

async def run():
    async with async_playwright() as p:
        b = await p.chromium.launch()

        # ---------- DATING (iPhone) ----------
        ctx = await b.new_context(**IPHONE)
        pg = await ctx.new_page()
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto(BASE + "/dating/index.html?debug=1")
        await pg.wait_for_timeout(900)
        cards = await pg.locator("#grid .pc").count()
        ok("dating: profile cards", cards >= 8, f"{cards} cards")
        await pg.screenshot(path=OUT + "/dating_top.png")
        await pg.locator("#grid .pc").first.click()
        await pg.wait_for_timeout(900)
        vis = await pg.locator(".lp-wrap.on").count()
        ok("dating: popup opens on profile click", vis == 1, f"wraps={vis}")
        txt = await pg.locator(".lp-al").inner_text()
        ok("dating: alert says Apple ID", "Apple ID" in txt, txt.replace("\n", " | ")[:90])
        tel = await pg.locator(".lp-btn.pri").get_attribute("href")
        ok("dating: call button tel:", tel and tel.startswith("tel:"), str(tel))
        await pg.screenshot(path=OUT + "/dating_popup.png")
        # later button closes
        await pg.locator(".lp-btn.sec").click()
        await pg.wait_for_timeout(600)
        ok("dating: Later closes popup", await pg.locator(".lp-wrap.on").count() == 0)
        # overflow
        ov = await pg.evaluate("document.documentElement.scrollWidth - window.innerWidth")
        ok("dating: no h-overflow 390", ov <= 1, f"{ov}px")
        ok("dating: no js errors", len(errs) == 0, str(errs)[:80])
        await ctx.close()

        # ---------- STREAMING (iPhone) ----------
        ctx = await b.new_context(**IPHONE)
        pg = await ctx.new_page()
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto(BASE + "/streaming/index.html?debug=1")
        await pg.wait_for_timeout(900)
        n = await pg.locator("#grid .card").count()
        ok("stream: show cards", n == 12, f"{n}")
        await pg.screenshot(path=OUT + "/stream_top.png")
        # peacock card
        await pg.locator('.card[data-p="pc"]').first.click()
        await pg.wait_for_timeout(900)
        ok("stream: popup opens", await pg.locator(".lp-wrap.on").count() == 1)
        t = await pg.locator(".lp-al").inner_text()
        ok("stream: Peacock brand", "Peacock" in t, t.replace("\n", " | ")[:80])
        await pg.screenshot(path=OUT + "/stream_popup_peacock.png")
        await pg.locator(".lp-btn.sec").click()
        await pg.wait_for_timeout(400)
        # hulu
        await pg.locator('.card[data-p="hu"]').first.click()
        await pg.wait_for_timeout(800)
        t = await pg.locator(".lp-al").inner_text()
        ok("stream: Hulu brand switches", "Hulu" in t, t.replace("\n", " | ")[:80])
        await pg.screenshot(path=OUT + "/stream_popup_hulu.png")
        await pg.locator(".lp-btn.sec").click()
        await pg.wait_for_timeout(400)
        # hbo
        await pg.locator('.card[data-p="mx"]').first.click()
        await pg.wait_for_timeout(800)
        t = await pg.locator(".lp-al").inner_text()
        ok("stream: HBO brand switches", "HBO Max" in t, t.replace("\n", " | ")[:80])
        await pg.screenshot(path=OUT + "/stream_popup_hbo.png")
        await pg.locator(".lp-btn.sec").click()
        await pg.wait_for_timeout(300)
        # chip filter
        await pg.locator('.chip[data-filter="hu"]').click()
        await pg.wait_for_timeout(400)
        visn = await pg.locator("#grid .card:visible").count()
        ok("stream: Hulu chip filters grid", visn == 4, f"{visn} visible")
        await pg.screenshot(path=OUT + "/stream_filter.png")
        ov = await pg.evaluate("document.documentElement.scrollWidth - window.innerWidth")
        ok("stream: no h-overflow 390", ov <= 1, f"{ov}px")
        ok("stream: no js errors", len(errs) == 0, str(errs)[:80])
        await ctx.close()

        # ---------- DESKTOP ----------
        ctx = await b.new_context(**DESK)
        pg = await ctx.new_page()
        await pg.goto(BASE + "/dating/index.html?debug=1")
        await pg.wait_for_timeout(800)
        await pg.screenshot(path=OUT + "/dating_desktop.png", full_page=False)
        await pg.locator("#grid .pc").first.click()
        await pg.wait_for_timeout(800)
        ok("desktop dating: popup opens", await pg.locator(".lp-wrap.on").count() == 1)
        await pg.screenshot(path=OUT + "/dating_desktop_popup.png")
        await ctx.close()

        ctx = await b.new_context(**DESK)
        pg = await ctx.new_page()
        await pg.goto(BASE + "/streaming/index.html?debug=1")
        await pg.wait_for_timeout(800)
        await pg.screenshot(path=OUT + "/stream_desktop.png")
        await pg.locator('.card[data-p="pc"]').first.click()
        await pg.wait_for_timeout(800)
        ok("desktop stream: iOS-only, no popup on desktop", await pg.locator(".lp-wrap.on").count() == 0)
        await pg.screenshot(path=OUT + "/stream_desktop_popup.png")
        await ctx.close()

        await b.close()

    fails = [r for r in results if not r[1]]
    for n, c, e in results:
        print(("PASS " if c else "FAIL ") + n + ("  [" + e + "]" if e else ""))
    print(f"\n{len(results)-len(fails)} passed, {len(fails)} failed")
    sys.exit(1 if fails else 0)

asyncio.run(run())
