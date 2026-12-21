"""Checks your Team Availability API (Task 5). Needs only Python.

    python check_members.py
    python check_members.py --base http://127.0.0.1:5001

It switches the first member's availability, then switches it back."""
import json
import sys
import urllib.error
import urllib.request

BASE = "http://127.0.0.1:5000"
if "--base" in sys.argv:
    BASE = sys.argv[sys.argv.index("--base") + 1].rstrip("/")

PASSED = FAILED = TIPS = 0


def call(method, path, body=None, raw=None, timeout=15):
    """Sends one request. Returns (status, parsed JSON or None). HTTP errors are returned, not raised."""
    data, headers = None, {}
    if raw is not None:
        data, headers = raw.encode("utf-8"), {"Content-Type": "application/json"}
    elif body is not None:
        data, headers = json.dumps(body).encode("utf-8"), {"Content-Type": "application/json"}
    req = urllib.request.Request(BASE + path, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as res:
            status, text = res.status, res.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as err:
        status, text = err.code, err.read().decode("utf-8", "replace")
    except (urllib.error.URLError, OSError) as err:
        print(f"Cannot reach {BASE} ({err}).")
        print("Start your server first, or give its address: --base http://127.0.0.1:5001")
        sys.exit(2)
    try:
        return status, json.loads(text)
    except ValueError:
        return status, None


def as_list(data, key):
    """Accepts a JSON list, or an object that holds the list under key."""
    if isinstance(data, list):
        return data
    if isinstance(data, dict) and isinstance(data.get(key), list):
        return data[key]
    return None


def check(name, ok, detail=""):
    global PASSED, FAILED
    if ok:
        PASSED += 1
        print(f"PASS  {name}")
    else:
        FAILED += 1
        print(f"FAIL  {name}" + (f"  -> {detail}" if detail else ""))


def tip(name, ok, detail=""):
    """Good practice that the task does not strictly require: shown, but not counted as a failure."""
    global TIPS
    if ok:
        print(f"PASS  {name}")
    else:
        TIPS += 1
        print(f"TIP   {name}" + (f"  -> {detail}" if detail else ""))


def summary():
    print()
    print(f"{PASSED} passed, {FAILED} failed" + (f", {TIPS} tips" if TIPS else ""))
    sys.exit(1 if FAILED else 0)



def members():
    status, data = call("GET", "/members")
    return status, as_list(data, "members")


def main():
    status, lst = members()
    check("GET /members answers 200 with a list", status == 200 and lst is not None, f"status {status}")
    if not lst:
        summary()
    check("there are 5 to 8 members", 5 <= len(lst) <= 8, f"found {len(lst)}")
    check("every member has id, name, role and available", all(isinstance(m, dict) and {"id", "name", "role", "available"} <= set(m) for m in lst))
    check("available is a real true/false (not 1/0 or text)", all(isinstance(m.get("available"), bool) for m in lst),
          "turn SQLite's 1/0 into bool(...) before jsonify")
    m = lst[0]
    original = bool(m["available"])
    status, data = call("PATCH", f"/members/{m['id']}", {"available": not original})
    check("PATCH /members/<id> answers 200", status == 200, f"got {status} {data}")
    tip("the PATCH reply holds the saved value", isinstance(data, dict) and data.get("available") is (not original), f"got {data}")
    _, lst2 = members()
    saved = {x["id"]: x["available"] for x in lst2 or []}.get(m["id"])
    check("the change is saved (GET /members shows it)", saved is (not original), f"GET shows {saved}")
    for label, body in [("\"yes\" instead of true/false", {"available": "yes"}), ("1 instead of true", {"available": 1}),
                        ("no available field", {}), ("null", {"available": None})]:
        status, _ = call("PATCH", f"/members/{m['id']}", body)
        check(f"PATCH with {label} is refused with 400", status == 400, f"got {status}")
    status, _ = call("PATCH", f"/members/{m['id']}", raw="not JSON")
    tip("PATCH with a body that is not JSON is refused with 400", status == 400, f"got {status}")
    status, _ = call("PATCH", "/members/999999", {"available": True})
    check("PATCH for a member that does not exist answers 404", status == 404, f"got {status}")
    status, _ = call("PATCH", f"/members/{m['id']}", {"available": original})
    check("switched the member back to the original value", status == 200, f"got {status}")
    _, lst3 = members()
    check("the wrong bodies changed nothing (the value is the original again)", {x["id"]: x["available"] for x in lst3 or []}.get(m["id"]) is original)
    summary()


main()
