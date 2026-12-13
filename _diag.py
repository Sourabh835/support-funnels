from playwright.sync_api import sync_playwright

IP = ("Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 "
      "(KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1")
AND = ("Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) "
       "Chrome/126.0.0.0 Mobile Safari/537.36")
WPC = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
       "Chrome/126.0.0.0 Safari/537.36")


def run(b, ua, url, label, mobile=True):
    vp = {"width": 390, "height": 844} if mobile else {"width": 1440, "height": 900}
    ctx = b.new_context(user_agent=ua, viewport=vp)
    p = ctx.new_page()
    p.goto(url, wait_until="domcontentloaded")
    p.wait_for_timeout(1200)
    p.evaluate("()=>window.scrollTo(0,900)")
    p.wait_for_timeout(400)
    p.evaluate("()=>window.scrollTo(0,1800)")
    got = None
    for i in range(40):
        p.wait_for_timeout(500)
        if p.evaluate("()=>!!document.querySelector('.lp-wrap.on')"):
            got = (i + 1) * 0.5
            break
    print("%-28s popup=%s" % (label, ("YES @%.1fs" % got) if got else "NO (45s+)"))
    ctx.close()


with sync_playwright() as pw:
    b = pw.chromium.launch()
    run(b, IP, "https://heartlines.live/dating/?debug=1", "iPhone /dating/ no param")
    run(b, AND, "https://heartlines.live/dating/?debug=1", "Android /dating/ no param")
    run(b, WPC, "https://heartlines.live/dating/?debug=1", "WinPC /dating/ no param", mobile=False)
    run(b, WPC, "https://heartlines.live/dating/?popup=peacock-charge", "WinPC ?popup=peacock", mobile=False)
    b.close()
