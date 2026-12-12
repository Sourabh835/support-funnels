from playwright.sync_api import sync_playwright
import json, time

BASE = "https://sourabh835.github.io/support-funnels/dating/"
IPHONE = "Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1"
ANDROID = "Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Mobile Safari/537.36"
PC = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
V = ["apple", "peacock-charge", "peacock-login", "hbo-charge", "hbo-login"]
rows = []

time.sleep(75)
with sync_playwright() as pw:
    b = pw.chromium.launch()
    for dev, ua, w, h, mob in [("iPhone", IPHONE, 390, 844, True), ("Android", ANDROID, 412, 915, True), ("PC", PC, 1440, 900, False)]:
        print(f"\n== {dev} ==")
        for v in V:
            ctx = b.new_context(viewport={"width": w, "height": h}, user_agent=ua, device_scale_factor=2 if mob else 1, is_mobile=mob, has_touch=mob)
            pg = ctx.new_page(); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.goto(f"{BASE}?popup={v}&debug=1&delay=99", wait_until="domcontentloaded")
            pg.wait_for_timeout(1500)
            cards = pg.locator("#grid .pc").count()
            pg.evaluate("()=>window.LeadPopup.open(true)"); pg.wait_for_timeout(900)
            d = pg.evaluate("""()=>{const wr=document.querySelector('.lp-wrap'),al=document.querySelector('.lp-al'),
              t=document.querySelector('.lp-al-t'),lg=document.querySelector('.lp-al-logo img'),
              btn=document.querySelector('.lp-btn.pri'),cd=document.querySelector('.lp-wrap .lp-ban');
              const r=al?al.getBoundingClientRect():null, b=cd?cd.getBoundingClientRect():null;
              return {on:!!wr&&wr.classList.contains('on'),title:t?t.textContent:'',logo:lg?lg.naturalWidth:0,
                tel:btn?btn.getAttribute('href'):'',ay:r?Math.round(r.y):0,ah:r?Math.round(r.height):0,
                bw:b?Math.round(b.width):0,vh:innerHeight,vw:innerWidth,btns:document.querySelectorAll(".lp-btn").length,sec:document.querySelectorAll(".lp-btn.sec").length};}""")
            centered = abs(d["ay"] + d["ah"] / 2 - d["vh"] / 2) <= d["vh"] * 0.12
            print(f"  {v:15s} on={d['on']} cards={cards} logo={d['logo']}px tel={d['tel']} center={centered} banner={d['bw']}px btns={d['btns']} errs={errs}")
            rows.append(dict(dev=dev, cardv=v, **d, cards=cards, centered=centered, errs=errs))
            ctx.close()
    b.close()

bad = [r for r in rows if not r["on"] or r["cards"] != 12 or r["errs"] or not r["centered"] or not r["tel"].startswith("tel:") or r["btns"] != 1]
print(f"\nlive rows={len(rows)} problems={len(bad)}")
for r in bad:
    print("  PROBLEM", r["dev"], r["cardv"], r["on"], r["cards"], r["centered"], r["errs"], r["btns"])
open("_live.json", "w").write(json.dumps(rows, indent=1))
