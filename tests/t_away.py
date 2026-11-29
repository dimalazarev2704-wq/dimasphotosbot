import sys, os, asyncio, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import fake
os.environ.update(BOT_TOKEN="1:x", OWNER_ID="1", GROUP_ID="-100", MONGODB_URI="x", WEBAPP_URL="https://x.dev", VK_TOKEN="t", VK_GROUP_ID="777", OWNER_NAME="Dima")
import bot, vkbot
from datetime import datetime, timezone, timedelta
results = []
def check(name, cond, extra=""):
    results.append((name, bool(cond))); print(("PASS " if cond else "FAIL ") + name + (" " + str(extra) if extra and not cond else ""))
class TG:
    def __init__(s): s.texts = []
    async def send_message(s, chat, text, **k): s.texts.append((chat, text))
sent = []
async def fake_call(method, **p):
    if method == "messages.send": sent.append(p)
    return 1
vkbot.call = fake_call
async def main():
    d = fake.DB(); bot.db = d; vkbot.B = bot; tg = TG(); bot._APP = type("A", (), {"bot": tg})()
    now = datetime.now(timezone.utc)
    # --- away note
    check("off by default", await bot.away_text() == "")
    class Ctx: user_data = {}
    out = []
    async def show(t, m=None): out.append((t, m))
    # drive the panel through the real handler pieces: toggle + text via the same db calls the handler makes
    await d.meta.update_one({"_id": "away"}, {"$set": {"on": True}}, upsert=True)
    check("default English note", "Dima is away" in await bot.away_text())
    check("default Russian note", "не на связи" in await bot.away_text(True))
    await d.meta.update_one({"_id": "away"}, {"$set": {"text": "Back Monday!"}}, upsert=True)
    check("custom note", await bot.away_text() == "Back Monday!")
    # the owner types a note
    replies = []
    class Msg:
        text = "Я в отпуске до 5-го"
        async def reply_text(s, t, **k): replies.append(t)
    class Upd: message = Msg()
    ctx = Ctx(); ctx.user_data = {"adm": {"stage": "away_text"}}
    await d.meta.update_one({"_id": "away"}, {"$set": {"on": False}}, upsert=True)
    await bot.handle_admin_text(Upd(), ctx, ctx.user_data["adm"])
    check("typed note saved and turns away mode on", await bot.away_text() == "Я в отпуске до 5-го" and "adm" not in ctx.user_data, replies)
    # --- VK: a real message gets the note, then the menu; menu words don't
    d.families.d += [{"_id": "a", "thread_id": 5, "name": "Smith"}]
    d.vkusers.d += [{"_id": 50, "thread_id": 5, "first_name": "Мария", "linked_at": now}]
    def msg(text, payload=None): return {"from_id": 50, "peer_id": 50, "text": text, **({"payload": json.dumps(payload)} if payload else {})}
    sent.clear(); await vkbot.on_message(msg("Доброго вечера!"))
    check("VK person gets the away note and the menu", sent[0]["message"] == "Я в отпуске до 5-го" and "Здравствуйте" in sent[1]["message"], [x["message"][:30] for x in sent])
    sent.clear(); await vkbot.on_message(msg("меню"))
    check("menu word gets no away note", len(sent) == 1 and "Здравствуйте" in sent[0]["message"])
    check("VK activity is remembered", d.vkusers.d[0].get("last_active"))
    await d.meta.update_one({"_id": "away"}, {"$set": {"on": False}}, upsert=True)
    sent.clear(); await vkbot.on_message(msg("Доброго вечера!"))
    check("no note when away mode is off", len(sent) == 1)
    # --- downloads
    await bot.count_download(5, 3); await bot.count_download(5)
    a = await bot.family_activity(5)
    check("downloads counted", a["dl"] == 4 and a["dl_at"], a)
    check("shown in the activity line", "saved: 4" in bot.activity_line(a), bot.activity_line(a))
    d.families.d.append({"_id": "z", "thread_id": 9, "name": "None"})
    check("no downloads says so", "none yet" in bot.activity_line(await bot.family_activity(9)))
    check("VK activity counts as opening", (await bot.family_activity(5))["last"] is not None)
    await bot.count_download(None); await bot.count_download(5, 0)
    check("bad counts ignored", (await bot.family_activity(5))["dl"] == 4)
    # --- reminders reach VK people (and skip active ones)
    d.families.d += [{"_id": "r1", "thread_id": 21, "name": "Quiet", "notified_at": now - timedelta(days=4), "reminded": False},
                     {"_id": "r2", "thread_id": 22, "name": "Active", "notified_at": now - timedelta(days=4), "reminded": False}]
    d.vkusers.d += [{"_id": 61, "thread_id": 21, "first_name": "Олег", "linked_at": now - timedelta(days=9)},
                    {"_id": 62, "thread_id": 22, "first_name": "Анна", "linked_at": now - timedelta(days=9), "last_active": now - timedelta(days=1)}]
    sent.clear(); await bot.remind_unopened(bot.tg_bot())
    check("quiet VK family reminded, active one not", [x["peer_id"] for x in sent] == [61] and "новые фото" in sent[0]["message"], sent)
    sent.clear(); await bot.remind_unopened(bot.tg_bot()); check("only once", not sent)
async def lists():
    d = fake.DB(); bot.db = d; vkbot.B = bot
    now = datetime.now(timezone.utc)
    d.families.d += [{"_id": "a", "thread_id": 5, "name": "Smith"}]
    d.users.d += [{"_id": 1000, "thread_id": 5, "first_name": "Tom", "linked_at": now}]
    d.vkusers.d += [{"_id": 50, "thread_id": 5, "first_name": "Мария", "linked_at": now}]
    t, m = await bot.users_view(0)
    check("Telegram Users list shows VK people", "Мария" in t and "VK id 50" in t and "Tom" in t and "2 in total" in t, t)
    check("app's users list is unchanged (no VK)", len(await bot.users_rows()) == 1)
    t, m = await bot.members_view(5)
    cbs = [b.callback_data for r in m.inline_keyboard for b in r]
    check("family members include VK with a remove button", "🇷🇺 Мария (VK id 50)" in t and "Tom" in t and "a:vku:50" in cbs, (t, cbs))
    d.users.d.clear()
    t, m = await bot.members_view(5); check("VK-only family shows its people", "Мария" in t and "No one" not in t)
asyncio.run(main()); asyncio.run(lists())
bad = [n for n, ok in results if not ok]; print(f"{len(results)-len(bad)}/{len(results)} passed"); sys.exit(1 if bad else 0)
