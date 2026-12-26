# Human Review Checklist — Task 2

This checklist must be completed by the person doing the internship task. It is deliberately not auto-ticked.

## Evidence and method
- [ ] I read the Torodo access policy and used it as the source of truth.
- [ ] I checked the review date and converted UTC event times to IST.
- [ ] I verified which HR row is current for duplicate employee IDs.
- [ ] I matched identities only by the policy's ordered matching rules.
- [ ] I checked every account in all four system exports.
- [ ] I reviewed all enabled non-person accounts against the service register.
- [ ] I applied AR-1 through AR-8 and SOD-1 through SOD-4.
- [ ] I applied rule precedence (LEAVER_ENABLED / CONTRACTOR_EXPIRED before dormant/excess-role/SoD).
- [ ] I independently checked all post-exit activity evidence.
- [ ] I manually sampled borderline dates, Locked accounts, contractor expiry and role conflicts.

## Output quality
- [ ] Every finding has exact account spelling and a valid person_id where required.
- [ ] Evidence is concise, factual and includes IST timestamps where relevant.
- [ ] Actions match the policy.
- [ ] Identity map contains every account from every export exactly once.
- [ ] Report counts reconcile exactly with findings.csv.
- [ ] At least four genuine data-quality problems are documented with file/value examples.
- [ ] The supplied checker reports 0 FAIL lines.
- [ ] I understand that a passing shape checker does not prove analytical correctness.

## Privacy and publication
- [ ] No raw HR/system exports or source ZIP are committed to the public repository.
- [ ] No private names, emails, usernames, IDs or session details are published contrary to task instructions.
- [ ] The public outputs are permitted by the task instructions and reviewed before sharing.
- [ ] The link opens in a private/incognito browser window.
