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

const LEAF = "<svg xmlns='http://www.w3.org/2000/svg' width='34' height='34' viewBox='0 0 34 34'><g fill='%23222a29'><path d='M2 20c6-1 10-5 11-12 6 3 8 9 4 15-4 3-10 2-15-3z'/><path d='M20 30c0-6 3-10 9-12 2 6-1 12-7 14z'/><circle cx='28' cy='6' r='2.6'/><circle cx='6' cy='30' r='2'/></g><path d='M4 10c8 2 14-2 18-8M12 30c6-6 12-8 20-6' stroke='%23222a29' stroke-width='1.6' fill='none'/></svg>";
// the home page: what this is, who Dima is, and the ways in (Telegram, VK, website)
const home = () => new Response(`<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Dima's Photos</title><meta name="description" content="Dima is a photographer. Your photos are delivered privately, just for your family."><meta name="theme-color" content="#2f5563">
<link rel="icon" href="/icon-192.png"><link rel="apple-touch-icon" href="/icon-180.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Italiana&family=Jost:wght@400;500;600&display=swap" rel="stylesheet">
<style>
:root{--ink:#e6ebea;--mut:#b4c6cb;--line:rgba(230,235,234,.22);--card:rgba(255,255,255,.07);--or:#e8591a;--or2:#f08a3c;--deep:#1f3d4a;--serif:"Italiana","Cormorant Garamond",Georgia,serif;--sans:"Jost",system-ui,-apple-system,"Segoe UI",sans-serif}
*{box-sizing:border-box}html{scroll-behavior:smooth;background:#223f4c}
body{margin:0;color:var(--ink);font:17px/1.65 var(--sans);min-height:100vh;
background:
 linear-gradient(100deg,transparent 0 6%,rgba(255,255,255,.09) 11%,transparent 21%),
 linear-gradient(96deg,transparent 28%,rgba(255,255,255,.06) 36%,transparent 47%),
 linear-gradient(104deg,transparent 58%,rgba(255,255,255,.1) 65%,transparent 77%),
 radial-gradient(120% 60% at 15% 0%,rgba(255,255,255,.16),transparent 60%),
 linear-gradient(165deg,#4b7787 0%,#35606f 38%,#2a4f5e 70%,#223f4c 100%) #223f4c}
a{color:inherit}.w{max-width:1000px;margin:0 auto;padding:0 18px}
.top{display:flex;align-items:center;gap:14px;padding:16px 0}
.top b{font:400 22px var(--serif);letter-spacing:.14em;flex:1}
.top a{text-decoration:none;font-size:14px;letter-spacing:.12em;text-transform:uppercase;color:var(--mut)}
.rib{background:var(--or);color:#fff!important;padding:9px 16px 13px;font-weight:600;clip-path:polygon(0 0,100% 0,100% 100%,50% 82%,0 100%)}
@media(max-width:560px){.top a.n{display:none}}
.hero{display:grid;grid-template-columns:1.25fr 1fr;gap:34px;align-items:center;padding:34px 0 20px}
@media(max-width:780px){.hero{grid-template-columns:1fr;text-align:center;gap:26px}}
.ttl{position:relative;padding:26px 28px;display:inline-block}
.ttl:before,.ttl:after{content:"";position:absolute;width:64px;height:64px;border:2px solid var(--ink);opacity:.85}
.ttl:before{left:0;top:0;border-right:0;border-bottom:0}.ttl:after{right:0;bottom:0;border-left:0;border-top:0}
h1{font:400 clamp(44px,10vw,84px)/1.02 var(--serif);letter-spacing:.09em;margin:0;text-transform:uppercase}
.sub{font-size:clamp(17px,3.6vw,20px);color:var(--ink);margin:18px 0 0;max-width:30em}.hero .ru{font-size:15px;color:var(--mut);margin:10px 0 0}
@media(max-width:780px){.sub{margin-left:auto;margin-right:auto}}
.btns{display:flex;flex-wrap:wrap;gap:12px;margin:26px 0 0}@media(max-width:780px){.btns{justify-content:center}}
.b{display:inline-block;padding:13px 24px;font-weight:600;letter-spacing:.06em;text-decoration:none;border:1.5px solid var(--line);border-radius:4px;color:var(--ink);text-transform:uppercase;font-size:14px}
.b.p{background:var(--or);border-color:var(--or);color:#fff;box-shadow:0 8px 22px rgba(232,89,26,.35)}
.frame{justify-self:center;width:min(300px,78vw);aspect-ratio:3/4;padding:26px;border-radius:30px;
background:url("data:image/svg+xml;utf8,__LEAF__") #2d3a39;box-shadow:0 18px 44px rgba(0,0,0,.35)}
.frame div{width:100%;height:100%;border-radius:18px;background:radial-gradient(90% 70% at 50% 35%,#6fa0ad,#2d5361);display:grid;place-items:center;overflow:hidden}
.frame img{width:62%;border-radius:22px;box-shadow:0 10px 26px rgba(0,0,0,.35)}
section{padding:46px 0 4px}
h2{font:400 clamp(28px,6vw,38px) var(--serif);letter-spacing:.1em;text-transform:uppercase;margin:0 0 6px;text-align:center}
.lead{color:var(--mut);margin:0 0 24px;text-align:center}
.rule{width:70px;height:2px;background:var(--or);margin:10px auto 14px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(215px,1fr));gap:14px}
.card{background:var(--card);border:1px solid var(--line);border-radius:6px;padding:22px 20px;backdrop-filter:blur(3px)}
.card h3{margin:12px 0 4px;font:400 22px var(--serif);letter-spacing:.06em}.card p{margin:0;color:var(--mut);font-size:16px}
.ic{width:46px;height:46px;border:1.5px solid var(--line);border-radius:50%;display:grid;place-items:center;font-size:21px}
.steps{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:14px}
.step{background:var(--card);border:1px solid var(--line);border-radius:6px;padding:22px 20px}
.step i{font:400 44px/1 var(--serif);font-style:normal;color:var(--or2)}
.step h3{margin:6px 0 4px;font:400 22px var(--serif);letter-spacing:.06em}.step p{margin:0;color:var(--mut);font-size:16px}
.where{display:flex;flex-wrap:wrap;gap:10px;justify-content:center;margin-top:22px}
.cta{margin:46px 0 0;padding:34px 22px;text-align:center;background:linear-gradient(135deg,var(--or),var(--or2));color:#fff;border-radius:6px}
.cta h2{margin-bottom:4px}.cta p{margin:0 0 16px;font-size:18px}
.cta a{display:inline-block;background:var(--deep);color:#fff;text-decoration:none;font-weight:600;padding:13px 22px;border-radius:4px;letter-spacing:.04em}
.foot{text-align:center;color:var(--mut);font-size:14px;padding:28px 0 40px}.foot a{color:var(--ink)}
</style></head><body><div class="w">
<div class="top"><b>DIMA'S PHOTOS</b><a class="n" href="#how">How it works</a><a class="n" href="#contact">Contact</a><a class="rib" href="/web">My photos</a></div>

<div class="hero"><div>
<div class="ttl"><h1>Dima's<br>Photos</h1></div>
<p class="sub">Hi, I'm Dima, a photographer. After a session or an event, your photos wait here, privately, just for your family.</p>
<div class="btns"><a class="b p" href="/web">See my photos</a><a class="b" href="${TELEGRAM}">Telegram</a><a class="b" href="${VK}">ВКонтакте</a></div>
<p class="ru">Привет, я Дима, фотограф. Ваши фото ждут вас здесь, только для вашей семьи.</p></div>
<div class="frame"><div><img src="/logo.png" alt="Dima's Photos" onerror="this.style.display='none'"></div></div></div>

<section><h2>Everything in one place</h2><div class="rule"></div><p class="lead">Simple for the whole family, on any phone.</p>
<div class="grid">
<div class="card"><div class="ic">🔒</div><h3>Private</h3><p>Only people with your family's code can see your photos. Never public.</p></div>
<div class="card"><div class="ic">📅</div><h3>By date and place</h3><p>Find any moment fast. Newest first, or pick a day or a place.</p></div>
<div class="card"><div class="ic">♥</div><h3>Favorites</h3><p>Tap the heart on the ones you love and see them all together.</p></div>
<div class="card"><div class="ic">⬇</div><h3>Full quality</h3><p>Save the originals to your phone, ready to print or share with family.</p></div>
</div></section>

<section id="how"><h2>How it works</h2><div class="rule"></div><p class="lead">Three easy steps.</p>
<div class="steps">
<div class="step"><i>1</i><h3>Get your code</h3><p>After your session I send you a family code of 6 digits.</p></div>
<div class="step"><i>2</i><h3>Open the photos</h3><p>Use the website, Telegram or VK, whichever you like best.</p></div>
<div class="step"><i>3</i><h3>Enter your code</h3><p>That's it. Your family's photos appear, and I can remove anyone at any time.</p></div>
</div>
<div class="where"><a class="b p" href="/web">Website</a><a class="b" href="${TELEGRAM}">Telegram</a><a class="b" href="${VK}">ВКонтакте</a></div>
</section>

<div class="cta" id="contact"><h2>Want photos taken?</h2><p>Write to me and let's plan your session.</p><a href="mailto:${CONTACT}">${CONTACT}</a></div>

<div class="foot">The photos are protected by copyright. Please don't post or forward them without asking.<br>© Dima Lazarev · <a href="/status">Is it working? (status)</a></div>
</div></body></html>`.replace("__LEAF__", LEAF), { headers: { "content-type": "text/html; charset=utf-8", "cache-control": "public, max-age=300" } });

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
