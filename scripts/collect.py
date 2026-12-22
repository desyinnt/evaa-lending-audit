"""EVAA: rebuild the attack from the Main Pool's public TON events."""
import calendar
from common import *

API = "https://tonapi.io/v2"
POOL = "0:bcad466a47fa565750729565253cd073ca24d856804499090c2100d95c809f9e"
HELPER = "0:1ab4856b75070f1c4bc17b91138ca4d46acad0de6b7208b7421e38a4ce5e1074"
BORROWER = "0:7f8c94a217672f63fdaaea896bc6787cd53567333b9b17956a73275eafff4ef5"


def ts(s):
    return calendar.timegm(time.strptime(s, "%Y-%m-%d %H:%M:%S"))


events, cursor = [], ""
for _ in range(5):
    d = http(API + "/accounts/%s/events?limit=100&start_date=%d&end_date=%d%s" % (POOL, ts("2026-12-19 04:00:00"), ts("2026-12-19 05:40:00"), cursor))
    events += d["events"]
    if len(d["events"]) < 100:
        break
    cursor = "&before_lt=%d" % d["next_from"]
    time.sleep(1.2)
steps, borrowed, cycled, moved = [], {}, 0, {"to_helper": 0.0, "to_pool": 0.0}
for x in sorted(events, key=lambda z: z["timestamp"]):
    mv = []
    for a in x["actions"]:
        j = a.get(a["type"], {})
        s, r = (j.get("sender") or {}).get("address"), (j.get("recipient") or {}).get("address")
        if a["type"] == "JettonTransfer":
            sym, amt = j["jetton"]["symbol"], int(j["amount"]) / 10 ** j["jetton"]["decimals"]
        elif a["type"] == "TonTransfer" and j["amount"] > 50 * 10 ** 9:
            sym, amt = "GRAM (TON)", j["amount"] / 1e9
        else:
            continue
        if HELPER in (s, r) or r == BORROWER:
            mv.append({"from": s, "to": r, "asset": sym, "amount": amt})
        if r == BORROWER and s == POOL:
            borrowed.setdefault(sym, {"amount": 0, "events": []})
            borrowed[sym]["amount"] += amt
            borrowed[sym]["events"].append({"time": utc(x["timestamp"]), "event": x["event_id"]})
        if sym == "tsTON" and s == POOL and r == HELPER:
            moved["to_helper"] += amt
        if sym == "tsTON" and s == HELPER and r == POOL:
            moved["to_pool"] += amt
    if mv:
        big = sum(m["asset"] == "tsTON" and m["from"] == POOL and m["amount"] > 9000 for m in mv)
        cycled += big
        steps.append({"time": utc(x["timestamp"]), "event": x["event_id"], "transfers": mv})
print("events touching the attacker", len(steps), "first", steps[0]["time"], "last", steps[-1]["time"])
print("withdrawals of about 9,748 tsTON:", cycled, "| tsTON moved", moved)
for k, v in borrowed.items():
    print("borrowed", k, v["amount"], [e["time"] for e in v["events"]])
save("evidence.json", {"checked": utc(time.time()), "steps": steps, "borrowed": borrowed, "large_tston_withdrawals": cycled, "tston_moved": moved})
