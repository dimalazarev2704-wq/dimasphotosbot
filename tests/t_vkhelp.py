import sys, os, asyncio, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import fake
os.environ.update(BOT_TOKEN="1:x", OWNER_ID="1", GROUP_ID="-100", MONGODB_URI="x", WEBAPP_URL="https://x.dev", VK_TOKEN="t", VK_GROUP_ID="777")
import bot, vkbot
from datetime import datetime, timezone
results = []
def check(name, cond, extra=""):
    results.append((name, bool(cond))); print(("PASS " if cond else "FAIL ") + name + (" " + str(extra)[:300] if extra and not cond else ""))
class TG:
    def __init__(s): s.t = []
    async def send_message(s, chat, text, **k): s.t.append((chat, text))
sent = []
async def fake_call(method, **p):
    if method == "messages.send": sent.append(p)
    return 1
vkbot.call = fake_call
async def main():
    d = fake.DB(); bot.db = d; vkbot.B = bot; tg = TG(); bot._APP = type("A", (), {"bot": tg})(); bot.OWNER_ID = 1
    now = datetime.now(timezone.utc)
    d.families.d += [{"_id": "a", "thread_id": 5, "name": "Smith"}]
    d.vkusers.d += [{"_id": 50, "thread_id": 5, "first_name": "Мария", "linked_at": now}]
    def msg(text="", payload=None): return {"from_id": 50, "peer_id": 50, "text": text, **({"payload": json.dumps(payload)} if payload else {})}
    ev = lambda p: {"user_id": 50, "peer_id": 50, "event_id": "e", "payload": p}
    sent.clear(); await vkbot.on_message(msg("", {"c": "help"}))
    check("help text, then a button to write to the photographer", len(sent) == 2 and "Как это работает" in sent[0]["message"] and "Написать фотографу" in sent[1]["keyboard"] and "🆘" in sent[0]["message"], [x["message"][:30] for x in sent])
    sent.clear(); await vkbot.on_event(ev({"c": "ask"}))
    check("tapping it asks what happened", "Опишите" in sent[0]["message"] and (await d.vkstate.find_one({"_id": 50})).get("ask"), sent)
    sent.clear(); await vkbot.on_message(msg("ой"))
    check("too short is asked again", "подробнее" in sent[0]["message"] and not d.helps.d)
    sent.clear(); await vkbot.on_message(msg("Не открываются фото на телефоне"))
    h = d.helps.d[0] if d.helps.d else {}
    check("request saved", h.get("uid") == 50 and h.get("tid") == 5 and "Не открываются" in h.get("text", ""), d.helps.d)
    check("person thanked", "передал" in sent[0]["message"] and not d.vkstate.d, sent)
    check("photographer told in Telegram with a link to the VK chat", tg.t and tg.t[0][0] == 1 and "Не открываются" in tg.t[0][1] and "vk.com/gim777?sel=50" in tg.t[0][1] and "Мария" in tg.t[0][1], tg.t)
    # away note is added when away mode is on
    await d.meta.update_one({"_id": "away"}, {"$set": {"on": True, "text": "Вернусь в понедельник"}}, upsert=True)
    sent.clear(); await vkbot.on_event(ev({"c": "ask"})); await vkbot.on_message(msg("Вопрос про оригиналы"))
    check("away note added to the thanks", "Вернусь в понедельник" in sent[-1]["message"], sent[-1]["message"])
    # limit: 3 an hour
    await d.meta.update_one({"_id": "away"}, {"$set": {"on": False}}, upsert=True)
    sent.clear(); await vkbot.on_event(ev({"c": "ask"})); await vkbot.on_message(msg("Третье сообщение"))
    sent.clear(); await vkbot.on_event(ev({"c": "ask"})); await vkbot.on_message(msg("Четвертое сообщение"))
    check("more than 3 an hour is held back", len(d.helps.d) == 3 and "несколько сообщений" in sent[-1]["message"], (len(d.helps.d), sent[-1]["message"]))
    # Menu cancels
    sent.clear(); await vkbot.on_event(ev({"c": "ask"})); await vkbot.on_message(msg("", {"c": "menu"})); await vkbot.on_message(msg("привет, как дела"))
    check("menu cancels writing", len(d.helps.d) == 3)
    # review and help don't mix
    await vkbot.on_event(ev({"c": "ask"})); await vkbot.on_event(ev({"c": "rate", "n": 4}))
    st = await d.vkstate.find_one({"_id": 50}); check("starting a review ends the help question", st.get("rv") == 4 and not st.get("ask"), st)
    d.reviews.d.clear(); sent.clear(); await vkbot.on_message(msg("Отличные фото, спасибо всем"))
    check("then the text goes to the review, not to help", len(d.reviews.d) == 1 and len(d.helps.d) == 3, (len(d.reviews.d), len(d.helps.d)))
asyncio.run(main())
bad = [n for n, ok in results if not ok]; print(f"{len(results)-len(bad)}/{len(results)} passed"); sys.exit(1 if bad else 0)
