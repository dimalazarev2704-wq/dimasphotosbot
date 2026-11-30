import sys, os, asyncio
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import fake
os.environ.update(BOT_TOKEN="1:x", OWNER_ID="1", GROUP_ID="-100", MONGODB_URI="x", WEBAPP_URL="https://x.dev", OWNER_NAME="Dima", BREVO_API_KEY="k", EMAIL_FROM="me@x.com")
import mailer, bot, webapp
mailer.httpx = object()  # (pretend it's installed)
from datetime import datetime, timezone, timedelta
results = []
def check(name, cond, extra=""):
    results.append((name, bool(cond))); print(("PASS " if cond else "FAIL ") + name + (" " + str(extra) if extra and not cond else ""))
mails = []
async def fake_send(to, subject, text, html, unsub_url=""):
    mails.append({"to": to, "subject": subject, "text": text, "html": html, "unsub": unsub_url}); return True
mailer.send = fake_send
class TG:
    def __init__(s): s.t = []
    async def send_message(s, chat, text, **k): s.t.append((chat, text))
async def main():
    d = fake.DB(); bot.db = d; bot._APP = type("A", (), {"bot": TG()})()
    now = datetime.now(timezone.utc)
    d.families.d += [{"_id": "a", "thread_id": 5, "name": "Smith", "web": "WEBTOKEN12345", "code": "123456"}]
    check("enabled with the settings", mailer.enabled())
    check("clean accepts/rejects", mailer.clean(" Mom@Example.COM ") == "mom@example.com" and not mailer.clean("nope") and not mailer.clean("a@b") and not mailer.clean(None) and not mailer.clean("a b@c.com"))
    r = await mailer.add(d, 5, "Mom@Example.com")
    check("address saved lowercase with a token", isinstance(r, dict) and r["_id"] == "mom@example.com" and len(r["token"]) > 15 and not r["unsub"])
    check("duplicate refused", await mailer.add(d, 5, "mom@example.com") == "dup")
    check("bad refused", await mailer.add(d, 5, "oops") == "bad")
    for i in range(5): await mailer.add(d, 5, f"p{i}@x.com")
    check("limit per family", await mailer.add(d, 5, "extra@x.com") == "full")
    d.emails.d[:] = [x for x in d.emails.d if x["_id"] in ("mom@example.com",)]
    await mailer.add(d, 5, "dad@example.com")
    # hello
    mails.clear(); ok = await mailer.welcome(r, "Dima", "Smith", "https://x.dev/w/WEBTOKEN12345", "123456", "https://t.me/bot", "https://vk.me/club777")
    t = mails[0]["text"]
    check("setup email: website, Telegram, VK, code, unsubscribe", ok and "w/WEBTOKEN12345" in t and "1) On the website" in t and "2) In Telegram: open https://t.me/bot" in t and "3) In VK: open https://vk.me/club777" in t and t.count("123456") == 2 and "/unsub/" in t, t)
    check("links are clickable in the html, without the comma after them", 'href="https://t.me/bot"' in mails[0]["html"] and 'href="https://vk.me/club777"' in mails[0]["html"] and "club777,\"" not in mails[0]["html"] and "Open my photos" in mails[0]["html"])
    check("contact block at the bottom (text and html)", "Contact Dima:" in t and "Email: me@x.com" in t and "Telegram: t.me/dimaspicsbot" in t and "Website: photos.photosfromdima.workers.dev" in t and 'href="mailto:me@x.com"' in mails[0]["html"] and t.index("Contact Dima") < t.index("Unsubscribe"), t)
    h = mails[0]["html"]
    check("banner picture at the bottom, above the unsubscribe line", '<img src="https://photos.photosfromdima.workers.dev/banner.jpg"' in h and h.index("banner.jpg") < h.index("Unsubscribe") and h.index("Contact Dima") < h.index("banner.jpg"), h[-700:])
    mails.clear(); await mailer.welcome(r, "Dima", "Smith", "", "123456", "", ""); check("no VK/Telegram: only the website step", "2)" not in mails[0]["text"] and "/web" in mails[0]["text"])
    # notify
    mails.clear(); n = await mailer.notify(d, [5], "Dima", "new")
    check("new-photos note goes to everyone subscribed", n == 2 and {m["to"] for m in mails} == {"mom@example.com", "dad@example.com"} and "New photos from Dima" in mails[0]["subject"])
    check("each mail has its own unsubscribe", len({m["unsub"] for m in mails}) == 2 and all("/unsub/" in m["unsub"] for m in mails))
    d.families.d.append({"_id": "b", "thread_id": 6, "name": "NoLink"}); r6 = await mailer.add(d, 6, "x@example.com")
    mails.clear(); await mailer.welcome(r6, "Dima", "NoLink", ""); await mailer.notify(d, [6], "Dima", "new")
    check("no private link yet: falls back to the general page", all("https://x.dev/web" in m["text"] for m in mails) and len(mails) == 2 and "This link opens" not in mails[0]["text"], mails)
    d.emails.d[:] = [x for x in d.emails.d if x["tid"] == 5]
    # unsubscribe through the real web handler
    tok = r["token"]
    class Deps:
        def db(s): return d
    srv = webapp.WebApp.__new__(webapp.WebApp); srv.d = Deps()
    srv.route = srv.handle_inner
    resp = await srv.route("GET", f"/unsub/{tok}", {}, b"")
    check("unsub link handled", resp is not None and resp.status == 200 and b"unsubscribed" in resp.body, getattr(resp, "body", None))
    mails.clear(); n = await mailer.notify(d, [5], "Dima", "new")
    check("unsubscribed address not mailed", n == 1 and mails[0]["to"] == "dad@example.com")
    resp = await srv.route("GET", f"/resub/{tok}", {}, b"")
    check("undo puts them back", b"back on the list" in resp.body and not (await d.emails.find_one({"_id": "mom@example.com"}))["unsub"])
    resp = await srv.route("GET", "/unsub/doesnotexist123", {}, b"")
    check("bad link is a 404", resp.status == 404)
    # reminder
    d.families.d[0].update({"notified_at": now - timedelta(days=4), "reminded": False})
    mails.clear(); await bot.remind_unopened(bot.tg_bot())
    check("reminder emailed when nobody opened", len(mails) == 2 and "waiting" in mails[0]["subject"], mails)
    # admin screens
    class Ctx: user_data = {}
    out = []
    class Q:
        from_user = type("U", (), {"id": 1})()
        def __init__(s, data): s.data = data
        async def answer(s, *a, **k): pass
        async def edit_message_text(s, t, reply_markup=None): out.append((t, [b.callback_data for r in reply_markup.inline_keyboard for b in r]))
    class U:
        def __init__(s, data): s.callback_query = Q(data)
    ctx = Ctx()
    await bot.on_admin_button(U("a:em:5"), ctx)
    check("email screen lists addresses", "mom@example.com" in out[-1][0] and "dad@example.com" in out[-1][0], out[-1][0])
    check("has add and remove buttons", "a:ema:5" in out[-1][1] and "a:emd:5:0" in out[-1][1], out[-1])
    await bot.on_admin_button(U("a:ema:5"), ctx); check("asks for the address", ctx.user_data["adm"] == {"stage": "email_add", "tid": 5})
    replies = []
    class Msg:
        text = "not an email"
        async def reply_text(s, t, **k): replies.append(t)
    class Upd: message = Msg()
    await bot.handle_admin_text(Upd(), ctx, ctx.user_data["adm"]); check("bad address asks again", "doesn't look like" in replies[-1] and ctx.user_data.get("adm"))
    Msg.text = "gran@example.com"; mails.clear()
    await bot.handle_admin_text(Upd(), ctx, ctx.user_data["adm"])
    check("good address saved and setup email sent", await d.emails.find_one({"_id": "gran@example.com"}) and mails and mails[0]["to"] == "gran@example.com" and "setup steps" in replies[-1] and "t.me/" in mails[0]["text"] and "123456" in mails[0]["text"], (replies, mails))
    mails.clear(); await bot.on_admin_button(U("a:emr:5"), ctx)
    check("resend sends to everyone subscribed", len(mails) == len([x for x in d.emails.d if x["tid"] == 5 and not x["unsub"]]) and "Sent the setup steps" in out[-1][0], (len(mails), out[-1][0]))
    await bot.on_admin_button(U("a:emd:5:0"), ctx); check("remove works", len(await d.emails.find({"tid": 5}).to_list()) == 2)
asyncio.run(main())
bad = [n for n, ok in results if not ok]; print(f"{len(results)-len(bad)}/{len(results)} passed"); sys.exit(1 if bad else 0)
