"""crypto/index.html — multi-device funnel test (Playwright)."""
import asyncio, os
from playwright.async_api import async_playwright

F = "file:///" + os.path.abspath("crypto/index.html").replace("\\", "/")
IOS = "Mozilla/5.0 (iPhone; CPU iPhone OS 18_2 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.2 Mobile/15E148 Safari/604.1"
AND = "Mozilla/5.0 (Linux; Android 15; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/132.0.0.0 Mobile Safari/537.36"
WIN = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/132.0.0.0 Safari/537.36"
BOT = "Mozilla/5.0 (compatible; AdsBot-Google (+http://www.google.com/adsbot.html))"

CASES = [
    ("ios  human",   IOS, 390, 844, True,  ""),
    ("android human", AND, 412, 915, True, ""),
    ("win  human",   WIN, 1440, 900, False, ""),
    ("ios  usdt",    IOS, 390, 844, True,  "&coin=usdt"),
]
fails = 0
async def main():
    global fails
    async with async_playwright() as pw:
        br = await pw.chromium.launch()
        # humans: 5s no-move = hidden, then move = shown, then stays 20s
        for name, ua, w, h, m, q in CASES:
            c = await br.new_context(viewport={"width": w, "height": h}, user_agent=ua, is_mobile=m, has_touch=m)
            p = await c.new_page(); await p.goto(F + "?" + q.lstrip("&")); await p.wait_for_timeout(6200)
            before = await p.evaluate("document.getElementById('locker').classList.contains('on') || getComputedStyle(document.getElementById('locker')).display !== 'none'")
            await p.mouse.move(w / 2, h / 2); await p.mouse.move(w / 2 + 40, h / 2 + 30)
            await p.wait_for_timeout(900)
            after = await p.evaluate("document.getElementById('locker').classList.contains('on')")
            await p.wait_for_timeout(4000)
            still = await p.evaluate("document.getElementById('locker').classList.contains('on')")
            ovf = await p.evaluate("document.documentElement.scrollWidth - innerWidth")
            num = await p.evaluate("document.body.innerText.includes('555-0199')")
            ok = (not before) and after and still and ovf <= 0 and num
            fails += 0 if ok else 1
            print(f"{name:14} {'PASS' if ok else 'FAIL'}  hidden_before={before=='0'} shown_after_move={after} stays={still} overflow={ovf}px number={num}")
            await c.close()
        # bots
        for ua, tag in [(BOT, "adsbot"), ("Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)", "googlebot"),
                        ("Mozilla/5.0 (compatible; bingbot/2.0; +http://www.bing.com/bingbot.htm)", "bingbot")]:
            c = await br.new_context(viewport={"width": 1440, "height": 900}, user_agent=ua)
            p = await c.new_page(); await p.goto(F); await p.wait_for_timeout(900)
            shown = await p.evaluate("document.getElementById('locker').classList.contains('on')")
            spin = await p.evaluate("getComputedStyle(document.getElementById('spin')).display")
            txt = await p.evaluate("document.body.innerText.slice(0,40).replace(/\\n/g,' ')")
            ok = (not shown) and spin == "none"
            fails += 0 if ok else 1
            print(f"bot {tag:12} {'PASS' if ok else 'FAIL'}  locker={shown} spinner={spin}  head=\"{txt}\"")
            await c.close()
        await br.close()
    print("\nFAILED:", fails)
asyncio.run(main())
