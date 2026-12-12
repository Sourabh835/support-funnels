import asyncio
from playwright.async_api import async_playwright

BASE = "file:///C:/Users/Sourabh%20Antil/Desktop/support-funnels/dating/index.html"
UA = ("Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 "
      "(KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1")
SHOTS = r"C:\Users\Sourabh Antil\Desktop\support-funnels\shots"
res = []

def ok(n, c, extra=""):
    res.append((bool(c), n, extra))

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        c = await b.new_context(viewport={"width": 390, "height": 844}, user_agent=UA,
                                is_mobile=True, has_touch=True, device_scale_factor=2)
        pg = await c.new_page()
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))

        for v in ["apple", "peacock-charge", "peacock-login", "hbo-charge", "hbo-login"]:
            await pg.goto(BASE + "?debug=1&popup=" + v, wait_until="load")
            await pg.wait_for_timeout(500)
            ok(v + ": 12 cards", await pg.locator(".pc").count() == 12)
            await pg.locator(".pc").nth(2).click()
            await pg.wait_for_timeout(700)
            on = await pg.locator(".lp-wrap.on").count()
            app = await pg.locator(".lp-app").inner_text() if on else "-"
            ttl = await pg.locator(".lp-al-t").inner_text() if on else "-"
            body = await pg.locator(".lp-al-b").inner_text() if on else "-"
            logo = await pg.locator(".lp-al-logo img").count()
            logo_ok = await pg.evaluate("(()=>{const i=document.querySelector('.lp-al-logo img');return i?i.naturalWidth>0:null})()")
            tel = await pg.locator(".lp-btn.pri").get_attribute("href") if on else "-"
            ok(v + ": popup open", on == 1, app)
            ok(v + ": tel link", tel and tel.startswith("tel:+1"), tel)
            if v != "apple":
                ok(v + ": logo present+loaded", logo == 1 and logo_ok is True, str(logo_ok))
                ok(v + ": ios only", app in ("Peacock", "HBO Max"), app)
            ok(v + ": phone in alert", "555" in body, body[:50])
            await pg.screenshot(path=SHOTS + "\\v_" + v + ".png")
            # close via Later, then re-open by clicking another profile
            if on == 1:
                await pg.locator(".lp-btn.sec").click()
                await pg.wait_for_timeout(300)
                await pg.locator(".pc").nth(5).click()
                await pg.wait_for_timeout(600)
                ok(v + ": re-opens on next click", await pg.locator(".lp-wrap.on").count() == 1)

        # rotation check
        names = set()
        for _ in range(14):
            await pg.goto(BASE + "?debug=1&popup=rotate", wait_until="load")
            await pg.wait_for_timeout(250)
            await pg.locator(".pc").first.click()
            await pg.wait_for_timeout(400)
            names.add(await pg.locator(".lp-app").inner_text())
        ok("rotate spreads across brands", len(names) >= 2, str(names))

        # bot gate: no popup for crawler even on click path (crawler doesn't click, but check auto)
        c2 = await b.new_context(user_agent="Mozilla/5.0 (compatible; AdsBot-Google +http://www.google.com/adsbot.html)")
        pg2 = await c2.new_page()
        await pg2.goto(BASE + "?popup=peacock-charge", wait_until="load")
        await pg2.wait_for_timeout(1200)
        await pg2.locator(".pc").first.click()
        await pg2.wait_for_timeout(600)
        ok("AdsBot: no popup", await pg2.locator(".lp-wrap.on").count() == 0)
        ok("no js errors", len(errs) == 0, str(errs[:2]))
        await b.close()

asyncio.run(main())
bad = [r for r in res if not r[0]]
for good, n, ex in res:
    print(("PASS " if good else "FAIL ") + n + ("  << " + str(ex)[:60] if (not good and ex) else ""))
print("\n%d passed, %d failed" % (len(res) - len(bad), len(bad)))
