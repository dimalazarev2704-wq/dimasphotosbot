import sys, os, asyncio
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import fake
os.environ.update(BOT_TOKEN="1:x", OWNER_ID="1", GROUP_ID="-100", MONGODB_URI="x", WEBAPP_URL="https://x.dev", OWNER_NAME="Dima", BREVO_API_KEY="k", EMAIL_FROM="me@x.com", VK_TOKEN="t", VK_GROUP_ID="777")
import mailer, bot, vkbot
mailer.httpx = object()
results = []
def check(name, cond, extra=""):
    results.append((name, bool(cond))); print(("PASS " if cond else "FAIL ") + name + (" " + str(extra)[:300] if extra and not cond else ""))
mails = []
async def fake_send(to, subject, text, html, unsub_url=""):
    mails.append({"to": to, "subject": subject, "text": text, "html": html}); return True
mailer.send = fake_send
class TG:
    def __init__(s): s.t = []
    async def send_message(s, chat, text, **k): s.t.append(text)
async def settle():
    for _ in range(3): await asyncio.sleep(0)
    if bot._mail_tasks: await asyncio.gather(*list(bot._mail_tasks))
async def main():
    d = fake.DB(); bot.db = d; vkbot.B = bot; tg = TG(); bot._APP = type("A", (), {"bot": tg})(); bot.OWNER_ID = 1
    check("alerts go to the sender address by default", bot.OWNER_EMAIL == "me@x.com")
    bot.owner_email("Hi", "line one\nline two"); await settle()
    check("plain alert sent", len(mails) == 1 and mails[0]["to"] == "me@x.com" and mails[0]["subject"] == "Hi" and ">line two</p>" in mails[0]["html"] and "Open Telegram" in mails[0]["html"], mails)
    mails.clear(); bot.owner_email("<b>x</b>", "a < b & c"); await settle()
    check("text is escaped in the html", "a &lt; b &amp; c" in mails[0]["html"], mails[0]["html"])
    # VK joins email the photographer; other VK notices don't
    mails.clear(); await vkbot.notify_owner("✅ Mia (VK) joined the Smith family with the link.", "👋 Mia joined the Smith family (VK)"); await settle()
    check("a VK join is emailed", len(mails) == 1 and "Mia joined" in mails[0]["subject"] and tg.t[-1].startswith("✅ Mia"), (mails, tg.t))
    mails.clear(); await vkbot.notify_owner("🔒 locked out"); await settle()
    check("a lockout notice is not emailed", not mails and tg.t[-1] == "🔒 locked out")
    # email off: nothing sent, nothing breaks
    mailer.API_KEY = ""; mails.clear(); bot.owner_email("x", "y"); await settle(); check("email off: nothing sent", not mails)
    mailer.API_KEY = "k"; bot.OWNER_EMAIL = ""; bot.owner_email("x", "y"); await settle(); check("no address: nothing sent", not mails)
    # a failing send never raises
    bot.OWNER_EMAIL = "me@x.com"
    async def boom(*a, **k): raise RuntimeError("down")
    mailer.send = boom; bot.owner_email("x", "y"); await settle(); check("failed send is swallowed (no crash)", not bot._mail_tasks)
    mailer.send = fake_send
    # a real join: the one-person invite link
    from datetime import datetime, timezone, timedelta
    d.families.d += [{"_id": "a", "thread_id": 5, "name": "Smith", "code": "123456"}]
    async def noop(*a, **k): return None
    async def fm(tid): return None
    bot.ensure_keyboard = noop; bot.family_menu = fm
    now = datetime.now(timezone.utc)
    d.invites.d += [{"_id": "tok12345678", "tid": 5, "name": "Mia", "created": now, "exp": now + timedelta(hours=24), "used": None}]
    out = []
    class M:
        chat_id = 77
        async def reply_text(s, t, **k): out.append(t)
    class U: id = 77; first_name = "Mia"; username = None
    class Upd: effective_message = M(); effective_user = U()
    class Ctx:
        bot = tg; user_data = {}
    mails.clear(); await bot.claim_invite(Upd(), Ctx(), "tok12345678"); await settle()
    check("joining with an invite link emails the photographer", len(mails) == 1 and "Mia joined the Smith family" in mails[0]["subject"] and "invite link" in mails[0]["text"], (mails, out))
    # photos waiting: the line batch (what trusted photographers send)
    import inspect
    src = inspect.getsource(bot)
    check("both photo alerts (suggested files, files sent to a topic) email the photographer", src.count("owner_email(f\"💡") == 1 and src.count("owner_email(f\"📤") == 1)
asyncio.run(main())
bad = [n for n, ok in results if not ok]; print(f"{len(results)-len(bad)}/{len(results)} passed"); sys.exit(1 if bad else 0)
