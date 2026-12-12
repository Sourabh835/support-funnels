from playwright.sync_api import sync_playwright
import pathlib

BASE = "file:///" + str(pathlib.Path("dating/index.html").resolve()).replace("\\", "/")
IPHONE = "Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1"
PC = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
OUT = pathlib.Path("shots"); OUT.mkdir(exist_ok=True)

with sync_playwright() as pw:
    b = pw.chromium.launch()
    for name, ua, w, h, mob in [("iphone", IPHONE, 390, 844, True), ("pc", PC, 1440, 900, False)]:
        ctx = b.new_context(viewport={"width": w, "height": h}, user_agent=ua, device_scale_factor=2,
                            is_mobile=mob, has_touch=mob)
        pg = ctx.new_page()
        pg.goto(BASE + "?popup=peacock-charge&debug=1&delay=99", wait_until="domcontentloaded")
        pg.wait_for_timeout(700)
        pg.evaluate("()=>window.LeadPopup.open(true)")
        pg.wait_for_timeout(1400)
        pg.screenshot(path=str(OUT / f"fs_{name}_msg.png"))
        pg.wait_for_timeout(1200)
        pg.screenshot(path=str(OUT / f"fs_{name}_both.png"))
        ctx.close()
    b.close()
print("done")
