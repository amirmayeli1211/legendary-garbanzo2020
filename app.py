from __future__ import annotations

import os
import re
import uuid
from urllib.parse import urlencode, urlsplit

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse, PlainTextResponse

from runtime import get_or_create_uuid

app = FastAPI(title="P-X", docs_url=None, redoc_url=None, openapi_url=None)


PAGE = r'''<!doctype html>
<html lang="fa" dir="rtl">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#090c16">
  <meta name="description" content="P-X؛ پنل ساده برای دریافت کانفیگ VLESS روی دامنهٔ خودتان.">
  <meta name="robots" content="noindex,nofollow">
  <title>P-X — کانفیگ VLESS</title>
  <style>
    :root{color-scheme:dark;--bg:#090c16;--panel:#111725;--panel2:#141d2d;--line:#253149;--text:#f1f4fb;--muted:#9ba8bd;--purple:#9d8cff;--mint:#71e0c0;--shadow:0 28px 80px rgba(0,0,0,.38)}
    *{box-sizing:border-box}html{min-height:100%;background:var(--bg)}body{margin:0;min-height:100vh;color:var(--text);font-family:Vazirmatn,IRANSans,Tahoma,"Segoe UI",sans-serif;background:radial-gradient(ellipse at 82% 6%,rgba(91,79,187,.24),transparent 37%),radial-gradient(ellipse at 8% 66%,rgba(52,144,137,.11),transparent 34%),linear-gradient(145deg,#090c16 0%,#0d1220 55%,#090d17 100%);overflow-x:hidden}
    body:before{content:"";position:fixed;inset:0;pointer-events:none;opacity:.18;background-image:linear-gradient(rgba(255,255,255,.035) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.035) 1px,transparent 1px);background-size:52px 52px;mask-image:linear-gradient(to bottom,black,transparent 76%)}
    .shell{position:relative;max-width:1080px;width:calc(100% - 40px);margin:0 auto}.topbar{height:92px;display:flex;align-items:center;justify-content:space-between;border-bottom:1px solid rgba(255,255,255,.07)}.brand{display:flex;align-items:center;gap:12px;font-weight:800;letter-spacing:.08em;font-size:17px;direction:ltr}.brand-mark{width:39px;height:39px;border:1px solid rgba(157,140,255,.38);border-radius:13px;background:linear-gradient(145deg,rgba(157,140,255,.2),rgba(113,224,192,.08));display:grid;place-items:center;color:#c8bdff;box-shadow:inset 0 1px rgba(255,255,255,.1)}.brand-mark svg{width:20px;height:20px}.brand small{display:block;color:#77849a;font-size:9px;font-weight:600;letter-spacing:.19em;margin-top:2px}.badge{direction:rtl;display:flex;align-items:center;gap:9px;padding:9px 13px;border:1px solid rgba(113,224,192,.18);border-radius:30px;background:rgba(113,224,192,.055);color:#b2eadb;font-size:12px}.dot{width:7px;height:7px;border-radius:50%;background:var(--mint);box-shadow:0 0 12px rgba(113,224,192,.8)}
    main{padding:62px 0 54px}.intro{text-align:center;max-width:650px;margin:0 auto 34px}.eyebrow{display:inline-flex;align-items:center;gap:8px;color:#c4b9ff;font-size:12px;font-weight:700;letter-spacing:.02em;border:1px solid rgba(157,140,255,.22);background:rgba(157,140,255,.07);padding:8px 12px;border-radius:30px}.eyebrow svg{width:15px;height:15px}.intro h1{font-size:clamp(30px,5vw,48px);line-height:1.35;letter-spacing:-.04em;margin:17px 0 10px}.intro h1 span{background:linear-gradient(100deg,#bdb1ff 12%,#78e5cc 94%);background-clip:text;-webkit-background-clip:text;color:transparent}.intro p{color:var(--muted);font-size:15px;line-height:2;margin:0}
    .layout{display:grid;grid-template-columns:minmax(0,1.45fr) minmax(260px,.8fr);gap:18px;align-items:stretch}.card{border:1px solid rgba(160,178,211,.13);background:linear-gradient(145deg,rgba(20,29,45,.94),rgba(14,20,33,.97));border-radius:22px;box-shadow:var(--shadow);backdrop-filter:blur(18px)}.config-card{padding:25px}.card-head{display:flex;align-items:center;justify-content:space-between;gap:14px;margin-bottom:21px}.card-title{display:flex;align-items:center;gap:12px}.card-icon{width:42px;height:42px;display:grid;place-items:center;border-radius:13px;background:rgba(157,140,255,.11);color:#c3b7ff;border:1px solid rgba(157,140,255,.16)}.card-icon svg{width:20px;height:20px}.card-title h2{font-size:17px;margin:0 0 4px}.card-title p{font-size:12px;color:#8997ac;margin:0}.protocol{font-size:11px;font-weight:800;letter-spacing:.09em;color:#b8f1e1;background:rgba(113,224,192,.08);border:1px solid rgba(113,224,192,.17);padding:7px 10px;border-radius:8px;direction:ltr}
    .label-row{display:flex;justify-content:space-between;align-items:center;margin-bottom:9px;font-size:12px;color:#aab6c8}.label-row .ready{display:flex;align-items:center;gap:6px;color:#84d8be}.label-row .ready .dot{width:6px;height:6px}.config-box{position:relative}.config-text{display:block;width:100%;height:112px;resize:vertical;border-radius:13px;border:1px solid #29364d;background:#0a101b;color:#d5dcec;padding:14px;font:12px/1.8 ui-monospace,SFMono-Regular,Consolas,monospace;text-align:left;direction:ltr;overflow-wrap:anywhere;outline:none}.config-text:focus{border-color:rgba(157,140,255,.7);box-shadow:0 0 0 3px rgba(157,140,255,.1)}.config-text::placeholder{color:#66748a}.actions{display:flex;gap:10px;margin-top:12px}.copy-btn{width:100%;height:48px;border:0;border-radius:12px;background:linear-gradient(110deg,#a596ff,#7cdbc6);color:#101521;font:700 14px inherit;font-family:inherit;font-size:14px;font-weight:800;cursor:pointer;display:flex;align-items:center;justify-content:center;gap:9px;transition:transform .2s,filter .2s}.copy-btn:hover{filter:brightness(1.06);transform:translateY(-1px)}.copy-btn:disabled{opacity:.55;cursor:wait;transform:none}.copy-btn svg{width:17px;height:17px}.copy-btn.done{background:linear-gradient(110deg,#70dfbd,#8be8c4)}.note{display:flex;gap:8px;color:#8391a7;font-size:11px;line-height:1.9;margin:13px 1px 0}.note svg{width:15px;height:15px;flex:none;margin-top:2px;color:#9e91eb}
    .side-card{padding:25px;display:flex;flex-direction:column}.side-card h2{font-size:16px;margin:0 0 18px}.steps{display:grid;gap:17px}.step{display:grid;grid-template-columns:30px 1fr;gap:11px;align-items:start}.step-no{height:28px;width:28px;border-radius:9px;background:rgba(157,140,255,.1);color:#c1b6ff;border:1px solid rgba(157,140,255,.15);display:grid;place-items:center;font-size:12px;font-weight:800;direction:ltr}.step p{margin:2px 0 0;color:#a2aec0;font-size:12px;line-height:1.9}.side-divider{height:1px;background:rgba(255,255,255,.07);margin:22px 0 17px}.details{display:grid;gap:12px}.detail{display:flex;justify-content:space-between;gap:12px;font-size:12px}.detail span:first-child{color:#8190a7}.detail span:last-child{color:#d4dceb;direction:ltr;font-family:ui-monospace,Consolas,monospace}.side-foot{margin-top:auto;padding-top:21px;color:#6f7f96;font-size:11px;line-height:1.8}.error{display:none;border:1px solid rgba(255,126,126,.28);background:rgba(255,90,90,.08);color:#ffc2c2;border-radius:10px;padding:11px 13px;margin-top:11px;font-size:12px;line-height:1.8}.error.show{display:block}.footer{display:flex;justify-content:space-between;gap:16px;border-top:1px solid rgba(255,255,255,.07);padding:18px 0 24px;color:#6f7c90;font-size:11px}.footer strong{color:#8f9cb1;font-weight:600}.loader{display:inline-block;width:13px;height:13px;border:2px solid rgba(255,255,255,.2);border-top-color:#bcb0ff;border-radius:50%;animation:spin .8s linear infinite}@keyframes spin{to{transform:rotate(360deg)}}
    @media(max-width:760px){.shell{width:calc(100% - 28px)}.topbar{height:75px}main{padding:42px 0 37px}.intro{margin-bottom:25px}.intro p{font-size:13px}.layout{grid-template-columns:1fr}.config-card,.side-card{padding:20px;border-radius:18px}.side-card{min-height:270px}.side-foot{margin-top:20px}.footer{font-size:10px}.badge{font-size:11px;padding:8px 10px}}
    @media(max-width:390px){.brand{font-size:15px}.badge{gap:6px}.card-head{align-items:flex-start}.protocol{margin-top:4px}.config-text{height:125px}.footer{flex-direction:column;gap:5px}}
  </style>
</head>
<body>
  <div class="shell">
    <nav class="topbar" aria-label="نوار بالا">
      <div class="brand"><div class="brand-mark" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none"><path d="M5 18.5 12 5l7 13.5M8 13h8" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg></div><div>P-X<small>XRAY PANEL</small></div></div>
      <div class="badge"><span class="dot"></span><span id="top-status">در حال آماده‌سازی</span></div>
    </nav>
    <main>
      <header class="intro">
        <div class="eyebrow"><svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M12 3.5 19 6v5.3c0 4.4-2.9 7.4-7 9.2-4.1-1.8-7-4.8-7-9.2V6l7-2.5Z" stroke="currentColor" stroke-width="1.5"/><path d="m9 12 2 2 4-4" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>ساده، سبک، آمادهٔ اتصال</div>
        <h1>اتصال شما، <span>بدون پیچیدگی</span></h1>
        <p>یک کانفیگ VLESS آماده، روی دامنهٔ همین پنل. کپی کنید و در کلاینت سازگار وارد کنید.</p>
      </header>
      <div class="layout">
        <section class="card config-card" aria-labelledby="config-title">
          <div class="card-head">
            <div class="card-title"><div class="card-icon" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none"><rect x="4" y="5" width="16" height="14" rx="3" stroke="currentColor" stroke-width="1.6"/><path d="m8 10 2 2-2 2m4 0h4" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg></div><div><h2 id="config-title">کانفیگ اتصال شما</h2><p>برای واردکردن در کلاینت VLESS</p></div></div>
            <span class="protocol">VLESS</span>
          </div>
          <div class="label-row"><span>آدرس کانفیگ</span><span class="ready"><span class="dot"></span><span id="config-status">در حال ساخت</span></span></div>
          <div class="config-box"><textarea id="config" class="config-text" readonly spellcheck="false" aria-label="کانفیگ VLESS" placeholder="در حال دریافت کانفیگ…"></textarea></div>
          <div id="error" class="error" role="alert"></div>
          <div class="actions"><button class="copy-btn" id="copy" type="button" disabled><svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><rect x="8" y="8" width="11" height="12" rx="2" stroke="currentColor" stroke-width="1.7"/><path d="M16 8V6a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v9a2 2 0 0 0 2 2h2" stroke="currentColor" stroke-width="1.7"/></svg><span>کپی کانفیگ</span></button></div>
          <div class="note"><svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><circle cx="12" cy="12" r="9" stroke="currentColor" stroke-width="1.5"/><path d="M12 11v5m0-8h.01" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/></svg><span>این کانفیگ برای هرکسی که به پنل دسترسی دارد قابل مشاهده است؛ آن را فقط با افراد مورداعتماد به‌اشتراک بگذارید.</span></div>
        </section>
        <aside class="card side-card" aria-label="راهنمای اتصال">
          <div><h2>چطور وصل شوم؟</h2><div class="steps">
            <div class="step"><span class="step-no">01</span><p>روی «کپی کانفیگ» بزنید.</p></div>
            <div class="step"><span class="step-no">02</span><p>در برنامهٔ سازگار با VLESS، گزینهٔ افزودن یا واردکردن از کلیپ‌بورد را انتخاب کنید.</p></div>
            <div class="step"><span class="step-no">03</span><p>کانفیگ P-X را انتخاب و اتصال را فعال کنید.</p></div>
          </div></div>
          <div class="side-divider"></div>
          <div class="details"><div class="detail"><span>دامنه</span><span id="domain">—</span></div><div class="detail"><span>پورت اتصال</span><span>443</span></div><div class="detail"><span>انتقال</span><span>TLS · WebSocket</span></div></div>
          <div class="side-foot">کانفیگ به‌صورت خودکار با دامنهٔ جاری پنل هماهنگ می‌شود.</div>
        </aside>
      </div>
    </main>
    <footer class="footer"><span><strong>P-X</strong> · نسخهٔ اولیه</span><span>یک کانفیگ، بدون تنظیمات اضافه</span></footer>
  </div>
  <script>
    const configField=document.getElementById('config');
    const copyButton=document.getElementById('copy');
    const copyLabel=copyButton.querySelector('span');
    const errorBox=document.getElementById('error');
    async function loadConfig(){
      try{
        const response=await fetch('/api/config',{headers:{'Accept':'application/json'},cache:'no-store'});
        if(!response.ok) throw new Error('پاسخی از سرویس دریافت نشد.');
        const data=await response.json();
        configField.value=data.uri;
        document.getElementById('domain').textContent=data.host;
        document.getElementById('top-status').textContent='سرویس آماده است';
        document.getElementById('config-status').textContent='آمادهٔ کپی';
        copyButton.disabled=false;
      }catch(e){
        document.getElementById('top-status').textContent='اتصال برقرار نشد';
        document.getElementById('config-status').textContent='خطا';
        errorBox.textContent=e.message||'ساخت کانفیگ ناموفق بود. صفحه را دوباره بارگذاری کنید.';
        errorBox.classList.add('show');
      }
    }
    copyButton.addEventListener('click',async()=>{
      if(!configField.value)return;
      try{await navigator.clipboard.writeText(configField.value)}catch(_){configField.focus();configField.select();document.execCommand('copy')}
      copyButton.classList.add('done');copyLabel.textContent='کپی شد';
      window.setTimeout(()=>{copyButton.classList.remove('done');copyLabel.textContent='کپی کانفیگ'},1700);
    });
    loadConfig();
  </script>
</body>
</html>'''


def public_host(request: Request) -> str:
    """Use Railway's original host header, with safe local/deployment fallbacks."""
    candidates = (
        request.headers.get("x-forwarded-host"),
        request.headers.get("host"),
        os.getenv("PUBLIC_DOMAIN"),
        os.getenv("RAILWAY_PUBLIC_DOMAIN"),
    )
    for raw in candidates:
        if not raw:
            continue
        raw = raw.split(",", 1)[0].strip()
        if not raw or any(ch in raw for ch in " /\\@?#"):
            continue
        try:
            host = urlsplit("//" + raw).hostname
            if not host:
                continue
            host = host.rstrip(".").encode("idna").decode("ascii").lower()
        except (UnicodeError, ValueError):
            continue
        if len(host) > 253 or not re.fullmatch(r"[a-z0-9.-]+", host):
            continue
        if host.startswith(".") or host.endswith(".") or ".." in host:
            continue
        return host
    return "localhost"


@app.get("/", response_class=HTMLResponse)
def home() -> HTMLResponse:
    return HTMLResponse(PAGE, headers={"Cache-Control": "no-store"})


@app.get("/api/config")
def config(request: Request) -> JSONResponse:
    host = public_host(request)
    client_id = get_or_create_uuid()
    query = urlencode(
        {
            "encryption": "none",
            "security": "tls",
            "sni": host,
            "type": "ws",
            "host": host,
            "path": "/ws",
        }
    )
    uri = f"vless://{client_id}@{host}:443?{query}#P-X"
    return JSONResponse(
        {
            "name": "P-X",
            "host": host,
            "port": 443,
            "network": "ws",
            "path": "/ws",
            "uuid": client_id,
            "uri": uri,
        },
        headers={"Cache-Control": "no-store, max-age=0"},
    )


@app.get("/healthz")
def health() -> JSONResponse:
    return JSONResponse({"status": "ok", "service": "P-X"})


@app.get("/robots.txt", response_class=PlainTextResponse)
def robots() -> PlainTextResponse:
    return PlainTextResponse("User-agent: *\nDisallow: /\n")
