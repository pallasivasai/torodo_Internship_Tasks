# Task 2: Quarterly User Access Review

**Torodo Cyber Security Internship · Review date: 30 November 2026**

This folder contains the working area and deliverables for Task 2. The exercise uses the fictional Ghatpath Coach Lines dataset supplied by Torodo.

## Task scope

Review access for employees and contractors across:
- Staff directory (`directory`)
- Booking Console (`booking_console`)
- Finance System (`finance`)
- Remote-access VPN (`vpn`)

The review follows the supplied `policy/ACCESS-POLICY.md`. Use the policy's date, identity-matching, enabled-state, precedence, severity and remediation rules exactly.

## Privacy and handling

The source kit explicitly says not to upload its exports to online AI tools or websites. Keep the original HR and system exports on the local workstation. Do not commit the source ZIP, raw CSV exports, names, email addresses, account identifiers, session logs, or any other staff-level records to this public repository.

Run the review locally against the original kit. Only publish the final reviewed deliverables after checking them for sensitive or identifying data, and only where the task's sharing instructions permit it.

## Human-led review standard

This repository is a working record, not a claim that an automated script replaces analyst judgement. The analyst should:
1. Read the access policy and record the relevant interpretation.
2. Inspect the source fields and date/time formats.
3. Resolve identities only using the policy's ordered matching rules.
4. Review every rule and its precedence conditions.
5. Validate calculations and sampled findings manually.
6. Run the supplied shape checker and investigate every failure.
7. Record assumptions, data-quality issues, limitations, and decisions transparently.

No finding should be invented or inferred from a name, partial match, or unsupported assumption. All conclusions must be traceable to source evidence.

## Folder guide

- `policy-notes/` — analyst notes about the policy, date handling, enabled states and precedence.
- `working/` — local analysis scripts and non-sensitive working templates.
- `deliverables/` — final report, findings and identity map, after local analysis and privacy review.
- `communication/` — IT/security team message and escalation memo.

## Status

- [x] Dedicated Task 2 folder created.
- [ ] Review source kit locally.
- [ ] Complete identity matching.
- [ ] Apply AR-1 to AR-8 and SOD-1 to SOD-4.
- [ ] Validate findings with Torodo's checker.
- [ ] Complete report and escalation memo.
- [ ] Perform privacy review and publish permitted outputs.

## Submission

The Task 2 dashboard requires one public link that opens without signing in. Submit this folder's repository link only after all required deliverables are complete and verified.
