# Task 2: Quarterly User Access Review

> **Torodo Cyber Security Internship** · **Ghatpath Coach Lines Pvt Ltd**  
> **Review date:** 30 November 2026 &nbsp;|&nbsp; **Export snapshot:** 09:00 IST  
> **Assessment:** Automated first-pass completed; human verification remains open.

---

## Executive dashboard

| Review metric | Result | Interpretation |
|---|---:|---|
| Total findings generated | **59** | Across four in-scope systems |
| Official checker | **17 PASS / 0 FAIL** | Structure and reference checks passed |
| AR-1 to AR-8 findings | **53** | Account lifecycle and access-control findings |
| SoD conflicts | **6** | Segregation-of-duties rules triggered |
| Manual audit sign-off | **Pending** | Required before final completion |

### Findings by severity

| Severity | Findings | Share |
|---|---:|---:|
| Critical | **3** | 5.1% |
| High | **22** | 37.3% |
| Medium | **23** | 39.0% |
| Low | **11** | 18.6% |
| **Total** | **59** | **100%** |

### Findings distribution

```mermaid
pie showData
    title Findings by rule family
    "AR-1 Leaver enabled" : 9
    "AR-2 Post-exit activity" : 3
    "AR-3 Contractor expired" : 3
    "AR-4 Excess role" : 19
    "AR-5 Dormant" : 11
    "AR-6 Unmatched account" : 4
    "AR-7 Unregistered service" : 3
    "AR-8 Orphaned owner" : 1
    "SoD conflicts" : 6
```

## 1. Objective

Assess whether employee and contractor access remains appropriate at the 30 November 2026 review date, identify access that should have ended, detect post-exit activity, and report other access-control issues under the supplied access policy.

## 2. Scope

| System | Export reviewed | Purpose |
|---|---|---|
| Staff directory | `directory_accounts.csv` | Directory identities and account status |
| Booking Console | `booking_console_users.csv` | Booking and refund permissions |
| Finance System | `finance_users.csv` | Finance identities and payment roles |
| Remote-access VPN | `vpn_accounts.csv`, `vpn_sessions.csv` | VPN access and session activity |

HR reference sources: `hr_roster.csv` and `contractors.csv`. Policy references: `ACCESS-POLICY.md`, `role_matrix.csv`, `sod_rules.csv` and `service_accounts_register.csv`.

## 3. Review approach

```mermaid
flowchart TD
    A["HR roster and contractor register"] --> C["Resolve identity using policy matching order"]
    B["Four system exports and VPN sessions"] --> C
    P["Access policy, role matrix and SoD rules"] --> D["Evaluate enabled state, dates and permissions"]
    C --> D
    D --> E["Apply AR-1 to AR-8 and SOD-1 to SOD-4"]
    E --> F["Generate local findings.csv"]
    F --> G["Run Torodo shape checker"]
    G --> H["Manual evidence review and reconciliation"]
    H --> I["Final report and remediation communication"]
```

The review followed these principles:

1. For duplicate employee IDs, use the HR record with the latest `join_date`.
2. Match identities only by the ordered policy rules; do not use initials, partial names or guesses.
3. Treat Booking Console `Active` and `Locked` statuses as enabled.
4. Convert UTC timestamps to IST before comparing them with HR/contractor dates.
5. Treat an employee exit date or contractor `access_end` as the last permitted day, inclusive through 23:59:59 IST.
6. Apply the 90-day activity window beginning 1 September 2026 00:00 IST.
7. Apply precedence: AR-1/AR-3 suppress AR-4/AR-5 for that account and suppress SoD for that person; AR-2 remains additional.

## 4. Detailed findings summary

| Rule | Finding | Severity | Count | Policy response |
|---|---|---|---:|---|
| AR-1 | Leaver account enabled | High | **9** | Disable within 1 working day |
| AR-2 | Post-exit activity | Critical | **3** | Escalate immediately; disable accounts; preserve logs |
| AR-3 | Expired contractor account enabled | High | **3** | Disable within 1 working day; notify sponsor |
| AR-4 | Excess role | Medium | **19** | Remove extra roles within 5 working days |
| AR-5 | Dormant account | Low | **11** | Manager confirms need; disable after 10 working days without reply |
| AR-6 | Unmatched enabled person account | High | **4** | Disable within 1 working day unless owner is found and recorded |
| AR-7 | Unregistered service/non-person account | Medium | **3** | Register owner within 5 working days or disable |
| AR-8 | Orphaned service-account owner | Medium | **1** | Assign a new owner within 5 working days |
| SOD-1–4 | Segregation-of-duties conflict | High | **6** | Remove one role or obtain signed exception and compensating control |
| | **Total** | | **59** | |

### SoD rule breakdown

| SoD rule | Conflict described by policy | Count |
|---|---|---:|
| SOD-1 | Finance payment creator + payment approver | **1** |
| SOD-2 | Finance vendor master + payment approver | **1** |
| SOD-3 | Booking refund initiator + refund approver | **2** |
| SOD-4 | Booking refund approver + Finance payment creator | **2** |
| | **Total** | **6** |

## 5. Access review register

The policy requires a person/system/problem/action table. The public repository intentionally does not reproduce employee names, contractor names, usernames, account identifiers or other account-level records. Those details must be checked against the private local `findings.csv` and source exports before the reviewer-facing register is shared through an approved, access-controlled channel.

| Person / reference | System | Problem to record | Required action |
|---|---|---|---|
| Complete from locally verified AR-1 rows | Directory / other affected system | Leaver still has enabled access | Disable within 1 working day |
| Complete from locally verified AR-2 rows | System shown in each finding | Activity after final permitted access date | Escalate to security lead; disable access; preserve logs |
| Complete from locally verified AR-3 rows | System shown in each finding | Contractor access period expired but account remains enabled | Disable within 1 working day; notify sponsor |

**Do not submit this template as a completed person-level register.** Replace the instructions with verified, policy-permitted entries in the reviewer copy. Do not invent or infer identities.

## 6. Priority assessment

**Highest priority: AR-2 post-exit activity (3 findings).** The policy treats this as a possible security incident. Escalate to the security lead today, disable all accounts belonging to the affected person, preserve logs and do not contact the former employee.

The remaining remediation deadlines are those shown in the detailed findings table. Actions should be tracked to completion by the responsible system owners.

## 7. IT team communication

**Subject: Quarterly user access review — priority remediation required**

Hi IT Team,

The quarterly user access review has identified access-control findings that require follow-up, including enabled access associated with leavers and expired contractors, as well as activity recorded after a person's permitted access end date.

Please treat the post-exit activity cases as the highest priority and escalate them to the security lead as possible incidents. Disable the relevant person's accounts, preserve all related logs and investigate in line with the access policy. Please also complete the remaining access-removal, role-correction and service-account ownership actions within their prescribed timelines, and confirm when each action is resolved.

Thank you,  
Security Review Team

## 8. Validation and quality assurance

| Check | Result |
|---|---|
| Torodo supplied checker | **17 PASS / 0 FAIL** |
| Required CSV header and row shape | PASS |
| Allowed finding types, rule references and severities | PASS |
| System names and exact account references | PASS |
| Person ID references and required person IDs | PASS |
| Unique finding IDs and duplicate rule/account check | PASS |
| Evidence and action fields populated | PASS |
| Independent analytical verification | **Pending** |
| Source-to-output reconciliation | **Pending** |
| Four genuine source-data quality issues documented | **Pending** |
| Identity map completed and reconciled | **Pending** |

The checker validates shape and source references. It does not prove that the analytical decision behind each finding is correct or that all relevant findings have been identified.

## 9. Limitations and next steps

Before final sign-off:

1. Manually verify every AR-1, AR-2 and AR-3 case against the HR/contractor record and relevant system export.
2. Sample and document identity matches, timestamp boundaries, Locked accounts, contractor expiry and each SoD conflict.
3. Confirm that each SoD row names the account(s) that actually hold the conflicting roles.
4. Build and reconcile an identity map covering every account in every export exactly once, as required by the full-project checklist.
5. Document at least four genuine data-quality issues with source file/field/value evidence.
6. Complete the human-review checklist and reconcile final report totals to the final findings file.

## 10. Privacy and publication

The raw task ZIP, HR/system exports, VPN session data and account-level findings remain on the local workstation. They must not be committed to this public repository. Share a person-level register only through a channel and access setting explicitly permitted by the task instructions and reviewed for privacy.

---

**Report status:** First-pass aggregate report — not yet final audit sign-off.
