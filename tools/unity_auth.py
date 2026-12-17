import json, os, sys, re, base64, hashlib
import requests

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
BASE = "https://login.unity.com"
API = "https://api.unity.com"

def show(label, r, n=3000):
    print("====", label, r.status_code, r.headers.get("content-type"))
    print("history:", [(h.status_code, h.headers.get("location")) for h in r.history])
    print(r.text[:n])
    return r

def discover():
    s = requests.Session()
    s.headers.update({"User-Agent": UA, "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8", "Accept-Language": "en-US,en;q=0.9"})
    verifier = base64.urlsafe_b64encode(os.urandom(48)).decode().rstrip("=")
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).decode().rstrip("=")
    params = {
        "client_id": "unity-login-frontend",
        "response_type": "code",
        "redirect_uri": "https://login.unity.com/auth/unity_login/callback",
        "login_uri": "https://login.unity.com",
        "locale": "en_US",
        "is_reg": "false",
        "code_challenge": challenge,
        "code_challenge_method": "S256",
    }
    r = s.get(API + "/v1/oauth2/authorize", params=params, timeout=40)
    print("AUTH", r.status_code, r.url)
    print("history:", [(h.status_code, h.headers.get("location")) for h in r.history])
    print("cookies:", s.cookies.get_dict())
    print("html len", len(r.text))
    print("title", re.findall(r'<title>(.*?)</title>', r.text)[:2])
    open("/tmp/page.html","w").write(r.text)
    chunks = sorted(set(re.findall(r'/_next/static/chunks/[A-Za-z0-9_\-\.]+\.js', r.text)))
    print("CHUNKS", len(chunks))
    pats = [
        r'/v1/[A-Za-z0-9_/\-\.{}]+',
        r'/api/[A-Za-z0-9_/\-\.{}]+',
        r'https://api\.unity\.com/[A-Za-z0-9_/\-\.{}?=&]+',
        r'conversations?[A-Za-z0-9_/\-\.{}]*',
    ]
    found = {p: set() for p in pats}
    kws = []
    import os as _os
    _os.makedirs("chunks", exist_ok=True)
    for c in chunks:
        try:
            rc = s.get("https://cdn.login.unity.com" + c, timeout=30)
        except Exception as e:
            print("chunk err", c, e); continue
        if rc.status_code != 200:
            continue
        t = rc.text
        open("chunks/" + c.split("/")[-1], "w").write(t)
        for p in pats:
            for m in re.findall(p, t):
                found[p].add(m)
        for m in re.finditer(r'(?i)(reset-password-request|resetPasswordRequest|forgotPassword|forgot|/password|recovery)', t):
            a = max(0, m.start()-200); b = min(len(t), m.end()+300)
            kws.append((c, t[a:b]))
    for p, vals in found.items():
        print("PAT", p, "=>", sorted(vals)[:100])
    # print selected keyword contexts, dedup by snippet
    seen=set(); cnt=0
    for c, k in kws:
        kk = k[:300]
        if kk in seen: continue
        seen.add(kk)
        if any(x in k.lower() for x in ("reset-password", "resetpassword", "forgot", "passwordreset")):
            print("KW", c.split("/")[-1][:20], k.replace("\n"," ")[:500])
            cnt += 1
            if cnt >= 30: break
    print("KW_SHOWN", cnt, "of", len(kws))
    # Print text content visible on page
    txt = re.sub(r'<script.*?</script>', ' ', r.text, flags=re.S)
    txt = re.sub(r'<style.*?</style>', ' ', txt, flags=re.S)
    txt = re.sub(r'<[^>]+>', ' ', txt)
    txt = re.sub(r'\s+', ' ', txt)
    print("VISIBLE", txt[:2500])

if __name__ == "__main__":
    discover()
