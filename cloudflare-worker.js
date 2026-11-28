// Free Cloudflare Worker: gives the website a nicer address (yourname.workers.dev), keeps the Render service awake,
// shows a friendly page when Render is down/asleep, and has a /status page.
// Set ORIGIN to your Render address (no trailing slash).
const ORIGIN = "https://dimasphotosbot-5787.onrender.com";
const CONTACT = "photosfromdima@yahoo.com";
const WAIT_MS = 25000; // how long to wait for Render before showing the "waking up" page

const page = (title, body, status, refresh) => new Response(
  `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">` +
  (refresh ? `<meta http-equiv="refresh" content="${refresh}">` : "") +
  `<title>${title}</title><meta name="theme-color" content="#0b7f70"><style>
  :root{--bg:#f4f8f7;--card:#fff;--tx:#12302c;--mut:#5b716d;--ac:#0b7f70}
  @media(prefers-color-scheme:dark){:root{--bg:#0e1a18;--card:#16262a;--tx:#e6f2ef;--mut:#9bb3ae;--ac:#3fc5b1}}
  body{margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;background:var(--bg);color:var(--tx);font:18px/1.5 system-ui,sans-serif;padding:16px;box-sizing:border-box}
  .c{max-width:420px;background:var(--card);border-radius:20px;padding:28px 24px;text-align:center;box-shadow:0 4px 24px rgba(0,0,0,.08)}
  h1{font-size:24px;margin:0 0 8px}p{margin:8px 0;color:var(--mut)}b{color:var(--tx)}.ok{color:var(--ac)}.dot{font-size:40px}
  a{color:var(--ac)}</style></head><body><div class="c">${body}</div></body></html>`,
  { status, headers: { "content-type": "text/html; charset=utf-8", "cache-control": "no-store" } });

const TELEGRAM = "https://t.me/dimaspicsbot";
const VK = "https://vk.com/club243799259";

// the home page: what this is, who Dima is, and the ways in (Telegram, VK, website)
const home = () => new Response(`<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Dima's Photos</title><meta name="description" content="Dima is a photographer. Your photos are delivered privately, just for your family."><meta name="theme-color" content="#0b7f70">
<link rel="icon" href="/icon-192.png"><link rel="apple-touch-icon" href="/icon-180.png">
<style>
:root{--bg:#f3f7f8;--card:#fff;--tx:#10262b;--mut:#566c72;--line:#dde8ea;--teal:#0b7f70;--blue:#1c6fb8;--amber:#f0a030;--coral:#e8604c;--green:#2e9e5b;--sh:0 6px 24px rgba(16,38,43,.08)}
@media(prefers-color-scheme:dark){:root{--bg:#0c1719;--card:#14262a;--tx:#e8f3f1;--mut:#9ab2b0;--line:#244046;--teal:#2fb8a4;--blue:#58a6ea;--amber:#f5b54e;--coral:#f0806e;--green:#5cc488;--sh:0 6px 24px rgba(0,0,0,.35)}}
*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:var(--bg);color:var(--tx);font:17px/1.6 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
a{color:inherit}
.top{position:sticky;top:0;z-index:5;background:color-mix(in srgb,var(--bg) 88%,transparent);backdrop-filter:blur(10px);border-bottom:1px solid var(--line)}
.top div{max-width:960px;margin:0 auto;padding:10px 16px;display:flex;align-items:center;gap:12px}
.top img{width:34px;height:34px;border-radius:9px}.top b{font-size:18px;flex:1}
.top a{text-decoration:none;font-size:15px;color:var(--mut);font-weight:600}.top a.go{color:#fff;background:var(--teal);padding:8px 14px;border-radius:10px}
@media(max-width:560px){.top a.n{display:none}}
.hero{background:linear-gradient(135deg,#0b7f70 0%,#0e8a8f 45%,#1c6fb8 100%);color:#fff;position:relative;overflow:hidden}
.hero:before,.hero:after{content:"";position:absolute;border-radius:50%;opacity:.18}
.hero:before{width:380px;height:380px;background:#f0a030;right:-120px;top:-140px}
.hero:after{width:300px;height:300px;background:#fff;left:-110px;bottom:-170px;opacity:.1}
.hero .in{max-width:960px;margin:0 auto;padding:54px 16px 60px;position:relative;z-index:1;text-align:center}
.hero img{width:96px;height:96px;border-radius:24px;box-shadow:0 8px 28px rgba(0,0,0,.3);border:3px solid rgba(255,255,255,.55)}
.hero h1{font-size:clamp(32px,7vw,48px);line-height:1.1;margin:18px 0 10px;letter-spacing:-.5px}
.hero p{font-size:clamp(17px,3.5vw,21px);margin:0 auto;max-width:32em;opacity:.95}
.hero .ru{font-size:15px;opacity:.8;margin-top:12px}
.btns{display:flex;flex-wrap:wrap;gap:12px;justify-content:center;margin:28px 0 0}
.b{display:inline-block;padding:14px 24px;border-radius:14px;font-weight:700;text-decoration:none;border:2px solid rgba(255,255,255,.7);color:#fff}
.b.p{background:#fff;color:#0b6b60;border-color:#fff;box-shadow:0 6px 18px rgba(0,0,0,.2)}
.w{max-width:960px;margin:0 auto;padding:0 16px}
section{padding:44px 0 6px}
h2{font-size:clamp(24px,5vw,30px);margin:0 0 6px;letter-spacing:-.3px}.lead{color:var(--mut);margin:0 0 22px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:14px}
.card{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:20px;box-shadow:var(--sh)}
.card h3{margin:12px 0 4px;font-size:18px}.card p{margin:0;color:var(--mut);font-size:16px}
.ic{width:46px;height:46px;border-radius:14px;display:grid;place-items:center;font-size:23px}
.steps{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:14px;counter-reset:s}
.step{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:20px;box-shadow:var(--sh);position:relative}
.step i{font-style:normal;width:38px;height:38px;border-radius:50%;display:grid;place-items:center;color:#fff;font-weight:800;margin-bottom:10px}
.step h3{margin:0 0 4px;font-size:18px}.step p{margin:0;color:var(--mut);font-size:16px}
.where{display:flex;flex-wrap:wrap;gap:10px;margin-top:18px}
.chip{padding:10px 16px;border-radius:12px;font-weight:700;text-decoration:none;color:#fff}
.cta{margin-top:44px;border-radius:22px;padding:30px 22px;text-align:center;color:#2b1a00;background:linear-gradient(135deg,#f6b73c,#f08a3c)}
.cta h2{margin-bottom:6px}.cta p{margin:0 0 14px;font-size:18px}
.cta a.m{display:inline-block;background:#10262b;color:#fff;text-decoration:none;font-weight:700;padding:13px 22px;border-radius:14px}
.foot{text-align:center;color:var(--mut);font-size:14px;padding:26px 0 36px}.foot a{color:var(--teal);font-weight:600}
</style></head><body>
<div class="top"><div><img src="/logo.png" alt="" onerror="this.style.display='none'"><b>Dima's Photos</b><a class="n" href="#how">How it works</a><a class="n" href="#contact">Contact</a><a class="go" href="/web">My photos</a></div></div>

<div class="hero"><div class="in"><img src="/logo.png" alt="Dima's Photos" onerror="this.style.display='none'">
<h1>Your photos, delivered privately</h1>
<p>Hi, I'm Dima, a photographer. After a session or an event, your photos wait here, just for your family.</p>
<div class="btns"><a class="b p" href="/web">📷 See my photos</a><a class="b" href="${TELEGRAM}">Telegram</a><a class="b" href="${VK}">ВКонтакте</a></div>
<p class="ru">Привет, я Дима, фотограф. Ваши фото ждут вас здесь, только для вашей семьи.</p></div></div>

<div class="w">
<section><h2>Everything in one place</h2><p class="lead">Simple for the whole family, on any phone.</p>
<div class="grid">
<div class="card"><div class="ic" style="background:#d7f0ea">🔒</div><h3>Private</h3><p>Only people with your family's code can see your photos. Never public.</p></div>
<div class="card"><div class="ic" style="background:#dbe9f8">📅</div><h3>By date and place</h3><p>Find any moment fast. Newest first, or pick a day or a place.</p></div>
<div class="card"><div class="ic" style="background:#fde3df">♥</div><h3>Favorites</h3><p>Tap the heart on the ones you love and see them all together.</p></div>
<div class="card"><div class="ic" style="background:#fdeccb">⬇️</div><h3>Full quality</h3><p>Save the originals to your phone, ready to print or share with family.</p></div>
</div></section>

<section id="how"><h2>How it works</h2><p class="lead">Three easy steps.</p>
<div class="steps">
<div class="step"><i style="background:var(--teal)">1</i><h3>Get your code</h3><p>After your session I send you a family code of 6 digits.</p></div>
<div class="step"><i style="background:var(--amber);color:#2b1a00">2</i><h3>Open the photos</h3><p>Use the website, Telegram or VK, whichever you like best.</p></div>
<div class="step"><i style="background:var(--coral)">3</i><h3>Enter your code</h3><p>That's it. Your family's photos appear, and I can remove anyone at any time.</p></div>
</div>
<div class="where"><a class="chip" style="background:var(--teal)" href="/web">🌐 Website</a><a class="chip" style="background:var(--blue)" href="${TELEGRAM}">✈️ Telegram</a><a class="chip" style="background:#2787f5" href="${VK}">💬 ВКонтакте</a></div>
</section>

<div class="cta" id="contact"><h2>Want photos taken?</h2><p>Write to me and let's plan your session.</p><a class="m" href="mailto:${CONTACT}">${CONTACT}</a></div>

<div class="foot">The photos are protected by copyright. Please don't post or forward them without asking.<br>© Dima Lazarev · <a href="/status">Is it working? (status)</a></div>
</div></body></html>`, { headers: { "content-type": "text/html; charset=utf-8", "cache-control": "public, max-age=300" } });

async function up() {  // is the real service answering?
  try {
    const r = await fetch(ORIGIN + "/", { signal: AbortSignal.timeout(WAIT_MS), redirect: "manual" });
    return r.status < 500;
  } catch (e) { return false; }
}

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    if (url.pathname === "/status") {
      const ok = await up();
      const when = new Date().toUTCString();
      return page("Status", ok
        ? `<div class="dot">✅</div><h1>Dima's Photos is <span class="ok">UP</span></h1><p>The website and the bot are running.</p><p>Checked ${when}</p>`
        : `<div class="dot">🛠️</div><h1>Dima's Photos is <b>DOWN</b></h1><p>It may be waking up or being fixed. This page checks again every 30 seconds.</p><p>Questions? <a href="mailto:${CONTACT}">${CONTACT}</a></p><p>Checked ${when}</p>`,
        ok ? 200 : 503, 30);
    }
    // the bare address shows the home page (the website itself is at /web)
    if (url.pathname === "/") return home();
    const target = new Request(ORIGIN + url.pathname + url.search, request);
    // the logo and the home-screen icons never change between updates: Cloudflare keeps a copy so they load fast (even while Render sleeps)
    const still = request.method === "GET" && /^\/(logo\.png|icon-(180|192|512)\.png)$/.test(url.pathname);
    if (still) {
      const hit = await caches.default.match(request);
      if (hit) return hit;
    }
    const stop = new AbortController();
    const timer = setTimeout(() => stop.abort(), WAIT_MS * 2);  // (only waits for the answer to start; long photo downloads are not cut off)
    try {
      const r = await fetch(target, { redirect: "manual", signal: stop.signal });
      clearTimeout(timer);
      if (still && r.status === 200) ctx.waitUntil(caches.default.put(request, r.clone()));
      if (r.status < 502 || r.status > 504) return r;  // all good (only gateway errors count as "down")
    } catch (e) { clearTimeout(timer); /* fall through to the friendly page */ }
    if ((request.headers.get("accept") || "").includes("text/html"))
      return page("We'll be right back",
        `<div class="dot">📷</div><h1>Dima's Photos will be right back</h1><p>It is waking up or being fixed. This page tries again by itself every 30 seconds.</p><p>Need something now? <a href="mailto:${CONTACT}">${CONTACT}</a></p>`,
        503, 30);
    return new Response(JSON.stringify({ error: "Dima's Photos is waking up or being fixed. Please try again in a minute." }),
      { status: 503, headers: { "content-type": "application/json", "retry-after": "30" } });
  },
  // runs on the schedule you set (every 5 minutes) so the free Render service doesn't fall asleep
  async scheduled() {
    await fetch(ORIGIN + "/").catch(() => {});
  },
};
