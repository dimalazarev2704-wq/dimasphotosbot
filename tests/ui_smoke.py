"""Click-through check of the app in a real browser (needs Playwright + Chromium). Usage: python3 tests/ui_smoke.py <folder for screenshots>. Not part of the normal t_*.py run."""
import sys, os, asyncio, json, io, time, hmac, hashlib
from urllib.parse import urlencode
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT + "/tests"); sys.path.insert(0, ROOT)
import fake
os.environ.update(BOT_TOKEN="1:x", OWNER_ID="1", GROUP_ID="-100", MONGODB_URI="x", WEBAPP_URL="http://127.0.0.1:8099", HELPER_PIN="11112222", REVIEW_PIN="87654321")
os.chdir(ROOT)
import bot, webapp
from datetime import datetime, timezone, timedelta
from PIL import Image
OUT = sys.argv[1]
def init(uid):
    pairs = {"auth_date": str(int(time.time())), "user": json.dumps({"id": uid, "first_name": "Anna"})}
    check = "\n".join(f"{k}={v}" for k, v in sorted(pairs.items()))
    secret = hmac.new(b"WebAppData", b"1:x", hashlib.sha256).digest()
    pairs["hash"] = hmac.new(secret, check.encode(), hashlib.sha256).hexdigest()
    return urlencode(pairs)
def jpeg(i):
    im = Image.new("RGB", (800, 600 if i % 2 else 1000), ((i * 37) % 255, (i * 91) % 255, (i * 53) % 255)); b = io.BytesIO(); im.save(b, "JPEG"); return b.getvalue()
class FB:
    async def delete_message(s, *a): pass
    async def delete_messages(s, *a): pass
class FakeApp:
    bot = FB(); bot_data = {}
async def main():
    from playwright.async_api import async_playwright
    d = fake.DB(); bot.db = d
    now = datetime.now(timezone.utc)
    d.users.d += [{"_id": 10, "thread_id": 5, "first_name": "Anna", "linked_at": now}]
    d.families.d += [{"_id": "f5", "thread_id": 5, "name": "Smith", "code": "123456"}]
    for i in range(1, 31):
        day = (now - timedelta(days=3 if i <= 18 else 40)).strftime("%Y-%m-%d")
        d.photos.d.append({"message_id": i, "thread_id": 5, "date": day, "loc_id": "p1" if i <= 18 else "p2", "location": "Kerr Lake" if i <= 18 else "City Park",
                           "kind": "photo", "file_id": f"F{i}", "added": now, "w": 800, "h": 600})
    w = webapp.WebApp(bot.WebDeps(FakeApp()))
    async def made(doc, size): return ("image/jpeg", jpeg(doc["message_id"]), True)
    w.made_once = made
    srv = await w.start(8099)
    errs, fails = [], []
    async with async_playwright() as pw:
        br = await pw.chromium.launch()
        ctx = await br.new_context(color_scheme=os.environ.get("SCHEME", "light"), viewport={"width": 390, "height": 844}, device_scale_factor=1, is_mobile=True, has_touch=True)
        await ctx.add_init_script("""
          const stub = () => new Proxy(function(){}, {get:(t,k)=> k==='then'?undefined:(k===Symbol.toPrimitive?()=>'':stub()), apply:()=>stub()});
          window.Telegram = {WebApp: new Proxy({initData: %s, colorScheme:'light', themeParams:{}, platform:'web', version:'8.0', isExpanded:true, viewportHeight:844, initDataUnsafe:{user:{id:10,first_name:'Anna'}}},
             {get:(t,k)=> k in t ? t[k] : stub()})};
        """ % json.dumps(init(10)))
        async def route(r):
            u = r.request.url
            if u.startswith("http://127.0.0.1"): return await r.continue_()
            if "telegram-web-app.js" in u: return await r.fulfill(status=200, content_type="application/javascript", body="")
            return await r.abort()
        await ctx.route("**/*", route)
        pg = await ctx.new_page()
        pg.on("console", lambda m: errs.append(f"{m.type}: {m.text[:160]}") if m.type in ("error",) and "ERR_FAILED" not in m.text and "Failed to load resource" not in m.text else None)
        pg.on("pageerror", lambda e: errs.append("PAGEERROR: " + str(e)[:200]))
        pg.on("requestfailed", lambda r: fails.append(r.url[-60:]) if r.url.startswith("http://127") else None)
        await pg.goto("http://127.0.0.1:8099/app", wait_until="networkidle")
        await pg.wait_for_timeout(1200)
        async def snap(n): await pg.wait_for_timeout(700); await pg.screenshot(path=f"{OUT}/{n}.png")
        async def texts(sel="button, a, .tile, .card, [role=button]"): return await pg.eval_on_selector_all(sel, "e=>e.map(x=>x.innerText.trim().replace(/\\n/g,' / ')).filter(Boolean).slice(0,40)")
        await pg.get_by_role("button", name="English", exact=True).first.click()
        await snap("2-home")
        print("imgs loaded on home:", await pg.evaluate("[...document.images].filter(i=>i.complete&&i.naturalWidth>0).length + '/' + document.images.length"))
        async def tab(name):
            await pg.get_by_text(name, exact=True).last.click(); await snap("3-" + name.lower())
            print(name.upper(), "->", (await pg.inner_text("body"))[:220].replace("\n", " | "))
        await tab("Dates"); await tab("Places"); await tab("All")
        print("grid imgs:", await pg.evaluate("[...document.images].filter(i=>i.complete&&i.naturalWidth>0).length + '/' + document.images.length"))
        # open the first photo, favourite it, next, slideshow, close
        await pg.locator("img").first.click(); await snap("4-viewer")
        print("viewer open:", await pg.locator("text=Favorite").count() > 0)
        await pg.get_by_text("Favorite").first.click(); await snap("5-fav")
        await pg.get_by_text("›").first.click(); await snap("6-next")
        await pg.get_by_text("Slideshow").first.click(); await pg.wait_for_timeout(1500); await snap("7-slideshow")
        await pg.get_by_text("Close").first.click(); await snap("8-closed")
        favs = [f for f in d.favs.d] if hasattr(d, "favs") else []
        print("favourites saved:", favs)
        await tab("Home")
        await pg.get_by_text("EMAIL UPDATES", exact=False).first.click(); await snap("9-email")
        print("EMAIL SCREEN:", (await pg.inner_text("body"))[:300].replace("\n", " | "))
        # desktop width too
        await pg.set_viewport_size({"width": 1280, "height": 800}); await snap("10-desktop")
        print("ERRORS:", errs); print("FAILED REQUESTS:", fails)
        await br.close()
    srv.close()
asyncio.run(main())
