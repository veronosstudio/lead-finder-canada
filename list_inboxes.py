"""Read-only: list Instantly sending inboxes, grouped by domain, with the fields that show how they were bought."""
import os, requests, collections
H = {"Authorization": f"Bearer {os.environ['INSTANTLY_API_KEY'].strip()}"}
accs, after = [], None
while True:
    r = requests.get("https://api.instantly.ai/api/v2/accounts", headers=H, params={"limit": 100, **({"starting_after": after} if after else {})}, timeout=60).json()
    items = r.get("items") or []; accs += items
    after = r.get("next_starting_after")
    if not after or not items: break
if accs: print("fields:", sorted(accs[0].keys()))
by = collections.defaultdict(list)
for a in accs: by[a["email"].split("@")[1]].append(a)
for d, xs in sorted(by.items()):
    a = xs[0]
    print(f"{d}: {len(xs)} inboxes | provider {a.get('provider_code')} | " + " ".join(f"{k}={a.get(k)}" for k in sorted(a) if any(w in k.lower() for w in ("dfy","managed","setup","pre_warm","order","workspace","status","daily_limit"))))
