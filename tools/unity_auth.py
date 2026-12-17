import json, os, sys, re
import requests

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
BASE = "https://login.unity.com"

def show(label, r):
    print("====", label, r.status_code, r.headers.get("content-type"))
    print("history:", [(h.status_code, h.headers.get("location")) for h in r.history])
    txt = r.text
    print(txt[:6000])
    return r

def start():
    s = requests.Session()
    s.headers.update({"User-Agent": UA, "Accept": "application/json"})
    email = os.environ.get("RECOVERY_EMAIL") or "ilarionovilarion7@gmail.com"
    r = s.get(BASE + "/self-service/recovery/api", params={"return_to": "https://id.unity.com/"}, timeout=40)
    show("init recovery api", r)
    try:
        flow = r.json()
    except Exception as e:
        print("not json", e); return
    action = flow.get("ui", {}).get("action")
    csrf = ""
    for n in flow.get("ui", {}).get("nodes", []):
        if n.get("name") == "csrf_token":
            csrf = n.get("attributes", {}).get("value", "")
    print("ACTION", action, "CSRF", csrf[:20], "flowid", flow.get("id"))
    payload = {"method": "link", "email": email, "csrf_token": csrf}
    headers = {"Accept": "application/json", "Content-Type": "application/json", "User-Agent": UA, "Origin": BASE, "Referer": action or BASE}
    r2 = s.post(action, json=payload, headers=headers, timeout=40)
    show("submit recovery", r2)
    print("COOKIES", s.cookies.get_dict())

def submit():
    code = os.environ.get("ARG", "")
    s = requests.Session()
    s.headers.update({"User-Agent": UA, "Accept": "application/json"})
    # Try to use link/code from arg: if URL, extract flow and code
    flow_id = None
    token = code
    m = re.search(r'flow=([^&\s]+)', code)
    if m:
        flow_id = m.group(1)
    m2 = re.search(r'code=([^&\s]+)', code)
    if m2:
        token = m2.group(1)
    print("flow_id", flow_id, "token", token[:12])
    if flow_id:
        r = s.get(BASE + "/self-service/recovery/flows", params={"id": flow_id}, timeout=40)
        show("get flow", r)
    else:
        print("need flow id")
        return
    # to be implemented after seeing start response

if __name__ == "__main__":
    mode = os.environ.get("MODE", "start")
    if mode == "start":
        start()
    elif mode == "submit":
        submit()
