import sys, os, asyncio
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import fake
os.environ.update(BOT_TOKEN="1:x", OWNER_ID="1", GROUP_ID="-100", MONGODB_URI="x", WEBAPP_URL="https://x.dev", OWNER_NAME="Dima", BREVO_API_KEY="k", EMAIL_FROM="me@x.com", VK_TOKEN="t", VK_GROUP_ID="777")
import mailer, bot
mailer.httpx = object()
results = []
def check(name, cond, extra=""):
    results.append((name, bool(cond))); print(("PASS " if cond else "FAIL ") + name + (" " + str(extra)[:300] if extra and not cond else ""))
mails, ok = [], [True]
async def fake_send(to, subject, text, html, unsub_url=""):
    mails.append({"to": to, "subject": subject, "text": text, "html": html, "unsub": unsub_url}); return ok[0]
mailer.send = fake_send
class FB:
    username = "testbot"
async def noop(*a, **k): return None
bot.ensure_keyboard = noop
async def main():
    d = fake.DB(); bot.db = d; b = FB(); bot.OWNER_ID = 1
    d.families.d += [{"_id": "a", "thread_id": 5, "name": "Smith"}]
    out = []
    class M:
        chat_id = -100; message_thread_id = 5; is_topic_message = True; sender_chat = None
        async def reply_text(s, t, **k): out.append(t)
    class U: id = 1; first_name = "Dima"; username = None
    class Upd: effective_message = M(); effective_user = U()
    class Ctx:
        bot = b
        def __init__(s, args=()): s.args = list(args); s.user_data = {}
    await bot.invite_cmd(Upd(), Ctx(["Anna", "Anna@Gmail.com"]))
    tok = d.invites.d[0]["_id"]
    check("name kept without the address", d.invites.d[0]["name"] == "Anna", d.invites.d)
    check("emailed with the Telegram and VK links", len(mails) == 1 and mails[0]["to"] == "anna@gmail.com" and f"start=inv_{tok}" in mails[0]["text"] and f"ref=inv_{tok}" in mails[0]["text"], mails)
    check("one-off: no unsubscribe list, says why", not mails[0]["unsub"] and "invited you" in mails[0]["text"] and "Unsubscribe" not in mails[0]["html"] and "Contact Dima" in mails[0]["text"])
    check("owner told it was emailed", "emailed it to anna@gmail.com" in out[-1], out[-1])
    check("address not put on a list", not d.emails.d)
    ok[0] = False; mails.clear(); await bot.invite_cmd(Upd(), Ctx(["Bob", "bob@x.com"]))
    check("failure is reported", "couldn't email bob@x.com" in out[-1], out[-1]); ok[0] = True
    mails.clear(); await bot.invite_cmd(Upd(), Ctx(["Cy"]))
    check("no address: no email, but a tip", not mails and "/invite Anna anna@gmail.com" in out[-1], out[-1])
    mailer.API_KEY = ""; await bot.invite_cmd(Upd(), Ctx(["Di", "d@x.com"]))
    check("email off says so", "Email isn't turned on" in out[-1] and not mails, out[-1])
    check("not-an-address word stays in the name", d.invites.d[-1]["name"] == "Di")
asyncio.run(main())
bad = [n for n, ok in results if not ok]; print(f"{len(results)-len(bad)}/{len(results)} passed"); sys.exit(1 if bad else 0)
