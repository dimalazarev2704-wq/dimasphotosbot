import sys, os, asyncio, json, hmac, hashlib, time
from urllib.parse import urlencode
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import fake
from fake import ApplicationHandlerStop
os.environ.update(BOT_TOKEN="1:x", OWNER_ID="1", GROUP_ID="-100", MONGODB_URI="x", WEBAPP_URL="https://x.dev", OWNER_NAME="Dima", VK_TOKEN="t", VK_GROUP_ID="777")
import bot, vkbot, webapp
from datetime import datetime, timezone
results = []
def check(name, cond, extra=""):
    results.append((name, bool(cond))); print(("PASS " if cond else "FAIL ") + name + (" " + str(extra)[:300] if extra and not cond else ""))
def init(uid):
    pairs = {"auth_date": str(int(time.time())), "user": json.dumps({"id": uid, "first_name": "T"})}
    c = "\n".join(f"{k}={v}" for k, v in sorted(pairs.items()))
    pairs["hash"] = hmac.new(hmac.new(b"WebAppData", b"1:x", hashlib.sha256).digest(), c.encode(), hashlib.sha256).hexdigest()
    return urlencode(pairs)
sent = []
async def fake_call(method, **p):
    if method == "messages.send": sent.append(p)
    return 1
vkbot.call = fake_call
class FB:
    async def delete_message(s, *a): pass
class FakeApp:
    bot = FB(); bot_data = {}
async def main():
    d = fake.DB(); bot.db = d; vkbot.B = bot
    now = datetime.now(timezone.utc)
    d.families.d += [{"_id": "a", "thread_id": 5, "name": "Smith"}]
    d.users.d += [{"_id": 12, "thread_id": 5, "first_name": "Mom", "paused": True}, {"_id": 13, "thread_id": 5, "first_name": "Dad"}]
    d.vkusers.d += [{"_id": 50, "thread_id": 5, "first_name": "Мария", "linked_at": now}, {"_id": 51, "thread_id": 5, "first_name": "Олег", "linked_at": now}]
    bot.PAUSED_TG.clear(); bot.PAUSED_TG.add(12)
    # --- Telegram gate
    replies, answers = [], []
    class Msg:
        async def reply_text(s, t, **k): replies.append(t)
    class Q:
        async def answer(s, t=None, **k): answers.append(t)
    class Chat: type = "private"
    class GChat: type = "supergroup"
    class User:
        def __init__(s, i): s.id = i
    class Upd:
        def __init__(s, uid, chat=Chat, q=None): s.effective_user = User(uid); s.effective_chat = chat; s.effective_message = Msg(); s.callback_query = q
    class Ctx: pass
    async def gate(u):
        try: await bot.gate_paused(u, Ctx())
        except ApplicationHandlerStop: return True
        return False
    check("a paused person is stopped and gets no answer at all", await gate(Upd(12)) and not replies, replies)
    replies.clear(); check("stopped again, still silent", await gate(Upd(12)) and not replies)
    check("a button tap is stopped, with nothing shown", await gate(Upd(12, q=Q())) and answers == [None], answers)
    check("other people are not touched", not await gate(Upd(13)))
    check("a paused person in a group is not touched", not await gate(Upd(12, chat=GChat)))
    # --- admin: pause / resume
    out = []
    class AQ:
        from_user = type("U", (), {"id": 1})()
        def __init__(s, data): s.data = data
        async def answer(s, *a, **k): pass
        async def edit_message_text(s, t, reply_markup=None): out.append((t, [b.callback_data for r in reply_markup.inline_keyboard for b in r]))
    class AU:
        def __init__(s, data): s.callback_query = AQ(data)
    class C:
        user_data = {}
        bot = FB()
    await bot.on_admin_button(AU("a:mem:5"), C)
    check("members screen shows who is paused and the buttons", "Mom" in out[-1][0] and "⏸ PAUSED" in out[-1][0] and "a:pz:t:5:12" in out[-1][1] and "a:pz:t:5:13" in out[-1][1] and "a:pz:v:5:50" in out[-1][1], out[-1])
    await bot.on_admin_button(AU("a:pz:t:5:13"), C)
    check("pausing Dad", d.users.d[1]["paused"] is True and 13 in bot.PAUSED_TG and await gate(Upd(13)))
    await bot.on_admin_button(AU("a:pz:t:5:13"), C)
    check("resuming Dad", d.users.d[1]["paused"] is False and 13 not in bot.PAUSED_TG and not await gate(Upd(13)))
    await bot.on_admin_button(AU("a:pz:t:5:1"), C); check("the owner can't be paused", 1 not in bot.PAUSED_TG)
    await bot.on_admin_button(AU("a:pz:t:9:13"), C); check("wrong family does nothing", not d.users.d[1].get("paused"))
    # --- the Users list has the buttons too
    d.users.d.append({"_id": 1, "thread_id": 5, "first_name": "Owner"})
    out.clear(); await bot.on_admin_button(AU("a:us:0"), C)
    cbs = out[-1][1]
    check("Users list has pause buttons for added people, not the owner", "a:pz:t:5:13:u:0" in cbs and "a:pz:v:5:50:u:0" in cbs and not any(c.startswith("a:pz:t:5:1:") for c in cbs), cbs)
    await bot.on_admin_button(AU("a:pz:t:5:13:u:0"), C)
    check("pausing from the Users list stays on that list", d.users.d[1]["paused"] is True and 13 in bot.PAUSED_TG and "PAUSED" in out[-1][0] and "a:pz:t:5:13:u:0" in out[-1][1], out[-1])
    await bot.on_admin_button(AU("a:pz:t:5:13:u:0"), C); check("and resuming from it", d.users.d[1]["paused"] is False and 13 not in bot.PAUSED_TG)
    # --- VK
    def msg(uid, text="", payload=None): return {"from_id": uid, "peer_id": uid, "text": text, **({"payload": json.dumps(payload)} if payload else {})}
    await bot.on_admin_button(AU("a:pz:v:5:50"), C); check("pausing a VK person", d.vkusers.d[0]["paused"] is True)
    sent.clear(); await vkbot.on_message(msg(50, "", {"c": "all"}))
    check("paused VK person gets no answer at all", not sent, sent)
    sent.clear(); await vkbot.on_message(msg(50, "привет")); check("still silent on the next message", not sent)
    sent.clear(); await vkbot.on_message(msg(51, "", {"c": "menu"})); check("others still work", sent and "Здравствуйте" in sent[0]["message"])
    snack = []
    async def call2(method, **p):
        if method == "messages.sendMessageEventAnswer": snack.append(p)
        return 1
    vkbot.call = call2; vkbot._paused_told.clear(); sent.clear()
    await vkbot.on_event({"user_id": 50, "peer_id": 50, "event_id": "e", "payload": {"c": "all"}})
    check("a paused VK button tap shows nothing and sends nothing", not sent and len(snack) == 1 and "event_data" not in snack[0], (snack, sent))
    vkbot.call = fake_call
    n, f = await vkbot.broadcast("hello", [5]); check("broadcasts skip paused people", n == 1, (n, f))
    await bot.on_admin_button(AU("a:pz:v:5:50"), C); check("resuming a VK person", d.vkusers.d[0]["paused"] is False)
    # --- the app / website
    d.users.d[0]["paused"] = True
    w = webapp.WebApp(bot.WebDeps(FakeApp()))
    async def call(uid, body):
        r = await w.handle("POST", "/api/email", {"x-init-data": init(uid), "content-type": "application/json"}, json.dumps(body).encode())
        return r.status, json.loads(r.body)
    s, r = await call(12, {"op": "list"}); check("a paused person is shut out of the app", s == 403 and "paused" in r.get("error", ""), (s, r))
    s, r = await call(13, {"op": "list"}); check("others still use the app", s == 200, (s, r))
    # --- unlinking clears it
    bot.PAUSED_TG.add(13)
    await bot.on_admin_button(AU("a:ul:5:13"), C); check("unlinking clears the pause memory", 13 not in bot.PAUSED_TG)
asyncio.run(main())
bad = [n for n, ok in results if not ok]; print(f"{len(results)-len(bad)}/{len(results)} passed"); sys.exit(1 if bad else 0)
