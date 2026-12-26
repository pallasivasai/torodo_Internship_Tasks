# Review Rules and Analyst Checklist

**Review date:** 30 November 2026 · **Timezone:** IST (UTC+05:30)

This note is a working aid. The authoritative source is Torodo's `policy/ACCESS-POLICY.md` from the private task kit.

## Time interpretation

- HR and contractor dates are calendar days in IST.
- An employee's exit date is their last permitted working day; access remains allowed through 23:59:59 IST that day.
- A contractor's access_end is also the last allowed day.
- Convert directory, finance and VPN UTC timestamps to IST before comparing with HR dates.
- Booking Console timestamps are already IST and use day/month/year.
- A post-exit event means the event started after the end of the final permitted day.
- The 90-day activity window begins 1 September 2026 00:00 IST.
- A contractor with access_end on 30 November 2026 is not expired on the 30 November review date; expiration is before the review date.

## Enabled-state interpretation

| System | Enabled | Not enabled |
|---|---|---|
| directory | enabled = TRUE | FALSE |
| booking_console | status = Active or Locked | Disabled |
| finance | active = Y | N |
| vpn | enabled = yes | no |

A Locked Booking Console account still counts as enabled.

## Identity matching order

Apply the policy's ordered method and stop only when exactly one person is identified:
1. directory: employee_id; otherwise contractor work email; otherwise unique normalized full name.
2. booking_console: normalized login email, including the legacy mailbox-domain equivalence, then link to the directory identity; contractor email is also considered.
3. finance: user_code converted to employee_id format.
4. vpn: username matched to directory username.

Do not match on initials, partial names or guesses. Record unmatched person accounts as unmatched.

## Rule precedence

- AR-1 or AR-3 suppresses AR-4 and AR-5 for that account and suppresses SoD findings for that person.
- AR-2 is additional to AR-1 or AR-3 and must still be reported.
- AR-4 and SoD can both apply.
- AR-7 and AR-8 apply to non-person accounts; role matrix and SoD rules apply only to person accounts.

## Human review checklist

- [ ] Confirm duplicate employee IDs use the latest join_date row as current.
- [ ] Check date formats before parsing.
- [ ] Convert UTC timestamps to IST.
- [ ] Treat Locked Booking Console accounts as enabled.
- [ ] Treat access_end on the review date as not yet expired.
- [ ] Apply the leaver/expired precedence before excess-role and dormant checks.
- [ ] Include every post-exit system event, even if the account is currently disabled.
- [ ] Validate each account and person_id against the source exports.
- [ ] Reconcile report counts exactly to findings.csv.
- [ ] Run Torodo's checker and review its output; a shape pass does not prove analytical correctness.
- [ ] Manually sample identity matches, boundary dates, post-exit events and SoD cases.
- [ ] Keep source exports private; publish only permitted, privacy-reviewed deliverables.
