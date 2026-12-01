import sys, os, asyncio, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import fake
os.environ.update(BOT_TOKEN="1:x", OWNER_ID="1", GROUP_ID="-100", MONGODB_URI="x", WEBAPP_URL="https://x.dev", VK_TOKEN="t", VK_GROUP_ID="777")
import bot, vkbot
from datetime import datetime, timezone
results = []
def check(name, cond, extra=""):
    results.append((name, bool(cond))); print(("PASS " if cond else "FAIL ") + name + (" " + str(extra)[:300] if extra and not cond else ""))
sent = []
async def fake_call(method, **p):
    if method == "messages.send": sent.append(p)
    return 1
async def fake_doc(doc, peer): return f"doc1_{doc['message_id']}"
vkbot.call = fake_call; vkbot.vk_doc = fake_doc
async def main():
    d = fake.DB(); bot.db = d; vkbot.B = bot; bot.OWNER_ID = 1
    now = datetime.now(timezone.utc)
    d.families.d += [{"_id": "a", "thread_id": 5, "name": "Smith"}]
    d.vkusers.d += [{"_id": 50, "thread_id": 5, "first_name": "Мария", "linked_at": now}]
    for i in range(1, 26):
        d.photos.d.append({"message_id": i, "thread_id": 5, "date": "2026-05-01" if i <= 22 else "2026-06-01", "loc_id": "p1" if i <= 22 else "none", "location": "Park" if i <= 22 else None, "kind": "photo", "file_id": "f"})
    d.photos.d.append({"message_id": 99, "thread_id": 5, "date": "2026-06-01", "loc_id": "none", "kind": "video"})
    d.photos.d.append({"message_id": 100, "thread_id": 77, "date": "2026-06-01", "loc_id": "none", "kind": "photo"})
    ev = lambda p: {"user_id": 50, "peer_id": 50, "event_id": "e", "payload": p}
    sent.clear(); await vkbot.on_message({"from_id": 50, "peer_id": 50, "text": "", "payload": json.dumps({"c": "menu"})})
    check("main menu has the download button", "Скачать" in sent[0]["keyboard"], sent[0].get("keyboard"))
    sent.clear(); await vkbot.on_event(ev({"c": "dl"}))
    k = sent[0]["keyboard"]
    check("window offers date, place, favourites, all", all(x in k for x in ("По дате", "По месту", "Избранное", "Все фото")), k)
    sent.clear(); await vkbot.on_event(ev({"c": "ddates"}))
    check("date picker sends download commands", 'dgo' in sent[0]["keyboard"] and "d:2026-05-01" in sent[0]["keyboard"], sent[0]["keyboard"])
    sent.clear(); await vkbot.on_event(ev({"c": "dlocs"}))
    check("place picker sends download commands", 'dgo' in sent[0]["keyboard"], sent[0]["keyboard"])
    sent.clear(); await vkbot.on_event(ev({"c": "dgo", "s": "d:2026-05-01"}))
    atts = [a for m in sent for a in (m.get("attachment") or "").split(",") if a]
    check("first tap sends 20 of 22 files in two messages", len(atts) == 20 and sum(1 for m in sent if m.get("attachment")) == 2, len(atts))
    check("a 'more' button for the rest", "dmore" in sent[-1]["keyboard"] and "Осталось ещё 2" in sent[-1]["message"], sent[-1])
    fam = await d.families.find_one({"thread_id": 5}); check("downloads counted", fam.get("dl") == 20, fam)
    sent.clear(); await vkbot.on_event(ev({"c": "dmore", "s": "d:2026-05-01", "o": 20}))
    atts = [a for m in sent for a in (m.get("attachment") or "").split(",") if a]
    check("second tap sends the last 2 and finishes", len(atts) == 2 and "Готово" in sent[-1]["message"], (len(atts), sent[-1]["message"]))
    sent.clear(); await vkbot.on_event(ev({"c": "dgo", "s": "a"}))
    atts = [a for m in sent for a in (m.get("attachment") or "").split(",") if a]
    check("videos and other families' photos are never sent", "doc1_99" not in atts and "doc1_100" not in atts and len(atts) == 20, atts)
    sent.clear(); await vkbot.on_event(ev({"c": "dgo", "s": "f"}))
    check("empty favourites explains how to add", "♥" in sent[-1]["message"] and not any(m.get("attachment") for m in sent), sent[-1]["message"])
    await d.vkfavs.update_one({"_id": "50:3"}, {"$set": {"uid": 50, "mid": 3, "tid": 5}}, upsert=True)
    sent.clear(); await vkbot.on_event(ev({"c": "dgo", "s": "f"}))
    atts = [a for m in sent for a in (m.get("attachment") or "").split(",") if a]
    check("favourites download only the hearted photo", atts == ["doc1_3"], atts)
    await d.vkusers.update_one({"_id": 50}, {"$set": {"paused": True}})
    sent.clear(); await vkbot.on_event(ev({"c": "dgo", "s": "a"}))
    check("paused person gets no files", not any(m.get("attachment") for m in sent), sent)
asyncio.run(main())
bad = [n for n, ok in results if not ok]; print(f"{len(results)-len(bad)}/{len(results)} passed"); sys.exit(1 if bad else 0)
