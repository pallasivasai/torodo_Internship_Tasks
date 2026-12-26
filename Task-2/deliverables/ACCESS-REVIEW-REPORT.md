# Task 2: Quarterly User Access Review

**Organisation:** Ghatpath Coach Lines Pvt Ltd (fictional training dataset)  
**Review date:** 30 November 2026  
**Export snapshot:** 09:00 IST  
**Prepared for:** Torodo Cyber Security Internship

## 1. Executive summary

An automated first-pass review generated **59 findings** across the staff directory, Booking Console, Finance System and VPN. Torodo's supplied findings shape checker returned **17 PASS and 0 FAIL**.

The checker confirms file structure, allowed values, severities, source-account references, person references and duplicate checks. It does **not** establish that every finding is analytically correct or that the review is complete. Manual evidence review and source-to-output reconciliation remain necessary.

## 2. Objective and scope

The objective is to identify access that may remain enabled after an employee's permitted end date or a contractor's access period, detect activity after access should have ended, and identify other access-control concerns under the supplied policy.

Systems in scope:
- Staff directory (`directory`)
- Booking Console (`booking_console`)
- Finance System (`finance`)
- Remote-access VPN (`vpn`)

The review uses the policy's 30 November 2026 review date, 09:00 IST export snapshot, identity-matching order, enabled-state definitions, date/time conventions, rule precedence, severity levels and remediation instructions.

## 3. Methodology

1. Read the supplied access policy and role/separation-of-duties matrices.
2. Use the latest `join_date` record as the current HR record where employee IDs are duplicated.
3. Apply the policy's ordered identity-matching rules; do not infer identity from initials, partial names or guesses.
4. Evaluate enabled states separately for each system. A Locked Booking Console account is treated as enabled.
5. Compare UTC activity timestamps after conversion to IST; treat the final permitted day as inclusive through 23:59:59 IST.
6. Apply AR-1 through AR-8 and SOD-1 through SOD-4, including the stated precedence.
7. Generate findings locally and validate the output using Torodo's supplied `tools/check_findings.py` checker.

## 4. Findings summary

| Finding type | Rule | Count |
|---|---:|---:|
| Leaver account enabled | AR-1 | 9 |
| Post-exit activity | AR-2 | 3 |
| Expired contractor account enabled | AR-3 | 3 |
| Excess role | AR-4 | 19 |
| Dormant account | AR-5 | 11 |
| Unmatched enabled person account | AR-6 | 4 |
| Unregistered service/non-person account | AR-7 | 3 |
| Orphaned service-account owner | AR-8 | 1 |
| Separation-of-duties conflict | SOD-1 to SOD-4 | 6 |
| **Total** | | **59** |

### Separation-of-duties breakdown

| Rule | Count |
|---|---:|
| SOD-1 | 1 |
| SOD-2 | 1 |
| SOD-3 | 2 |
| SOD-4 | 2 |
| **Total** | **6** |

## 5. Validation status

Torodo's supplied checker reported **17 PASS and 0 FAIL**. It confirmed:
- Exact required CSV header and nine-column rows.
- Allowed finding types, rule references, severities and system values.
- Unique finding IDs and no duplicate findings for the same rule and account.
- Account references exist in the named system exports.
- Person references exist in the HR roster or contractor list where required.
- Evidence and action fields are populated.

This is a shape and reference validation only. It is not a substitute for manual audit testing.

## 6. Priority and remediation

The policy identifies post-exit activity as the most urgent concern. For each such case, the prescribed response is to escalate to the security lead immediately as a possible incident, disable the person's accounts, preserve relevant logs and avoid contacting the former employee.

Other remediation should follow the policy:
- **Leaver-enabled / expired-contractor accounts:** disable within one working day; notify the contractor sponsor for expired contractor access.
- **Unmatched enabled person accounts:** disable within one working day unless an owner is found and recorded.
- **Separation-of-duties conflicts:** remove one conflicting role or obtain a signed exception with a compensating control.
- **Excess roles:** remove extra roles within five working days.
- **Unregistered service accounts:** register an owner within five working days or disable; replace shared finance logins with named accounts.
- **Orphaned service-account owners:** assign a new owner within five working days.
- **Dormant accounts:** obtain manager confirmation; disable if no response within ten working days.

## 7. IT team communication

Hi IT Team,

The quarterly user access review identified accounts that require follow-up, including enabled access associated with leavers or expired contractors, and activity recorded after a person's permitted access end date.

Please prioritise the post-exit activity cases as potential security incidents. Escalate them to the security lead, disable the relevant person's accounts, preserve the logs and investigate in accordance with the access policy. Please also complete the remaining access-removal and ownership actions within the policy timelines and confirm when they are resolved.

Thank you,  
Security Review Team

## 8. Limitations and next steps

This document reports aggregate results only. Account-level names, email addresses, usernames, employee/contractor identifiers, session details and the detailed findings export are intentionally not included in this public repository.

Before treating the review as final, the analyst must complete the human review checklist, independently verify each finding against the local source exports, check boundary dates and identity matches, review the actual account carrying each conflicting SoD role, document at least four genuine source-data quality issues with evidence, and reconcile the final report and identity map to the source exports.

## 9. Privacy

The source kit and account-level findings remain on the local workstation. Do not commit raw exports, the source ZIP, or account-level findings to this public repository. Publish only content permitted by the task instructions and reviewed for sensitive or identifying information.
