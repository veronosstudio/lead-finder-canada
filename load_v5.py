"""Email v5 (Kash, Nov 30): simple local-hustle 3-email sequence.
  python load_v5.py            read-only: show the new sequence and leads with no city
  python load_v5.py apply=yes  put it into both campaigns and fill blank cities
"""
import os, sys, time, requests
import export_instantly as X
APPLY = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a).get("apply") == "yes"
API = "https://api.instantly.ai/api/v2"
H = {"Authorization": f"Bearer {os.environ['INSTANTLY_API_KEY'].strip()}", "Content-Type": "application/json"}
SIG = ['<div><br></div>', '<div>Kash</div>', '<div><br></div>',
       '<div><span style="font-size:12px;color:#888888">Veronos Studio · 3503 18 St SW, Calgary, AB · Not interested? Reply "no" and I won\'t follow up.</span></div>']
def body(lines):
    return "".join("<div><br></div>" if l == "" else f"<div>{l}</div>" for l in lines) + "".join(SIG)
E1 = body(["{{greeting}}", "", "I'm Kash, I build websites for businesses throughout {{city}}.", "",
           "Came across {{coPoss}} site and it looks a little outdated. Would you be interested in seeing what I could build for you?"])
E2 = body(["{{greeting}}", "", "Forgot to mention, I build the site for free. After that it's just $199 a month, and that covers hosting, updates and any changes you want.", "",
           "No big upfront cost. Want me to throw something together for you?"])
E3 = body(["{{greeting}}", "", "Took another look at {{coPoss}} website. It {{notice}}", "",
           "You can check out my stuff at veronosstudio.com, and I'm happy to show you some examples of what I can build.", "",
           "Worth a quick look?"])
STEPS = [("website for {{companyName}}", E1, 3), ("", E2, 5), ("", E3, 1)]
def ik(method, path, **kw):
    for attempt in range(5):
        r = requests.request(method, API + path, headers=H, timeout=60, **kw)
        if r.status_code == 429: time.sleep(3 + attempt * 3); continue
        if not r.ok: raise RuntimeError(f"{method} {path} {r.status_code}: {r.text[:300]}")
        return r.json() if r.text else {}
    raise RuntimeError("rate limited")
for country, cid in X.CAMPAIGNS.items():
    c = ik("GET", f"/campaigns/{cid}")
    seqs = c["sequences"]
    old = seqs[0]["steps"]
    tmpl = {k: v for k, v in old[0].items() if k not in ("variants", "delay")}
    seqs[0]["steps"] = [{**tmpl, "delay": d, "variants": [{"subject": s, "body": b}]} for s, b, d in STEPS]
    print(f"[{country}] {len(old)} steps -> {len(STEPS)} steps")
    if APPLY:
        ik("PATCH", f"/campaigns/{cid}", json={"sequences": seqs})
        for i, st in enumerate(ik("GET", f"/campaigns/{cid}")["sequences"][0]["steps"], 1):
            v = st["variants"][0]; print(f"  now step{i} delay={st.get('delay')} subj={v.get('subject')!r} body={v.get('body','')[:160]!r}")
    # leads that have not finished the sequence and have no city
    after, blank = None, []
    while True:
        res = ik("POST", "/leads/list", json={"campaign": cid, "limit": 100, **({"starting_after": after} if after else {})})
        items = res.get("items") or []
        blank += [l for l in items if l.get("status") not in (-1, -2, -3, 3) and not ((l.get("payload") or {}).get("city") or "").strip()]
        after = res.get("next_starting_after")
        if not after or not items: break
        time.sleep(0.4)
    print(f"  leads with no city: {len(blank)}")
    for l in blank:
        p = dict(l.get("payload") or {}); p["city"] = "your area"
        if APPLY: ik("PATCH", f"/leads/{l['id']}", json={"custom_variables": p}); time.sleep(0.3)
    if APPLY and blank: print("  set to 'your area'")
