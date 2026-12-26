#!/usr/bin/env python3
"""Local-only starter for Torodo Task 2. Outputs stay on the analyst's PC."""
from __future__ import annotations
import argparse, csv
from pathlib import Path
from datetime import datetime, date, timezone, timedelta

IST = timezone(timedelta(hours=5, minutes=30))
REVIEW_DATE = date(2026, 11, 30)


def read_csv(path: Path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def parse_day(value: str):
    value = (value or "").strip()
    if not value:
        return None
    # Kit data includes ISO, slash-separated and day-month-year dates.
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y", "%d-%m-%Y"):
        try:
            return datetime.strptime(value, fmt).date()
        except ValueError:
            pass
    raise ValueError(f"Unrecognised calendar date: {value!r}")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--kit", required=True, help="Path to private extracted Torodo kit")
    ap.add_argument("--out", required=True, help="Private output directory outside the public repo")
    args = ap.parse_args()
    kit, out = Path(args.kit).resolve(), Path(args.out).resolve()
    required = [
        "hr/hr_roster.csv", "hr/contractors.csv", "policy/ACCESS-POLICY.md",
        "policy/role_matrix.csv", "policy/sod_rules.csv",
        "policy/service_accounts_register.csv",
        "exports/directory_accounts.csv", "exports/booking_console_users.csv",
        "exports/finance_users.csv", "exports/vpn_accounts.csv", "exports/vpn_sessions.csv",
    ]
    missing = [p for p in required if not (kit / p).is_file()]
    if missing:
        raise SystemExit("Missing kit files:\n- " + "\n- ".join(missing))

    roster = read_csv(kit / "hr/hr_roster.csv")
    contractors = read_csv(kit / "hr/contractors.csv")
    # Torodo rule: duplicate IDs use the row with the latest join_date.
    current = {}
    for row in roster:
        eid = row.get("employee_id", "").strip()
        if not eid:
            continue
        new_date = parse_day(row.get("join_date", ""))
        old = current.get(eid)
        old_date = parse_day(old.get("join_date", "")) if old else None
        if old is None or (new_date and (old_date is None or new_date > old_date)):
            current[eid] = row

    people_status = []
    for row in current.values():
        exit_date = parse_day(row.get("exit_date", ""))
        is_leaver = (
            row.get("status", "").strip().lower() == "left"
            and exit_date is not None
            and exit_date <= REVIEW_DATE
        )
        people_status.append({
            "person_id": row.get("employee_id", ""),
            "person_type": "employee",
            "job_title": row.get("job_title", ""),
            "status": row.get("status", ""),
            "exit_or_access_end": row.get("exit_date", ""),
            "leaver_or_expired_on_review_date": str(is_leaver),
        })
    for row in contractors:
        end = parse_day(row.get("access_end", ""))
        expired = end is not None and end < REVIEW_DATE
        people_status.append({
            "person_id": row.get("contractor_id", ""),
            "person_type": "contractor",
            "job_title": row.get("contractor_role", ""),
            "status": "contractor",
            "exit_or_access_end": row.get("access_end", ""),
            "leaver_or_expired_on_review_date": str(expired),
        })

    out.mkdir(parents=True, exist_ok=True)
    fields = [
        "person_id", "person_type", "job_title", "status",
        "exit_or_access_end", "leaver_or_expired_on_review_date",
    ]
    with (out / "people_status_working.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(people_status)

    print(f"Current employee records: {len(current)}")
    print(f"Contractor records: {len(contractors)}")
    print(f"Private working file: {out / 'people_status_working.csv'}")
    print("This is a setup aid, not a completed audit. Identity mapping, all AR/SOD rules, evidence, count reconciliation and manual QA remain required.")


if __name__ == "__main__":
    main()
