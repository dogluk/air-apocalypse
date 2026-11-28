#!/usr/bin/env python3
"""Sync network/network.toml into Attio: two lists, "Air network: people" and "Air network: orgs".

    python network/sync_attio.py                 # dry run: print what would change
    python network/sync_attio.py --write         # apply
    python network/sync_attio.py --write --contacts docs/private/network-contacts.toml

What it writes:
  - People and companies that are not in the workspace yet are created from the public fields
    (name, role -> job title, does -> description, site -> domain, org -> company link).
  - Records that already exist (matched by email, then domain, then exact name) are NOT edited,
    except that a published email from --contacts is added to a person who has none.
  - Each entry is put on its list with the public fields (airhealth id, kind, focus, does,
    open-work ids, how well checked, link to its card on airhealth.dev). A new list entry starts at
    stage "To email"; the stage of an existing entry is never touched, so outreach progress kept in
    Attio survives every sync.
  - Emails, stage and notes live only in Attio and the git-ignored contacts file, never in the repo.

Key: macOS Keychain item "attio-api-key" (or ATTIO_API_KEY). Standard library only.
"""
import argparse, json, os, subprocess, sys, tomllib, urllib.error, urllib.request
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "site"))
import network_page  # noqa: E402  (load() validates the file)

API = "https://api.attio.com/v2"
PAGE = "https://airhealth.dev/network/#"
LISTS = {"people": ("air_network_people", "Air network: people"),
         "companies": ("air_network_orgs", "Air network: orgs")}
STAGES = ["To research", "To email", "Emailed", "Replied", "Talked", "Not now"]
ATTRS = [  # (api_slug, title, type, options)
    ("airhealth_id", "airhealth id", "text", None),
    ("stage", "Stage", "status", STAGES),
    ("kind", "Kind", "select", list(network_page.KINDS)),
    ("focus", "Focus", "text", None),
    ("does", "What they do", "text", None),
    ("open_work", "Could help with", "text", None),
    ("seen", "Checked", "select", ["O", "S", "R"]),
    ("page", "airhealth page", "text", None),
]
SKIP_DOMAINS = {"github.com", "forum.effectivealtruism.org"}


def key():
    if os.environ.get("ATTIO_API_KEY"): return os.environ["ATTIO_API_KEY"]
    return subprocess.run(["security", "find-generic-password", "-s", "attio-api-key", "-w"],
                          capture_output=True, text=True, check=True).stdout.strip()


class Attio:
    def __init__(self, write):
        self.k, self.write = key(), write

    def call(self, method, path, body=None):
        req = urllib.request.Request(API + path, method=method, data=json.dumps(body).encode() if body is not None else None,
                                     headers={"Authorization": f"Bearer {self.k}", "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req) as r:
                return json.loads(r.read() or b"{}")
        except urllib.error.HTTPError as e:
            raise RuntimeError(f"{method} {path}: {e.code} {e.read().decode()[:400]}") from None

    def change(self, method, path, body, what):
        print(("  " if self.write else "  [dry] ") + what)
        return self.call(method, path, body) if self.write else None

    def find(self, obj, flt):
        return self.call("POST", f"/objects/{obj}/records/query", {"filter": flt, "limit": 2})["data"]


def ensure_list(a, parent):
    slug, name = LISTS[parent]
    have = {l["api_slug"] for l in a.call("GET", "/lists")["data"]}
    if slug not in have:
        a.change("POST", "/lists", {"data": {"name": name, "api_slug": slug, "parent_object": parent,
                 "workspace_access": "full-access", "workspace_member_access": []}}, f"create list {name}")
        if not a.write: return slug, set()
    attrs = {x["api_slug"] for x in a.call("GET", f"/lists/{slug}/attributes")["data"]}
    for s, title, typ, opts in ATTRS:
        if s in attrs: continue
        a.change("POST", f"/lists/{slug}/attributes", {"data": {"title": title, "api_slug": s, "type": typ,
                 "description": "", "is_required": False, "is_unique": False, "is_multiselect": False, "config": {}}},
                 f"{name}: add attribute {title}")
        for o in opts or []:
            kind = "statuses" if typ == "status" else "options"
            a.change("POST", f"/lists/{slug}/attributes/{s}/{kind}", {"data": {"title": o}}, f"{name}: {title} option {o}")
    entries = {}
    if a.write or slug in have:
        off = 0
        while True:
            got = a.call("POST", f"/lists/{slug}/entries/query", {"limit": 500, "offset": off})["data"]
            entries.update({e["parent_record_id"]: e for e in got})
            if len(got) < 500: break
            off += 500
    return slug, set(entries)


def domain(e):
    u = e.get("links", {}).get("site")
    if not u: return None
    h = urlparse(u).hostname or ""
    h = h[4:] if h.startswith("www.") else h
    return None if h in SKIP_DOMAINS else h


def entry_values(e, new):
    v = {"airhealth_id": e["id"], "kind": e["kind"], "focus": ", ".join(e["focus"]), "does": e["does"],
         "open_work": ", ".join(e.get("open_work", [])), "seen": e["seen"], "page": PAGE + e["id"]}
    if new: v["stage"] = "To email"
    return v


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--write", action="store_true", help="apply changes (default: dry run)")
    ap.add_argument("--contacts", type=Path, help="git-ignored TOML of published emails, keyed by entry id")
    ap.add_argument("--only", help="comma-separated entry ids")
    args = ap.parse_args()
    entries = network_page.load(ROOT)
    if args.only:
        keep = set(args.only.split(","))
        entries = [e for e in entries if e["id"] in keep or any(e["id"] == x.get("org") for x in entries if x["id"] in keep)]
    contacts = tomllib.loads(args.contacts.read_text()) if args.contacts else {}
    a = Attio(args.write)
    plist, pin = ensure_list(a, "people")
    olist, oin = ensure_list(a, "companies")
    company_id = {}
    stats = {"created": 0, "matched": 0, "listed": 0, "email_added": 0}

    for e in [x for x in entries if x["kind"] != "person"]:
        d = domain(e)
        hit = (a.find("companies", {"domains": {"domain": {"$eq": d}}}) if d else []) or \
              a.find("companies", {"name": {"$eq": e["name"]}})
        if hit:
            rid = hit[0]["id"]["record_id"]; stats["matched"] += 1
            print(f"  matched company {e['name']} -> {rid} | domains "
                  f"{[x.get('domain') for x in hit[0]['values'].get('domains', [])]}")
        else:
            vals = {"name": e["name"], "description": e["does"]}
            if d: vals["domains"] = [d]
            r = a.change("POST", "/objects/companies/records", {"data": {"values": vals}}, f"create company {e['name']}")
            rid = r["data"]["id"]["record_id"] if r else f"new:{e['id']}"; stats["created"] += 1
        company_id[e["id"]] = rid
        new = rid not in oin
        a.change("PUT", f"/lists/{olist}/entries", {"data": {"parent_record_id": rid, "parent_object": "companies",
                 "entry_values": entry_values(e, new)}}, f"{'add' if new else 'update'} {e['id']} on {LISTS['companies'][1]}") \
            if not rid.startswith("new:") or not a.write else None
        stats["listed"] += 1

    for e in [x for x in entries if x["kind"] == "person"]:
        c = contacts.get(e["id"], {})
        email = (c.get("email") or "").strip()
        if c.get("attio") == "new":          # contacts file: a namesake is in Attio; never match by name
            hit = []
        else:
            hit = a.find("people", {"email_addresses": {"email_address": {"$eq": email}}}) if email else []
            if not hit:
                named = a.find("people", {"name": {"full_name": {"$eq": e["name"]}}})
                emails = lambda r: {x.get("email_address", "").lower() for x in r["values"].get("email_addresses", [])}
                # a same-name record that already holds other addresses, none ours, is someone else
                hit = [r for r in named if not (email and emails(r) and email.lower() not in emails(r))]
        if hit:
            rec = hit[0]; rid = rec["id"]["record_id"]; stats["matched"] += 1
            v = rec["values"]
            print(f"  matched {e['name']} -> {rid} | title {[x.get('value') for x in v.get('job_title', [])]} | "
                  f"emails {[x.get('email_address') for x in v.get('email_addresses', [])]} | by {'email' if email else 'name'}"
                  + (" | SEVERAL with this name" if len(hit) > 1 else ""))
            if email and not rec["values"].get("email_addresses"):
                a.change("PATCH", f"/objects/people/records/{rid}", {"data": {"values": {"email_addresses": [email]}}},
                         f"add email to existing {e['name']}"); stats["email_added"] += 1
        else:
            parts = e["name"].split()
            vals = {"name": [{"first_name": " ".join(parts[:-1]) or parts[0], "last_name": parts[-1] if len(parts) > 1 else "",
                              "full_name": e["name"]}], "description": e["does"]}
            if e.get("role"): vals["job_title"] = e["role"]
            if email: vals["email_addresses"] = [email]
            org = company_id.get(e.get("org", ""))
            if org and not org.startswith("new:"):
                vals["company"] = [{"target_object": "companies", "target_record_id": org}]
            r = a.change("POST", "/objects/people/records", {"data": {"values": vals}},
                         f"create person {e['name']}" + (" with email" if email else ""))
            rid = r["data"]["id"]["record_id"] if r else f"new:{e['id']}"; stats["created"] += 1
        new = rid not in pin
        if a.write or not rid.startswith("new:"):
            a.change("PUT", f"/lists/{plist}/entries", {"data": {"parent_record_id": rid, "parent_object": "people",
                     "entry_values": entry_values(e, new)}}, f"{'add' if new else 'update'} {e['id']} on {LISTS['people'][1]}")
        stats["listed"] += 1
    print(("wrote: " if a.write else "dry run: ") + ", ".join(f"{k} {v}" for k, v in stats.items()))


if __name__ == "__main__":
    main()
