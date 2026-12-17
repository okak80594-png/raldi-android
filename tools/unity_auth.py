import json, os, sys, re
import requests

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
BASE = "https://login.unity.com"

def show(label, r):
    print("====", label, r.status_code, r.headers.get("content-type"))
    print("history:", [(h.status_code, h.headers.get("location")) for h in r.history])
    txt = r.text
    print(txt[:5000])
    return r

def discover():
    s = requests.Session()
    s.headers.update({"User-Agent": UA, "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8", "Accept-Language": "en-US,en;q=0.9"})
    r = s.get(BASE + "/en/sign-in", timeout=40)
    print("SIGNIN", r.status_code, r.url, len(r.text))
    chunks = sorted(set(re.findall(r'/_next/static/chunks/[A-Za-z0-9_\-\.]+\.js', r.text)))
    print("CHUNKS", len(chunks))
    pats = [
        r'/self-service/[A-Za-z0-9_/\-]+',
        r'/v1/[A-Za-z0-9_/\-\.{}]+',
        r'/api/[A-Za-z0-9_/\-\.{}]+',
        r'https://api\.unity\.com/[A-Za-z0-9_/\-\.{}?=&]+',
        r'passwordReset[A-Za-z0-9_\.\-]*',
        r'resetPassword[A-Za-z0-9_\.\-]*',
        r'[A-Za-z0-9_\-]*forgot[A-Za-z0-9_\-]*',
        r'[A-Za-z0-9_\-]*recovery[A-Za-z0-9_\-]*',
    ]
    found = {p: set() for p in pats}
    kw = []
    for i, c in enumerate(chunks):
        try:
            rc = s.get("https://cdn.login.unity.com" + c, timeout=30)
        except Exception as e:
            print("chunk err", c, e); continue
        if rc.status_code != 200:
            print("chunk status", rc.status_code, c); continue
        t = rc.text
        for p in pats:
            for m in re.findall(p, t):
                found[p].add(m)
        for m in re.finditer(r'(?i)(forgot|password-reset|passwordResetRequest|reset-password|recovery)', t):
            a = max(0, m.start()-160); b = min(len(t), m.end()+220)
            kw.append(t[a:b])
    for p, vals in found.items():
        print("PAT", p, "=>", sorted(vals)[:80])
    seen = set(); out = 0
    for k in kw:
        if k in seen: continue
        seen.add(k)
        if len(seen) <= 60:
            print("KW", k.replace("\n", " ")[:400])
    print("KW_TOTAL", len(seen))

def start():
    s = requests.Session()
    s.headers.update({"User-Agent": UA, "Accept": "application/json"})
    r = s.get(BASE + "/self-service/recovery/api", params={"return_to": "https://id.unity.com/"}, timeout=40)
    show("init recovery api", r)

def submit():
    print("submit placeholder", os.environ.get("ARG","")[:50])

if __name__ == "__main__":
    mode = os.environ.get("MODE", "start")
    if mode == "start":
        start()
    elif mode == "submit":
        submit()
    elif mode == "discover":
        discover()
