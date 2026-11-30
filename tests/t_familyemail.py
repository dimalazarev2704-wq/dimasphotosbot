import sys, os, asyncio, json, hmac, hashlib, time
from urllib.parse import urlencode
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import fake
os.environ.update(BOT_TOKEN="1:x", OWNER_ID="1", GROUP_ID="-100", MONGODB_URI="x", WEBAPP_URL="https://x.dev", OWNER_NAME="Dima", BREVO_API_KEY="k", EMAIL_FROM="me@x.com")
import mailer, bot, webapp
mailer.httpx = object()
from datetime import datetime, timezone, timedelta
def init(uid):
    pairs = {"auth_date": str(int(time.time())), "user": json.dumps({"id": uid, "first_name": "T"})}
    check_ = "\n".join(f"{k}={v}" for k, v in sorted(pairs.items()))
    pairs["hash"] = hmac.new(hmac.new(b"WebAppData", b"1:x", hashlib.sha256).digest(), check_.encode(), hashlib.sha256).hexdigest()
    return urlencode(pairs)
results = []
def check(name, cond, extra=""):
    results.append((name, bool(cond))); print(("PASS " if cond else "FAIL ") + name + (" " + str(extra)[:300] if extra and not cond else ""))
mails, fail = [], [False]
async def fake_send(to, subject, text, html, unsub_url=""):
    if fail[0]: return False
    mails.append({"to": to, "subject": subject, "text": text, "html": html}); return True
mailer.send = fake_send
class FB:
    async def delete_message(s, *a): pass
class FakeApp:
    bot = FB(); bot_data = {}
async def main():
    d = fake.DB(); bot.db = d
    d.users.d += [{"_id": 12, "thread_id": 5, "first_name": "Mom"}, {"_id": 13, "thread_id": 5, "first_name": "Dad"}, {"_id": 20, "thread_id": 9, "first_name": "Other"}]
    d.families.d += [{"_id": "a", "thread_id": 5, "name": "Smith"}, {"_id": "b", "thread_id": 9, "name": "Jones"}]
    w = webapp.WebApp(bot.WebDeps(FakeApp()))
    async def call(uid, body):
        r = await w.handle("POST", "/api/email", {"x-init-data": init(uid), "content-type": "application/json"}, json.dumps(body).encode())
        return r.status, json.loads(r.body)
    s, r = await call(12, {"op": "list"}); check("empty list", s == 200 and r["on"] and r["items"] == [] and r["max"] == 6, (s, r))
    s, r = await call(12, {"op": "add", "email": "nope"}); check("bad address refused", s == 400, (s, r))
    s, r = await call(12, {"op": "add", "email": "Mom@Gmail.com"})
    check("add asks the mailbox to confirm", s == 200 and mails and mails[0]["to"] == "mom@gmail.com" and "/confirm/" in mails[0]["text"] and "Check your inbox" in r["message"], (s, r, mails))
    s, r = await call(12, {"op": "list"})
    it = r["items"][0]
    check("listed masked and not confirmed", it["mail"] == "m***@gmail.com" and not it["ok"] and it["mine"] and "mom@" not in json.dumps(r), r)
    s, r = await call(13, {"op": "list"}); check("a relative sees it masked, not as theirs", r["items"][0]["mine"] is False and r["items"][0]["mail"] == "m***@gmail.com", r)
    s, r = await call(20, {"op": "list"}); check("other families see nothing", r["items"] == [], r)
    mails.clear(); n = await mailer.notify(d, [5], "Dima", "new"); check("nothing mailed before they confirm", n == 0 and not mails)
    # the confirm link
    tok = d.emails.d[0]["token"]
    resp = await w.handle("GET", f"/confirm/{tok}", {}, b""); check("confirm page", resp.status == 200 and b"Thank you" in resp.body, resp.body)
    mails.clear(); n = await mailer.notify(d, [5], "Dima", "new"); check("mailed after confirming", n == 1 and mails[0]["to"] == "mom@gmail.com")
    resp = await w.handle("GET", "/confirm/doesnotexist1", {}, b""); check("bad confirm link is 404", resp.status == 404)
    s, r = await call(12, {"op": "add", "email": "mom@gmail.com"}); check("duplicate refused", s == 409, (s, r))
    # only the adder can remove
    eid = (await call(12, {"op": "list"}))[1]["items"][0]["id"]
    s, r = await call(13, {"op": "remove", "id": eid}); check("someone else can't remove it", s == 404 and len(d.emails.d) == 1, (s, r))
    s, r = await call(12, {"op": "remove", "id": eid}); check("the adder can remove it", s == 200 and not d.emails.d, (s, r))
    # limits and failures
    fail[0] = True; s, r = await call(12, {"op": "add", "email": "x@y.com"}); check("send failure: error and nothing saved", s == 503 and not d.emails.d, (s, r)); fail[0] = False
    for i in range(4): await mailer.add(d, 5, f"o{i}@x.com")
    await mailer.add(d, 5, "a@x.com"); await mailer.add(d, 5, "b@x.com")
    s, r = await call(13, {"op": "add", "email": "new@x.com"}); check("family limit", s == 409 and "6" in r["error"] if "error" in r else s == 409, (s, r))
    # old unconfirmed ones free their place
    d.emails.d[0].update({"ok": False, "at": datetime.now(timezone.utc) - timedelta(days=4)})
    s, r = await call(13, {"op": "add", "email": "new@x.com"}); check("stale unconfirmed address makes room", s == 200, (s, r))
    # throttle
    for i in range(6): s, r = await call(20, {"op": "add", "email": f"t{i}@x.com"})
    check("too many tries are slowed down", s == 429, (s, r))
    s, r = await call(1, {"op": "list"}); check("owner is sent to /admin", s == 403)
    mailer.API_KEY = ""; s, r = await call(12, {"op": "add", "email": "q@x.com"}); check("email off: clear message", s == 503, (s, r))
asyncio.run(main())
bad = [n for n, ok in results if not ok]; print(f"{len(results)-len(bad)}/{len(results)} passed"); sys.exit(1 if bad else 0)
