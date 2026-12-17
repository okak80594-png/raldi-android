import json, os, sys, re, base64, hashlib
import requests

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
BASE = "https://login.unity.com"
API = "https://api.unity.com"
ACTION_REQUEST_RESET = "4015885ee8ebc811f3d7e0945fdbad384cc8d11418"

def new_session():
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
    print("AUTH", r.status_code, r.url, "cookies", s.cookies.get_dict())
    return s

def reset_request():
    s = new_session()
    email = os.environ.get("RECOVERY_EMAIL") or "ilarionovilarion7@gmail.com"
    url = BASE + "/en/sign-in"
    headers = {
        "Next-Action": ACTION_REQUEST_RESET,
        "Accept": "text/x-component",
        "Content-Type": "text/plain;charset=UTF-8",
        "Origin": BASE,
        "Referer": url,
    }
    body = json.dumps([{"clientId": "unity-login-frontend", "userEmail": email}])
    r = s.post(url, data=body.encode(), headers=headers, timeout=40)
    print("RESET_REQ", r.status_code, r.headers.get("content-type"))
    print("headers", dict(r.headers))
    print(r.text[:4000])

if __name__ == "__main__":
    mode = os.environ.get("MODE", "reset-request")
    if mode == "reset-request":
        reset_request()
    else:
        print("unknown mode", mode)
