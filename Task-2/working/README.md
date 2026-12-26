# Local Working Area

Run all analysis locally against the original Torodo task kit. Do not upload source exports to online AI tools or commit raw exports to this public repository.

Suggested local layout:
```
local-task-kit/                 # private; keep outside the public repository
  exports/
  hr/
  policy/
  templates/
  tools/

public-repository/
  Task-2/
    policy-notes/
    working/
    deliverables/
    communication/
```

The analysis code should use Python 3.9+ standard library where practical. Keep scripts deterministic, document matching precedence, and emit reproducible CSV outputs. Before publishing, inspect every output for staff-level data and follow Torodo's sharing instructions.

The supplied Torodo checker validates output structure and references to existing accounts. It does not validate whether findings are complete or correct; analyst review remains required.
