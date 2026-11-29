import sys, os, asyncio, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import fake
os.environ.update(BOT_TOKEN="1:x", OWNER_ID="1", GROUP_ID="-100", MONGODB_URI="x", WEBAPP_URL="https://x.dev", VK_TOKEN="t", VK_GROUP_ID="777")
import bot, vkbot
from datetime import datetime, timezone
results = []
def check(name, cond, extra=""):
    results.append((name, bool(cond))); print(("PASS " if cond else "FAIL ") + name + (" " + str(extra) if extra and not cond else ""))
class TG:
    def __init__(s): s.texts = []
    async def send_message(s, chat, text, **k): s.texts.append((chat, text, k))
sent, calls = [], []
async def fake_call(method, **p):
    calls.append((method, p))
    if method == "messages.send": sent.append(p)
    if method == "wall.post": return {"post_id": 42}
    return 1
vkbot.call = fake_call
async def main():
    d = fake.DB(); bot.db = d; tg = TG(); bot._APP = type("A", (), {"bot": tg})(); vkbot.B = bot
    now = datetime.now(timezone.utc)
    d.families.d += [{"_id": "a", "thread_id": 5, "name": "Smith", "key": "smith", "code": "123456"}]
    d.vkusers.d += [{"_id": 50, "thread_id": 5, "first_name": "Мария", "linked_at": now}]
    def msg(text="", payload=None): return {"from_id": 50, "peer_id": 50, "text": text, **({"payload": json.dumps(payload)} if payload else {})}
    labels = lambda kb: [b["action"]["label"] for r in kb["buttons"] for b in r]
    sent.clear(); await vkbot.on_message(msg("", {"c": "menu"}))
    check("menu has the review button", "⭐ Отзыв" in labels(json.loads(sent[-1]["keyboard"])), labels(json.loads(sent[-1]["keyboard"])))
    sent.clear(); await vkbot.on_message(msg("", {"c": "review"}))
    kb = json.loads(sent[-1]["keyboard"]); check("shows 5 star choices", len([b for r in kb["buttons"] for b in r]) == 5 and kb["inline"])
    sent.clear(); await vkbot.on_event({"user_id": 50, "peer_id": 50, "event_id": "e", "payload": {"c": "rate", "n": 5}})
    check("asks for the words", "пару слов" in sent[0]["message"] and (await d.vkstate.find_one({"_id": 50}))["rv"] == 5)
    sent.clear(); await vkbot.on_message(msg("ok"))
    check("too short is asked again", "подробнее" in sent[0]["message"] and not d.reviews.d)
    sent.clear(); await vkbot.on_message(msg("Очень красивые фото, спасибо!"))
    r = d.reviews.d[0] if d.reviews.d else {}
    check("review saved as pending", r.get("stars") == 5 and r.get("status") == "pending" and r.get("name") == "Мария" and r.get("tid") == 5, d.reviews.d)
    check("thanked", "Спасибо за отзыв" in sent[0]["message"] and not d.vkstate.d)
    check("owner told with buttons", tg.texts and tg.texts[0][0] == 1 and "Очень красивые" in tg.texts[0][1] and f"a:vkra:{r['_id']}" in str([b.callback_data for row in tg.texts[0][2]["reply_markup"].inline_keyboard for b in row]), tg.texts)
    sent.clear(); await vkbot.on_message(msg("", {"c": "review"}))
    check("only one review a day", "уже оставили" in sent[0]["message"] if sent else False, sent)
    # Menu cancels a half-written one
    d.reviews.d.clear(); sent.clear()
    await vkbot.on_event({"user_id": 50, "peer_id": 50, "event_id": "e", "payload": {"c": "rate", "n": 3}})
    await vkbot.on_message(msg("", {"c": "menu"})); await vkbot.on_message(msg("привет"))
    check("menu cancels writing", not d.reviews.d and not d.vkstate.d)
    await vkbot.on_event({"user_id": 50, "peer_id": 50, "event_id": "e", "payload": {"c": "rate", "n": 9}})
    check("bad star number ignored", not d.vkstate.d)
    # admin side
    d.reviews.d += [{"_id": "r1", "uid": 50, "tid": 5, "name": "Мария", "stars": 4, "text": "Класс", "status": "pending", "created": now},
                    {"_id": "r2", "uid": 51, "tid": 5, "name": "Олег", "stars": 5, "text": "Супер", "status": "approved", "created": now}]
    class Ctx: user_data = {}
    out = []
    async def show(t, m=None): out.append((t, m))
    cbs = lambda m: [b.callback_data for r in m.inline_keyboard for b in r]
    await bot.vk_admin(Ctx, ["a", "vkrv", "0"], show)
    check("list shows both, new first", "a:vkr:r1" in cbs(out[-1][1]) and "a:vkr:r2" in cbs(out[-1][1]) and cbs(out[-1][1])[0] == "a:vkr:r1", cbs(out[-1][1]))
    await bot.vk_admin(Ctx, ["a", "vkr", "r1"], show); check("detail has approve/hide/delete, no wall yet", {"a:vkra:r1", "a:vkrh:r1", "a:vkrd:r1"} <= set(cbs(out[-1][1])) and "a:vkrw:r1" not in cbs(out[-1][1]))
    await bot.vk_admin(Ctx, ["a", "vkra", "r1"], show); check("approved", d.reviews.d[0]["status"] == "approved" and "a:vkrw:r1" in cbs(out[-1][1]))
    await bot.vk_admin(Ctx, ["a", "vkrh", "r1"], show); check("hidden", d.reviews.d[0]["status"] == "hidden")
    await bot.vk_admin(Ctx, ["a", "vkrw", "r1"], show); check("hidden review can't be posted", "Approve it first" in out[-1][0] and not [c for c in calls if c[0] == "wall.post"])
    await bot.vk_admin(Ctx, ["a", "vkrw", "r2"], show)
    wp = [c for c in calls if c[0] == "wall.post"]
    check("wall post as the community", wp and wp[0][1]["owner_id"] == -777 and wp[0][1]["from_group"] == 1 and "Супер" in wp[0][1]["message"] and "Posted" in out[-1][0], (wp, out[-1][0]))
    async def refuse(method, **p): raise vkbot.VKError(15, "no wall right")
    vkbot.call = refuse; await bot.vk_admin(Ctx, ["a", "vkrw", "r2"], show); check("wall refusal explained", "wall" in out[-1][0] and "refused" in out[-1][0]); vkbot.call = fake_call
    await bot.vk_admin(Ctx, ["a", "vkrd", "r2"], show); check("asks before delete", "a:vkrdy:r2" in cbs(out[-1][1]) and len(d.reviews.d) == 2)
    await bot.vk_admin(Ctx, ["a", "vkrdy", "r2"], show); check("deleted", len(d.reviews.d) == 1)
    await bot.vk_admin(Ctx, ["a", "vkr", "r2"], show); check("missing review handled", "already gone" in out[-1][0])
    await bot.vk_admin(Ctx, ["a", "vk"], show); check("VK home shows reviews button", any("Reviews" in b.text for r in out[-1][1].inline_keyboard for b in r))
async def catch():
    d = fake.DB(); bot.db = d; vkbot.B = bot
    import time
    now = int(time.time())
    d.vkusers.d += [{"_id": 50, "thread_id": 5, "first_name": "Мария", "linked_at": datetime.now(timezone.utc)}]
    d.families.d += [{"_id": "a", "thread_id": 5, "name": "Smith"}]
    items = [{"conversation": {"peer": {"id": 50, "type": "user"}}, "last_message": {"from_id": 50, "peer_id": 50, "text": "Доброго вечера!", "date": now - 7200}},
             {"conversation": {"peer": {"id": 60, "type": "user"}}, "last_message": {"from_id": 60, "peer_id": 60, "text": "old", "date": now - 5 * 86400}},
             {"conversation": {"peer": {"id": 2000000001, "type": "chat"}}, "last_message": {"from_id": 70, "peer_id": 2000000001, "text": "group", "date": now}},
             {"conversation": {"peer": {"id": 80, "type": "user"}}, "last_message": {"from_id": -777, "peer_id": 80, "text": "bot said", "date": now}}]
    async def gc(method, **p):
        if method == "messages.getConversations": return {"items": items}
        if method == "messages.send": sent.append(p)
        return 1
    vkbot.call = gc; sent.clear()
    n = await vkbot.catch_up(); await asyncio.gather(*vkbot._tasks)
    check("catch-up answers only the recent person waiting", n == 1 and len(sent) == 1 and sent[0]["peer_id"] == 50, (n, sent))
asyncio.run(main()); asyncio.run(catch())
bad = [n for n, ok in results if not ok]; print(f"{len(results)-len(bad)}/{len(results)} passed"); sys.exit(1 if bad else 0)
