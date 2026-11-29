import sys, os, asyncio
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import fake
os.environ.update(BOT_TOKEN="1:x", OWNER_ID="1", GROUP_ID="-100", MONGODB_URI="x", WEBAPP_URL="https://x.dev", VK_TOKEN="t", VK_GROUP_ID="777")
import bot, vkbot
from datetime import datetime, timezone, timedelta
results = []
def check(name, cond, extra=""):
    results.append((name, bool(cond))); print(("PASS " if cond else "FAIL ") + name + (" " + str(extra) if extra and not cond else ""))
sent = []
async def fake_call(method, **p):
    if method == "messages.send": sent.append(p); return 1
    if method == "groups.getById": return {"groups": [{"name": "Фотографии Димы"}]}
    return 1
vkbot.call = fake_call
async def main():
    d = fake.DB(); bot.db = d; vkbot.B = bot
    now = datetime.now(timezone.utc)
    d.families.d += [{"_id": "a", "thread_id": 5, "name": "Smith"}, {"_id": "b", "thread_id": 6, "name": "Lee"}]
    d.users.d += []
    d.vkusers.d += [{"_id": 50, "thread_id": 5, "first_name": "Мария", "linked_at": now}, {"_id": 51, "thread_id": 5, "first_name": "Олег", "linked_at": now}, {"_id": 52, "thread_id": 6, "first_name": "Анна", "linked_at": now}]
    d.vkcache.d += [{"_id": "p1", "att": "photo1_1"}, {"_id": "p2", "att": "photo1_2"}]
    class Ctx:
        user_data = {}
    ctx = Ctx(); out = []
    async def show(text, markup=None): out.append((text, markup))
    def labels(m): return [b.text for r in m.inline_keyboard for b in r]
    def cbs(m): return [b.callback_data for r in m.inline_keyboard for b in r]
    # the button exists in /admin only when VK is on
    check("admin home has the VK button", "🇷🇺 VK" in labels(bot.admin_home_markup()))
    await bot.vk_admin(ctx, ["a", "vk"], show)
    t, m = out[-1]
    check("home shows status, people, community", "3 in 2 families" in t and "vk.com/club777" in t and "Not connected" in t, t)
    vkbot.STATS["poll_ok"] = now
    await bot.vk_admin(ctx, ["a", "vk"], show); check("status turns to Running", "✅ Running" in out[-1][0])
    await bot.vk_admin(ctx, ["a", "vkp", "0"], show); t, m = out[-1]
    check("families with counts", "Smith · 2" in labels(m) and "Lee · 1" in labels(m), labels(m))
    await bot.vk_admin(ctx, ["a", "vkf", "5"], show); t, m = out[-1]
    check("people of a family with remove buttons", "Мария" in t and "Олег" in t and "a:vku:50" in cbs(m), t)
    await bot.vk_admin(ctx, ["a", "vku", "50"], show); check("asks before removing", "Remove Мария" in out[-1][0] and "a:vky:50" in cbs(out[-1][1]))
    await bot.vk_admin(ctx, ["a", "vky", "50"], show); check("person removed", not [u for u in d.vkusers.d if u["_id"] == 50] and len(d.vkusers.d) == 2)
    # message flow
    await bot.vk_admin(ctx, ["a", "vkm"], show); check("audience choices", "📣 All VK people (2)" in labels(out[-1][1]), labels(out[-1][1]))
    await bot.vk_admin(ctx, ["a", "vkma", "5"], show); check("asks for the text", ctx.user_data["adm"]["stage"] == "vk_msg" and "Smith" in out[-1][0])
    replies = []
    class Msg:
        text = "Всем привет!"
        async def reply_text(s, t, **k): replies.append((t, k))
    class Upd: message = Msg()
    await bot.vk_admin_text(Upd(), ctx, ctx.user_data["adm"])
    check("preview before sending", "Send this to Smith family (VK) (1 person)" in replies[-1][0] and ctx.user_data["adm"]["stage"] == "vk_ok", replies[-1][0])
    sent.clear(); await bot.vk_admin(ctx, ["a", "vks"], show); await asyncio.gather(*bot._VK_JOBS)
    check("sent only to that family", len(sent) == 1 and sent[0]["peer_id"] == 51 and sent[0]["message"] == "Всем привет!" and "Sent to 1 person" in out[-1][0], (sent, out[-1][0]))
    await bot.vk_admin(ctx, ["a", "vks"], show); check("can't send twice", "no longer waiting" in out[-1][0])
    ctx.user_data["adm"] = {"stage": "vk_ok", "aud": "all", "text": "hi"}; sent.clear(); await bot.vk_admin(ctx, ["a", "vks"], show); await asyncio.gather(*bot._VK_JOBS)
    check("send to everyone", {x["peer_id"] for x in sent} == {51, 52}, sent)
    # test, pause, cache
    await bot.vk_admin(ctx, ["a", "vkt"], show); check("test connection", "VK answered" in out[-1][0] and "Фотографии Димы" in out[-1][0], out[-1][0])
    async def refuse(method, **p): raise vkbot.VKError(5, "bad key")
    vkbot.call = refuse; await bot.vk_admin(ctx, ["a", "vkt"], show); check("failed test says why", "VK refused" in out[-1][0] and "bad key" in out[-1][0]); vkbot.call = fake_call
    await bot.vk_admin(ctx, ["a", "vkx"], show); check("pause on", vkbot.PAUSED and "Paused" in out[-1][0] and "▶️ Resume VK" in labels(out[-1][1]))
    sent.clear(); await vkbot.on_message({"from_id": 51, "peer_id": 51, "text": "привет"}); check("paused: people get a polite note", len(sent) == 1 and "на паузе" in sent[0]["message"])
    sent.clear(); k = await vkbot.notify_families([5, 6]); check("paused: no automatic new-photo notices", k == 0 and not sent)
    await bot.vk_admin(ctx, ["a", "vkx"], show); check("resume", not vkbot.PAUSED)
    await bot.vk_admin(ctx, ["a", "vkc"], show); check("photo copies cleared", not d.vkcache.d)
asyncio.run(main())
bad = [n for n, ok in results if not ok]
print(f"\n{len(results) - len(bad)}/{len(results)} passed"); sys.exit(1 if bad else 0)
