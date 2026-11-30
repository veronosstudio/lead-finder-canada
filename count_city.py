"""Read-only: how many leads in each campaign are in Calgary, contacted vs waiting, and by niche."""
import os, time, requests, collections
import export_instantly as X
H = {"Authorization": f"Bearer {os.environ['INSTANTLY_API_KEY'].strip()}", "Content-Type": "application/json"}
for country, cid in X.CAMPAIGNS.items():
    after, leads = None, []
    while True:
        r = requests.post("https://api.instantly.ai/api/v2/leads/list", headers=H, json={"campaign": cid, "limit": 100, **({"starting_after": after} if after else {})}, timeout=60).json()
        items = r.get("items") or []; leads += items
        after = r.get("next_starting_after")
        if not after or not items: break
        time.sleep(0.4)
    if leads: print(country, "payload keys:", sorted((leads[0].get("payload") or {}).keys()))
    def city(l):
        p = l.get("payload") or {}
        return (p.get("city") or p.get("City") or l.get("city") or "").strip().title()
    cities = collections.Counter(city(l) for l in leads)
    print(f"##### {country}: {len(leads)} leads; top cities:", cities.most_common(15))
    cal = [l for l in leads if "Calgary" in city(l)]
    print("  Calgary:", len(cal), "contacted", sum(1 for l in cal if l.get("timestamp_last_contact")), "waiting", sum(1 for l in cal if not l.get("timestamp_last_contact") and l.get("status") not in (-1,-2,-3,3)))
    print("  Calgary niches:", collections.Counter(((l.get("payload") or {}).get("niche") or (l.get("payload") or {}).get("category") or "?") for l in cal).most_common(15))
