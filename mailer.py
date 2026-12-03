"""Email for families (optional, free): "new photos" notices and reminders to addresses the photographer added.

Uses Brevo's free plan (about 300 emails a day) over HTTPS, so there is nothing to install. Needs three settings:
BREVO_API_KEY, EMAIL_FROM (a sender address verified in Brevo), and WEBAPP_URL (for the unsubscribe link).
People can unsubscribe with one tap; their address is then never mailed again."""
import hashlib
import html as _html
import logging
import os
import re
import secrets
from datetime import datetime, timedelta, timezone

try:
    import httpx
except ImportError:  # (only in the offline test sandbox)
    httpx = None

log = logging.getLogger("photobot.mail")

API_KEY = os.getenv("BREVO_API_KEY", "").strip().strip("\"' ")  # (quotes or spaces pasted by accident)
FROM = os.getenv("EMAIL_FROM", "").strip()
FROM_NAME = (os.getenv("EMAIL_FROM_NAME", "") or os.getenv("OWNER_NAME", "") or "Dima's Photos").strip()[:60]
BASE = (os.getenv("WEBAPP_URL", "") or os.getenv("RENDER_EXTERNAL_URL", "")).strip().rstrip("/")
API = "https://api.brevo.com/v3/smtp/email"
# the contact block at the bottom of every email
SITE_URL = os.getenv("SITE_URL", "https://photos.photosfromdima.workers.dev").strip().rstrip("/")
TG_URL = "https://t.me/" + (os.getenv("BOT_USERNAME", "dimaspicsbot").strip().lstrip("@") or "dimaspicsbot")
VK_URL = os.getenv("VK_PUBLIC_URL", "https://vk.ru/dimasphotos").strip() if (os.getenv("VK_TOKEN") and os.getenv("VK_GROUP_ID")) else ""
BANNER_URL = os.getenv("BANNER_URL", "").strip() or (f"{SITE_URL}/banner.jpg" if SITE_URL else "")  # (served by the Cloudflare Worker, which is always awake)
CONTACT_EMAIL = (os.getenv("CONTACT_EMAIL", "") or FROM).strip()


def contact_items() -> list[tuple[str, str, str]]:
    """(label, shown text, link) for each way to reach the photographer."""
    items = []
    if CONTACT_EMAIL:
        items.append(("Email", CONTACT_EMAIL, f"mailto:{CONTACT_EMAIL}"))
    items.append(("Telegram", TG_URL.replace("https://", ""), TG_URL))
    if VK_URL:
        items.append(("VK", VK_URL.replace("https://", ""), VK_URL))
    if SITE_URL:
        items.append(("Website", SITE_URL.replace("https://", ""), SITE_URL))
    return items
MAX_PER_FAMILY = 6
EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+\-]{1,64}@[A-Za-z0-9\-]+(\.[A-Za-z0-9\-]+)*\.[A-Za-z]{2,24}$")


def enabled() -> bool:
    return bool(API_KEY and FROM and BASE.startswith("https://") and httpx)


def clean(addr) -> str:
    a = (addr or "").strip().lower() if isinstance(addr, str) else ""
    return a if len(a) <= 120 and EMAIL_RE.match(a) else ""


async def send(to: str, subject: str, text: str, html: str, unsub_url: str = "") -> bool:
    body = {"sender": {"name": FROM_NAME, "email": FROM}, "to": [{"email": to}], "subject": subject[:200],
            "textContent": text, "htmlContent": html}
    if unsub_url:
        body["headers"] = {"List-Unsubscribe": f"<{unsub_url}>"}
    try:
        async with httpx.AsyncClient(timeout=20) as c:
            r = await c.post(API, json=body, headers={"api-key": API_KEY, "accept": "application/json"})
        if r.status_code >= 300:
            log.warning("Email to a family address was refused (%s): %s", r.status_code, r.text[:200])
            return False
        return True
    except Exception as e:
        log.warning("Email failed: %s", type(e).__name__)
        return False


def wrap(owner: str, lines: list[str], link: str, button: str, unsub_url: str) -> tuple[str, str]:
    """(plain text, html) for one email."""
    contact = contact_items()
    why = f"You get this because {owner} added your address." if unsub_url else f"You got this one email because {owner} invited you."
    text = "\n\n".join(lines) + (f"\n\n{button}: {link}" if link else "") + f"\n\nContact {owner}:\n" + "\n".join(f"{a}: {c}" for a, c, _ in contact) + f"\n\n{why}" + (f" Unsubscribe: {unsub_url}" if unsub_url else "") + (f"\nPrivacy: {SITE_URL}/privacy" if SITE_URL else "") + "\n"
    def para(l: str) -> str:
        e = _html.escape(l)
        e = re.sub(r"(https?://[^\s<]*[^\s<,.;:!?)])", r'<a href="\1" style="color:#d9500f">\1</a>', e)
        return f'<p style="margin:0 0 14px">{e}</p>'
    paras = "".join(para(l) for l in lines)
    btn = (f'<p style="margin:22px 0"><a href="{_html.escape(link)}" style="background:#d9500f;color:#fff;text-decoration:none;'
           f'padding:12px 22px;border-radius:6px;font-weight:600">{_html.escape(button)}</a></p>') if link else ""
    o = _html.escape(owner)
    rows = "".join(f'<p style="margin:0 0 3px">{_html.escape(a)}: <a href="{_html.escape(u)}" style="color:#d9500f">{_html.escape(c)}</a></p>' for a, c, u in contact)
    banner = ""
    if BANNER_URL:
        alt = _html.escape(f"{owner}'s Photos")
        banner = (f'<p style="margin:18px 0 0"><a href="{_html.escape(VK_URL or SITE_URL)}"><img src="{_html.escape(BANNER_URL)}" alt="{alt}" width="428" '
                  'style="display:block;width:100%;max-width:428px;height:auto;border-radius:8px;border:0"></a></p>')
    html = ('<div style="font-family:Georgia,serif;background:#223f4c;padding:28px 12px"><div style="max-width:480px;margin:auto;background:#f6f3ee;'
            f'border-radius:10px;padding:26px;color:#223f4c;font-size:16px;line-height:1.5">{paras}{btn}'
            f'<div style="margin:26px 0 0;padding-top:16px;border-top:1px solid #d8d2c6;font-size:14px"><p style="margin:0 0 6px;font-weight:600">Contact {o}</p>{rows}</div>'
            f'{banner}'
            f'<p style="margin:22px 0 0;font-size:12px;color:#6b7c82">{_html.escape(why)} '
            + (f'<a href="{_html.escape(unsub_url)}" style="color:#6b7c82">Unsubscribe</a> · ' if unsub_url else "") + (f'<a href="{_html.escape(SITE_URL)}/privacy" style="color:#6b7c82">Privacy</a>' if SITE_URL else "") + '</p></div></div>')
    return text, html


async def add(db, tid: int, addr: str, by: str = "owner", pending: bool = False):
    """Saves an address for a family. Returns the doc, or "bad" / "dup" / "full".
    pending=True is for family members adding an address themselves: nothing is mailed until the owner of the mailbox confirms."""
    a = clean(addr)
    if not a:
        return "bad"
    if await db.emails.find_one({"_id": a}):
        return "dup"
    cutoff = datetime.now(timezone.utc) - timedelta(days=3)
    for d in await db.emails.find({"tid": tid, "ok": False}).to_list():  # (unconfirmed for 3 days: gone, so they don't fill the family's limit)
        at = d.get("at")
        if at and at.replace(tzinfo=at.tzinfo or timezone.utc) < cutoff:
            await db.emails.delete_one({"_id": d["_id"]})
    if await db.emails.count_documents({"tid": tid}) >= MAX_PER_FAMILY:
        return "full"
    doc = {"_id": a, "tid": tid, "token": secrets.token_urlsafe(16), "unsub": False, "by": by, "at": datetime.now(timezone.utc)}
    if pending:
        doc["ok"] = False
    await db.emails.insert_one(doc)
    return doc


def unsub_link(doc: dict) -> str:
    return f"{BASE}/unsub/{doc['token']}"


async def set_unsub(db, token: str, off: bool) -> bool:
    d = await db.emails.find_one({"token": token}) if isinstance(token, str) and 10 <= len(token) <= 60 else None
    if not d:
        return False
    await db.emails.update_one({"_id": d["_id"]}, {"$set": {"unsub": off}})
    return True


def mask(addr: str) -> str:
    name, _, dom = addr.partition("@")
    return (name[:1] + "***@" + dom) if name else addr


async def public_list(db, tid: int, uid: int) -> list:
    """What a family member may see: masked addresses, whether each is confirmed, and which ones they added themselves."""
    out = []
    for d in await db.emails.find({"tid": tid}).sort("_id", 1).to_list():
        out.append({"id": hashlib.sha256(d["token"].encode()).hexdigest()[:10], "mail": mask(d["_id"]), "ok": d.get("ok") is not False,
                    "off": bool(d.get("unsub")), "mine": d.get("by") == f"u:{uid}"})
    return out


async def remove_mine(db, tid: int, uid: int, eid: str) -> bool:
    for d in await db.emails.find({"tid": tid, "by": f"u:{uid}"}).to_list():
        if hashlib.sha256(d["token"].encode()).hexdigest()[:10] == eid:
            await db.emails.delete_one({"_id": d["_id"]})
            return True
    return False


async def set_confirmed(db, token: str) -> bool:
    d = await db.emails.find_one({"token": token}) if isinstance(token, str) and 10 <= len(token) <= 60 else None
    if not d:
        return False
    await db.emails.update_one({"_id": d["_id"]}, {"$set": {"ok": True, "unsub": False}})
    return True


async def confirm_request(doc: dict, owner: str, fam_name: str) -> bool:
    """Asks the mailbox's owner to confirm (so nobody can sign up somebody else's address)."""
    link = f"{BASE}/confirm/{doc['token']}"
    lines = [f"Someone in the {fam_name} family asked to get an email when {owner} adds new photos, and gave this address.",
             "If that was you, please confirm it:"]
    text, html = wrap(owner, lines, link, "Yes, send me updates", unsub_link(doc))
    text += "\nIf it wasn't you, just ignore this email. Nothing will be sent to you.\n"
    return await send(doc["_id"], "Please confirm: photo updates by email", text, html, unsub_link(doc))


async def welcome(doc: dict, owner: str, fam_name: str, link: str, code: str = "", tg_url: str = "", vk_url: str = "") -> bool:
    """The setup email: three ways to get to the photos (website, Telegram, VK), each with what to do."""
    lines = [f"Hello! {owner} set up private photos for the {fam_name} family. Pick whichever way is easiest for you:"]
    lines.append("1) On the website (nothing to install): tap the button below." if link else "1) On the website: open " + f"{BASE}/web and enter your family code.")
    if tg_url:
        lines.append(f"2) In Telegram: open {tg_url} and press Start" + (f", then send this code: {code}" if code else "."))
    if vk_url:
        lines.append(f"{3 if tg_url else 2}) In VK: open {vk_url}, write a message" + (f", then send this code: {code}" if code else "."))
    lines.append("Your photos stay private. Please don't share the code or the link with anyone outside your family.")
    text, html = wrap(owner, lines, link or f"{BASE}/web", "Open my photos", unsub_link(doc))
    return await send(doc["_id"], f"{owner} set up your family's photos", text, html, unsub_link(doc))


async def invite(to: str, owner: str, fam_name: str, tg_link: str, vk_link: str, hours: int, name: str = "") -> bool:
    """A one-person invite by email (sent once, at the photographer's request; the address is not put on any list)."""
    a = clean(to)
    if not a:
        return False
    lines = [f"Hello{' ' + name if name else ''}! {owner} invited you to see the {fam_name} family's photos. Pick whichever way is easiest for you:",
             f"1) In Telegram: open {tg_link} and press Start."]
    if vk_link:
        lines.append(f"2) In VK: open {vk_link} and press Start.")
    lines.append(f"This invite is just for you. It works once and stops working after {hours} hours. Please don't share it.")
    text, html = wrap(owner, lines, tg_link, "Open in Telegram", "")
    return await send(a, f"{owner} invited you to see your photos", text, html)


async def notify(db, tids: list, owner: str, kind: str = "new") -> int:
    """The "new photos" note (or the gentle reminder) to every subscribed address of these families. Returns how many were sent."""
    n = 0
    for tid in tids:
        fam = await db.families.find_one({"thread_id": tid})
        if not fam:
            continue
        link = f"{BASE}/w/{fam['web']}" if fam.get("web") else f"{BASE}/web"  # (no private link made yet: the general page, where the family code works)
        for d in await db.emails.find({"tid": tid, "unsub": False, "ok": {"$ne": False}}).to_list():
            if kind == "new":
                subject, lines = f"New photos from {owner}", [f"{owner} added new photos for the {fam['name']} family. They're ready for you."]
            else:
                subject, lines = f"Your new photos are waiting", [f"{owner} added new photos a few days ago, and they're still waiting for you."]
            text, html = wrap(owner, lines, link, "Open my photos", unsub_link(d))
            if await send(d["_id"], subject, text, html, unsub_link(d)):
                n += 1
    return n


async def send_plain(to: str, subject: str, text: str, link: str = "", button: str = "") -> bool:
    """A nice-looking note for the photographer's own alerts (someone joined, photos waiting, ...)."""
    link = link or TG_URL
    button = button or "Open Telegram"
    subject = subject.strip()
    emoji = ""
    m = re.match(r"^(\S+)\s+(.*)$", subject)
    if m and not m.group(1)[0].isalnum():  # (a leading emoji becomes the big icon)
        emoji, title = m.group(1), m.group(2)
    else:
        title = subject
    def para(l: str) -> str:
        e = _html.escape(l.strip())
        e = re.sub(r"(https?://[^\s<]*[^\s<,.;:!?)])", r'<a href="\1" style="color:#d9500f">\1</a>', e)
        return f'<p style="margin:0 0 14px">{e}</p>'
    body = "".join(para(l) for l in text.split("\n") if l.strip())
    icon = f'<div style="font-size:38px;line-height:1;margin:0 0 10px">{_html.escape(emoji)}</div>' if emoji else ""
    btn = (f'<p style="margin:22px 0 4px"><a href="{_html.escape(link)}" style="background:#d9500f;color:#fff;text-decoration:none;'
           f'padding:12px 22px;border-radius:6px;font-weight:600;display:inline-block">{_html.escape(button)}</a></p>')
    html = ('<div style="font-family:Georgia,serif;background:#223f4c;padding:28px 12px"><div style="max-width:480px;margin:auto;background:#f6f3ee;'
            'border-radius:10px;overflow:hidden;color:#223f4c;font-size:16px;line-height:1.5">'
            f'<div style="background:#1a313c;padding:22px 26px;text-align:center;color:#f6f3ee">{icon}'
            f'<div style="font-size:20px;letter-spacing:.03em">{_html.escape(title)}</div></div>'
            f'<div style="padding:24px 26px 26px">{body}{btn}'
            f'<p style="margin:22px 0 0;padding-top:14px;border-top:1px solid #d8d2c6;font-size:12px;color:#6b7c82">'
            f'{_html.escape(FROM_NAME)} · an automatic note for you, the photographer</p></div></div></div>')
    return await send(to, subject, text + f"\n\n{button}: {link}", html)


def page(title: str, body: str, undo: str = "") -> bytes:
    link = f'<p><a href="{_html.escape(undo)}" style="color:#f5b54e">Undo</a></p>' if undo else ""
    return (f'<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{_html.escape(title)}</title>'
            '<body style="margin:0;min-height:100vh;display:grid;place-items:center;background:#223f4c;color:#e8eeed;font-family:Georgia,serif;text-align:center">'
            f'<div style="padding:24px;max-width:420px"><h1 style="font-weight:400;letter-spacing:.06em">{_html.escape(title)}</h1><p>{_html.escape(body)}</p>{link}</div>').encode()
