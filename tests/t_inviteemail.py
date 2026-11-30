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
    nxt = [100]
    class P:
        def __init__(s, i): s.message_id = i
    class M:
        chat_id = -100; message_thread_id = 5; is_topic_message = True; sender_chat = None
        def __init__(s, text="", reply_to=None, uid=1):
            s.text = text; s.reply_to_message = P(reply_to) if reply_to else None; s.from_user = type("U", (), {"id": uid})()
        async def reply_text(s, t, **k):
            out.append(t); nxt[0] += 1; return P(nxt[0])
    class U: id = 1; first_name = "Dima"; username = None
    class Upd:
        def __init__(s, m=None): s.effective_message = m or M(); s.effective_user = U()
    CTX_DATA = {}
    class Ctx:
        bot = b
        def __init__(s, args=()): s.args = list(args); s.user_data = {}; s.bot_data = CTX_DATA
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
    check("name only: link without email", not mails and "One-person link" in out[-1] and "emailed" not in out[-1], out[-1])
    mailer.API_KEY = ""; await bot.invite_cmd(Upd(), Ctx(["Di", "d@x.com"]))
    check("email off says so", "Email isn't turned on" in out[-1] and not mails, out[-1])
    check("not-an-address word stays in the name", d.invites.d[-1]["name"] == "Di")
    # --- the bot asks: name first (so it can greet them), then the email
    mailer.API_KEY = "k"; mails.clear(); n0 = len(d.invites.d)
    from fake import ApplicationHandlerStop
    async def answer(text, to, uid=1):
        try: await bot.on_invite_reply(Upd(M(text, reply_to=to, uid=uid)), Ctx())
        except ApplicationHandlerStop: return True
        return False
    await bot.invite_cmd(Upd(), Ctx([]))
    check("plain /invite asks for the first name", "first name" in out[-1] and "greet" in out[-1] and len(d.invites.d) == n0, out[-1])
    p1 = nxt[0]
    check("someone else's reply isn't taken as the answer", not await answer("Eve", p1, uid=2) and len(d.invites.d) == n0)
    check("a normal reply to something else is left alone", not await answer("hello", 5))
    check("an email instead of a name is refused", await answer("a@b.com", p1) and "first name" in out[-1] and len(d.invites.d) == n0)
    check("name answered: now asks for the email", await answer("Grandma", p1) and "email address" in out[-1] and len(d.invites.d) == n0, out[-1])
    p2 = nxt[0]
    check("bad email asks again", await answer("not an email", p2) and "doesn't look like" in out[-1] and len(d.invites.d) == n0)
    check("email answered: link made with the name, and emailed by name", await answer("Gran@Mail.com", p2) and d.invites.d[-1]["name"] == "Grandma" and mails and mails[-1]["to"] == "gran@mail.com" and mails[-1]["text"].startswith("Hello Grandma!") and "(Grandma)" in out[-1], (out[-1], mails))
    check("the question can't be answered twice", not await answer("again@x.com", p2))
    mails.clear(); await bot.invite_cmd(Upd(), Ctx([])); await answer("skip", nxt[0]); await answer("skip", nxt[0])
    check("skip both: nameless link, no email", d.invites.d[-1]["name"] == "" and not mails and "One-person link" in out[-1], out[-1])
    mails.clear(); await bot.invite_cmd(Upd(), Ctx(["only@x.com"]))
    check("only an address typed: still asks the name", "first name" in out[-1] and not mails)
    await answer("Pat", nxt[0])
    check("then makes the link and emails it, no second question", d.invites.d[-1]["name"] == "Pat" and mails and mails[-1]["to"] == "only@x.com" and mails[-1]["text"].startswith("Hello Pat!"), (out[-1], mails))
    mailer.API_KEY = ""; n1 = len(d.invites.d); await bot.invite_cmd(Upd(), Ctx([])); await answer("Aunt", nxt[0])
    check("email off: name, then the link at once", len(d.invites.d) == n1 + 1 and d.invites.d[-1]["name"] == "Aunt" and "One-person link" in out[-1], out[-1])
asyncio.run(main())
bad = [n for n, ok in results if not ok]; print(f"{len(results)-len(bad)}/{len(results)} passed"); sys.exit(1 if bad else 0)
