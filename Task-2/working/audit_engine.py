#!/usr/bin/env python3
"""Local-only Ghatpath Coach Lines Q3 2026-27 access review engine.

Run from the extracted Torodo kit directory:
  python Task-2\\working\\audit_engine.py --kit "." --out "C:\\Task2-private-output"

This script reads source CSVs locally and writes findings.csv plus audit_summary.txt
to the output directory. Do not upload source exports or generated account-level
findings to a public repository.
"""
from __future__ import annotations

import argparse
import csv
import re
from collections import defaultdict
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path

UTC = timezone.utc
IST = timezone(timedelta(hours=5, minutes=30))
REVIEW_DATE = date(2026, 11, 30)
WINDOW_START = datetime(2026, 9, 1, 0, 0, tzinfo=IST)
NEVER_USED_CUTOFF = date(2026, 10, 31)

ACTIONS = {
    "POST_EXIT_ACTIVITY": "Escalate to the security lead today as a possible incident. Disable all of the person's accounts. Keep all logs. Do not contact the former employee.",
    "LEAVER_ENABLED": "Disable within 1 working day.",
    "CONTRACTOR_EXPIRED": "Disable within 1 working day and tell the sponsor.",
    "UNMATCHED_ACCOUNT": "Disable within 1 working day unless an owner is found and recorded.",
    "SOD_CONFLICT": "Remove one of the two roles, or record a signed exception with a compensating control.",
    "EXCESS_ROLE": "Remove the extra roles within 5 working days.",
    "UNREGISTERED_SERVICE": "Register with an owner within 5 working days, or disable. In finance, replace the shared login with named accounts.",
    "ORPHANED_OWNER": "Assign a new owner within 5 working days.",
    "DORMANT": "Ask the manager to confirm the need; disable if there is no reply in 10 working days.",
}

SOD_RULES = [
    ("SOD-1", "finance", "payment_creator", "finance", "payment_approver"),
    ("SOD-2", "finance", "vendor_master", "finance", "payment_approver"),
    ("SOD-3", "booking_console", "refund_initiator", "booking_console", "refund_approver"),
    ("SOD-4", "booking_console", "refund_approver", "finance", "payment_creator"),
]

def clean(value):
    return (value or "").strip()

def read_csv(path: Path):
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames:
            raise ValueError(f"No CSV header found: {path}")
        rows = []
        for raw in reader:
            rows.append({clean(k): clean(v) for k, v in raw.items() if k is not None})
        return rows

def parse_date(value):
    value = clean(value)
    if not value:
        return None
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y", "%d-%m-%Y", "%d.%m.%Y"):
        try:
            return datetime.strptime(value, fmt).date()
        except ValueError:
            pass
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).date()
    except ValueError:
        raise ValueError(f"Unrecognised date: {value!r}")

def parse_timestamp(value, default_tz=UTC, day_first=False):
    value = clean(value)
    if not value:
        return None
    formats = []
    if day_first:
        formats += ["%d/%m/%Y %H:%M:%S", "%d/%m/%Y %H:%M", "%d/%m/%Y"]
    formats += ["%Y-%m-%d %H:%M:%S %Z", "%Y-%m-%d %H:%M %Z",
                "%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%dT%H:%M:%S%z",
                "%Y-%m-%dT%H:%M:%S.%f%z", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d"]
    dt = None
    for fmt in formats:
        try:
            dt = datetime.strptime(value, fmt)
            break
        except ValueError:
            continue
    if dt is None:
        try:
            dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            raise ValueError(f"Unrecognised timestamp: {value!r}")
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=default_tz)
    return dt.astimezone(IST)

def norm_name(value):
    s = re.sub(r"\s+", " ", clean(value)).strip().casefold()
    if "," in s:
        parts = [p.strip() for p in s.split(",", 1)]
        if len(parts) == 2:
            s = parts[1] + " " + parts[0]
    return re.sub(r"\s+", " ", s)

def norm_email(value):
    s = clean(value).casefold()
    if s.endswith("@ghatpathcoaches.example"):
        s = s[:-len("@ghatpathcoaches.example")] + "@ghatpath.example"
    return s

def split_roles(value):
    return {x.strip() for x in re.split(r"[;|]", clean(value)) if x.strip() and x.strip().casefold() != "none"}

def enabled(system, row):
    if system == "directory":
        return clean(row.get("enabled")).casefold() == "true"
    if system == "booking_console":
        return clean(row.get("status")).casefold() in ("active", "locked")
    if system == "finance":
        return clean(row.get("active")).casefold() == "y"
    return clean(row.get("enabled")).casefold() == "yes"

def person_id(person):
    return person.get("employee_id") or person.get("contractor_id") or ""

def person_label(person):
    return person.get("full_name", "Unmatched")

def main():
    ap = argparse.ArgumentParser(description="Run the local Ghatpath Q3 access review.")
    ap.add_argument("--kit", required=True, help="Root of extracted Torodo kit")
    ap.add_argument("--out", required=True, help="Private output directory")
    args = ap.parse_args()
    kit, out = Path(args.kit), Path(args.out)
    required = [
        "hr/hr_roster.csv", "hr/contractors.csv", "policy/role_matrix.csv",
        "policy/sod_rules.csv", "policy/service_accounts_register.csv",
        "exports/directory_accounts.csv", "exports/booking_console_users.csv",
        "exports/finance_users.csv", "exports/vpn_accounts.csv", "exports/vpn_sessions.csv",
    ]
    missing = [p for p in required if not (kit / p).is_file()]
    if missing:
        raise SystemExit("Missing kit files:\\n- " + "\\n- ".join(missing))

    employees_raw = read_csv(kit / "hr/hr_roster.csv")
    contractors_raw = read_csv(kit / "hr/contractors.csv")
    # Latest join_date is the current HR row for duplicate employee IDs.
    by_eid = defaultdict(list)
    for row in employees_raw:
        by_eid[row.get("employee_id", "")].append(row)
    employees = []
    for eid, rows in by_eid.items():
        rows.sort(key=lambda r: parse_date(r.get("join_date")) or date.min)
        current = dict(rows[-1])
        current["person_kind"] = "employee"
        current["contractor_id"] = ""
        employees.append(current)
    contractors = []
    for row in contractors_raw:
        p = dict(row)
        p["person_kind"] = "contractor"
        p["employee_id"] = ""
        p["job_title"] = "Contractor - " + clean(p.get("contractor_role"))
        p["status"] = "Contractor"
        p["join_date"] = p.get("access_start", "")
        p["exit_date"] = ""
        contractors.append(p)
    people = employees + contractors
    by_person_id = {person_id(p): p for p in people if person_id(p)}
    name_index = defaultdict(list)
    contractor_email_index = defaultdict(list)
    for p in people:
        name_index[norm_name(p.get("full_name"))].append(p)
        if p.get("person_kind") == "contractor" and p.get("work_email"):
            contractor_email_index[norm_email(p["work_email"])].append(p)

    leavers, expired = set(), set()
    for p in employees:
        ex = parse_date(p.get("exit_date"))
        if clean(p.get("status")).casefold() == "left" and ex and ex <= REVIEW_DATE:
            leavers.add(person_id(p))
    for p in contractors:
        end = parse_date(p.get("access_end"))
        if end and end < REVIEW_DATE:
            expired.add(person_id(p))

    role_matrix = {}
    for r in read_csv(kit / "policy/role_matrix.csv"):
        title = clean(r.get("job_title"))
        role_matrix[title] = {sys: split_roles(r.get(sys)) for sys in ("booking_console", "finance", "vpn")}
    register = {}
    for r in read_csv(kit / "policy/service_accounts_register.csv"):
        register[(clean(r.get("system")), clean(r.get("account")))] = r

    directory = read_csv(kit / "exports/directory_accounts.csv")
    booking = read_csv(kit / "exports/booking_console_users.csv")
    finance = read_csv(kit / "exports/finance_users.csv")
    vpn = read_csv(kit / "exports/vpn_accounts.csv")
    sessions = read_csv(kit / "exports/vpn_sessions.csv")

    dir_by_username = {clean(r.get("username")).casefold(): r for r in directory}
    dir_by_email = defaultdict(list)
    for r in directory:
        if r.get("email"):
            dir_by_email[norm_email(r["email"])].append(r)

    def unique_person(candidates):
        uniq = {person_id(p): p for p in candidates if person_id(p)}
        return next(iter(uniq.values())) if len(uniq) == 1 else None

    def match_directory(r):
        eid = clean(r.get("employee_id"))
        if eid:
            return by_person_id.get(eid)
        email_hits = contractor_email_index.get(norm_email(r.get("email")), [])
        p = unique_person(email_hits)
        if p:
            return p
        return unique_person(name_index.get(norm_name(r.get("display_name")), []))

    dir_person = {clean(r.get("username")).casefold(): match_directory(r) for r in directory}

    def match_booking(r):
        email = norm_email(r.get("login_email"))
        dir_hits = dir_by_email.get(email, [])
        p = unique_person([dir_person.get(clean(d.get("username")).casefold()) for d in dir_hits if dir_person.get(clean(d.get("username")).casefold())])
        if p:
            return p
        return unique_person(contractor_email_index.get(email, []))

    def match_finance(r):
        code = clean(r.get("user_code")).upper()
        if re.fullmatch(r"GCL\d{4}", code):
            code = code[:3] + "-" + code[3:]
        return by_person_id.get(code)

    def match_vpn(r):
        return dir_person.get(clean(r.get("username")).casefold())

    vpn_latest = {}
    for s in sessions:
        user = clean(s.get("username")).casefold()
        dt = parse_timestamp(s.get("start_utc"), UTC)
        if dt and (user not in vpn_latest or dt > vpn_latest[user]):
            vpn_latest[user] = dt

    accounts = []
    for r in directory:
        accounts.append({"system":"directory","row":r,"account":r.get("username",""),"person":dir_person.get(clean(r.get("username")).casefold()),"person_account":clean(r.get("account_type")).casefold()=="user","roles":set(),"activity":parse_timestamp(r.get("last_logon_utc"),UTC),"created":parse_timestamp(r.get("created_utc"),UTC),"activity_known":bool(r.get("last_logon_utc"))})
    for r in booking:
        accounts.append({"system":"booking_console","row":r,"account":r.get("login_email",""),"person":match_booking(r),"person_account":clean(r.get("user_type")).casefold()=="staff","roles":split_roles(r.get("roles")),"activity":parse_timestamp(r.get("last_login_ist"),IST,True),"created":None,"activity_known":bool(r.get("last_login_ist"))})
    for r in finance:
        accounts.append({"system":"finance","row":r,"account":r.get("user_code",""),"person":match_finance(r),"person_account":clean(r.get("type")).casefold()=="named","roles":split_roles(r.get("roles")),"activity":parse_timestamp(r.get("last_login"),UTC),"created":None,"activity_known":bool(r.get("last_login"))})
    for r in vpn:
        user = clean(r.get("username")).casefold()
        accounts.append({"system":"vpn","row":r,"account":r.get("username",""),"person":match_vpn(r),"person_account":True,"roles":split_roles(r.get("group")),"activity":vpn_latest.get(user),"created":parse_timestamp(r.get("created_on"),IST),"activity_known":user in vpn_latest})

    findings = []
    def add(ftype, rule, system, account, person, evidence, severity):
        findings.append({
            "finding_id": f"F-{len(findings)+1:03d}", "finding_type": ftype,
            "rule_ref": rule, "system": system, "account": account,
            "person_id": person_id(person) if person else "",
            "evidence": evidence, "severity": severity, "action": ACTIONS[ftype],
        })

    account_has_exit_finding = set()
    person_has_exit_finding = set()
    # AR-1, AR-2, AR-3, AR-4, AR-5, AR-6
    for a in accounts:
        sys, r, p = a["system"], a["row"], a["person"]
        en = enabled(sys, r)
        pid = person_id(p) if p else ""
        is_leaver = bool(pid and pid in leavers)
        is_expired = bool(pid and pid in expired)
        # AR-2 applies whether currently enabled or disabled.
        if p and (is_leaver or is_expired):
            cutoff_day = parse_date(p.get("exit_date") if p.get("person_kind")=="employee" else p.get("access_end"))
            if cutoff_day:
                cutoff = datetime.combine(cutoff_day, time(23,59,59), IST)
                latest = a["activity"]
                if sys == "vpn":
                    latest = vpn_latest.get(clean(r.get("username")).casefold())
                if latest and latest > cutoff:
                    evidence = f"Activity started {latest.strftime('%Y-%m-%d %H:%M:%S %Z')}, after final permitted day {cutoff_day.isoformat()} 23:59:59 IST."
                    add("POST_EXIT_ACTIVITY","AR-2",sys,a["account"],p,evidence,"Critical")
        if not en:
            continue
        if is_leaver:
            add("LEAVER_ENABLED","AR-1",sys,a["account"],p,f"Current HR record is Left; exit_date {p.get('exit_date')} and account is enabled at the 2026-11-30 09:00 IST export.", "High")
            account_has_exit_finding.add((sys,a["account"]))
            person_has_exit_finding.add(pid)
            continue
        if is_expired:
            add("CONTRACTOR_EXPIRED","AR-3",sys,a["account"],p,f"Contractor access_end {p.get('access_end')} is before review date 2026-11-30; account is enabled.", "High")
            account_has_exit_finding.add((sys,a["account"]))
            person_has_exit_finding.add(pid)
            continue
        if a["person_account"] and not p:
            add("UNMATCHED_ACCOUNT","AR-6",sys,a["account"],None,"Enabled person account could not be matched to exactly one employee or contractor using the policy matching order.", "High")
            continue
        if a["person_account"] and p:
            # AR-4 applies only to booking_console, finance and vpn.
            if sys in ("booking_console","finance","vpn"):
                title = clean(p.get("job_title"))
                allowed = role_matrix.get(title, {}).get(sys, set())
                extras = sorted(a["roles"] - allowed)
                if extras:
                    add("EXCESS_ROLE","AR-4",sys,a["account"],p,f"Current job title '{title}'; roles/groups not allowed by role_matrix.csv: {', '.join(extras)}.", "Medium")
            # AR-5 applies to person accounts in all four systems, including directory.
            activity = a["activity"]
            dormant = bool(activity and activity < WINDOW_START)
            if not activity:
                if sys in ("booking_console","finance"):
                    created_day = parse_date(p.get("join_date"))
                    dormant = bool(created_day and created_day < NEVER_USED_CUTOFF)
                else:
                    created_day = a["created"].date() if a["created"] else None
                    dormant = bool(a["activity_known"] is False and created_day and created_day < NEVER_USED_CUTOFF)
                    if sys == "vpn":
                        # VPN session export covers the full 90-day window; no session means no activity in that window.
                        dormant = True
            if dormant:
                activity_text = "No activity recorded in the 90-day window beginning 2026-09-01 00:00 IST."
                if activity:
                    activity_text = f"Latest activity {activity.strftime('%Y-%m-%d %H:%M:%S %Z')} is before 2026-09-01 00:00 IST."
                add("DORMANT","AR-5",sys,a["account"],p,activity_text,"Low")

    # AR-7 applies only to enabled non-person accounts. AR-8 applies to every
    # registered non-person account, whether enabled or disabled.
    for a in accounts:
        if a["person_account"]:
            continue
        sys, account = a["system"], a["account"]
        reg = register.get((sys, account))
        if enabled(sys, a["row"]):
            is_finance_shared = sys == "finance" and clean(a["row"].get("type")).casefold() == "shared"
            if not reg or is_finance_shared:
                why = "Shared login in finance is prohibited." if is_finance_shared else "Enabled non-person account is absent from service_accounts_register.csv for this system."
                add("UNREGISTERED_SERVICE","AR-7",sys,account,None,why,"Medium")
        if reg:
            owner_id = clean(reg.get("owner_employee_id"))
            owner = by_person_id.get(owner_id)
            if not owner or owner_id in leavers:
                evidence = f"Registered owner_employee_id {owner_id or '(blank)'} " + ("does not exist in current HR records." if not owner else f"is a leaver (exit_date {owner.get('exit_date')}).")
                findings.append({
                    "finding_id":f"F-{len(findings)+1:03d}","finding_type":"ORPHANED_OWNER","rule_ref":"AR-8",
                    "system":sys,"account":account,"person_id":owner_id,"evidence":evidence,
                    "severity":"Medium","action":ACTIONS["ORPHANED_OWNER"]})

    # SOD conflicts: collect enabled person-account roles; suppress people with AR-1/AR-3.
    roles_by_person = defaultdict(lambda: defaultdict(set))
    accounts_by_person_system = defaultdict(lambda: defaultdict(list))
    for a in accounts:
        p = a["person"]
        if not p or not a["person_account"] or not enabled(a["system"],a["row"]):
            continue
        pid = person_id(p)
        if pid in person_has_exit_finding:
            continue
        roles_by_person[pid][a["system"]].update(a["roles"])
        accounts_by_person_system[pid][a["system"]].append(
            {"account": a["account"], "roles": a["roles"]}
        )
    for pid, systems in roles_by_person.items():
        p = by_person_id.get(pid)
        for rule, sa, ra, sb, rb in SOD_RULES:
            if ra in systems.get(sa,set()) and rb in systems.get(sb,set()):
                # Include only accounts that actually carry the conflicting role(s).
                accounts_a = sorted({
                    item["account"]
                    for item in accounts_by_person_system[pid][sa]
                    if ra in item["roles"]
                })
                accounts_b = sorted({
                    item["account"]
                    for item in accounts_by_person_system[pid][sb]
                    if rb in item["roles"]
                })
                if rule == "SOD-4":
                    acct = (accounts_a[0] if accounts_a else "") + "; " + (accounts_b[0] if accounts_b else "")
                    sysname = "booking_console+finance"
                else:
                    acct = "; ".join(sorted(set(accounts_a + accounts_b)))
                    sysname = sa
                ev = f"Person holds enabled role {ra} in {sa} and enabled role {rb} in {sb}; conflicts with {rule}."
                add("SOD_CONFLICT",rule,sysname,acct,p,ev,"High")

    out.mkdir(parents=True, exist_ok=True)
    fields = ["finding_id","finding_type","rule_ref","system","account","person_id","evidence","severity","action"]
    with (out / "findings.csv").open("w",encoding="utf-8-sig",newline="") as f:
        writer = csv.DictWriter(f,fieldnames=fields)
        writer.writeheader()
        writer.writerows(findings)

    counts = defaultdict(int)
    for f in findings:
        counts[f["finding_type"]] += 1
    summary = [
        "Ghatpath Coach Lines — Q3 2026-27 User Access Review",
        "Review date: 2026-11-30 (exports taken at 09:00 IST)",
        f"Current employee records: {len(employees)}",
        f"Contractor records: {len(contractors)}",
        f"Findings generated: {len(findings)}",
        "",
        "Finding counts by type:",
    ]
    for key in sorted(counts):
        summary.append(f"  {key}: {counts[key]}")
    summary += [
        "",
        "IMPORTANT: This is an automated evidence-generation pass, not final sign-off.",
        "Manually QA identity matches, duplicate accounts, timestamps, all finding evidence,",
        "SOD account selection, service-account ownership and source-to-output reconciliation.",
        "Do not publish findings.csv or any source export; it may contain account-level data.",
    ]
    (out / "audit_summary.txt").write_text("\\n".join(summary)+"\\n",encoding="utf-8")
    print(f"Review complete: {len(findings)} findings generated.")
    print(f"Private findings file: {out / 'findings.csv'}")
    print(f"Private summary file: {out / 'audit_summary.txt'}")
    print("Do not upload source exports or account-level findings to public GitHub.")
    print("Manual QA and source-to-output reconciliation are still required.")

if __name__ == "__main__":
    main()
