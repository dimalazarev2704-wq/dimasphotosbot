import sys, os, asyncio, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import fake
from fake import ApplicationHandlerStop
os.environ.update(BOT_TOKEN="1:x", OWNER_ID="1", GROUP_ID="-100", MONGODB_URI="x", WEBAPP_URL="https://x.dev", OWNER_NAME="Dima", VK_TOKEN="t", VK_GROUP_ID="777")
import bot, vkbot
from datetime import datetime, timezone
results = []
def check(name, cond, extra=""):
    results.append((name, bool(cond))); print(("PASS " if cond else "FAIL ") + name + (" " + str(extra)[:300] if extra and not cond else ""))
sent = []
async def fake_call(method, **p):
    if method == "messages.send": sent.append(p)
    return 1
vkbot.call = fake_call
class Chat: type = "private"
class GChat: type = "supergroup"
class User:
    def __init__(s, i): s.id = i
class Msg:
    def __init__(s, t): s.text = t
class Upd:
    def __init__(s, uid, text="hello", chat=Chat, q=None): s.effective_user = User(uid); s.effective_chat = chat; s.effective_message = Msg(text); s.callback_query = q
class Ctx: pass
async def gate(u):
    try: await bot.gate_paused(u, Ctx())
    except ApplicationHandlerStop: return True
    return False
async def main():
    d = fake.DB(); bot.db = d; vkbot.B = bot
    now = datetime.now(timezone.utc)
    d.families.d += [{"_id": "a", "thread_id": 5, "name": "Smith", "code": "123456"}]
    d.users.d += [{"_id": 13, "thread_id": 5, "first_name": "Dad"}]
    d.vkusers.d += [{"_id": 50, "thread_id": 5, "first_name": "Мария", "linked_at": now}]
    bot.CLOSED = False
    check("open: a stranger is let through", not await gate(Upd(99)))
    check("code check", bot.looks_like_code("123456") and bot.looks_like_code("123 456") and bot.looks_like_code("123-456") and not bot.looks_like_code("12345") and not bot.looks_like_code("hello 123456") and not bot.looks_like_code(""))
    bot.CLOSED = True
    check("closed: a stranger's message is stopped", await gate(Upd(99)))
    check("closed: a stranger's button tap is stopped", await gate(Upd(99, q=object())))
    check("closed: an invite link still works", not await gate(Upd(99, "/start inv_abc")))
    check("closed: a plain /start is stopped", await gate(Upd(99, "/start")))
    check("closed: /start with any other word is stopped", await gate(Upd(99, "/start hello")))
    check("closed: /start@bot with an invite works", not await gate(Upd(99, "/start@dimaspicsbot inv_abc")))
    check("closed: a family code still works", not await gate(Upd(99, "123456")))
    check("closed: someone already added is untouched", not await gate(Upd(13)))
    check("closed: the owner is untouched", not await gate(Upd(1)))
    check("closed: a group is untouched", not await gate(Upd(99, chat=GChat)))
    # VK
    sent.clear(); await vkbot.on_message({"from_id": 77, "peer_id": 77, "text": "hi"})
    check("closed (VK): a stranger gets no answer", not sent, sent)
    sent.clear(); await vkbot.on_message({"from_id": 77, "peer_id": 77, "text": "123456"})
    check("closed (VK): a family code still works", sent and "Вы в семье" in sent[0]["message"], sent)
    d.vkusers.d = [u for u in d.vkusers.d if u["_id"] != 77]
    sent.clear(); await vkbot.on_message({"from_id": 78, "peer_id": 78, "text": "go", "ref": "inv_zzz"})
    check("closed (VK): an invite link still reaches the invite step", sent, sent)
    sent.clear(); await vkbot.on_message({"from_id": 50, "peer_id": 50, "text": "меню"})
    check("closed (VK): someone already added gets the menu", sent and sent[0].get("keyboard"), sent)
    # --- the admin switch
    bot.CLOSED = False
    out = []
    class FB:
        async def delete_message(s, *a): pass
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
    await bot.on_admin_button(AU("a:cl"), C)
    check("the screen shows it's open and offers to close", "Open to new people" in out[-1][0] and "a:cl:t" in out[-1][1] and not bot.CLOSED, out[-1])
    await bot.on_admin_button(AU("a:cl:t"), C)
    check("closing it saves the switch", bot.CLOSED and (await d.meta.find_one({"_id": "closed"}))["on"] is True and "ON" in out[-1][0], out[-1])
    await bot.on_admin_button(AU("a:cl:t"), C)
    check("opening it again", not bot.CLOSED and (await d.meta.find_one({"_id": "closed"}))["on"] is False, out[-1])
    bot.CLOSED = False
    sent.clear(); await vkbot.on_message({"from_id": 79, "peer_id": 79, "text": "hi"})
    check("open (VK): a stranger is asked for the code again", sent and "код" in sent[0]["message"], sent)
asyncio.run(main())
bad = [n for n, ok in results if not ok]; print(f"{len(results)-len(bad)}/{len(results)} passed"); sys.exit(1 if bad else 0)
