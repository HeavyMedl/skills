# Catalog entry

```markdown
### CTX-02 Public requests cannot select unpublished content

- **Behavior:** If a public request asks for unpublished content, then the app shall return the published version.
- **Proof:** unit, system
- **Source:** Security review, 2026-03-02
- **Module:** delivery
- **Status:** active
- **Revision:** 1
```

- **ID:** area prefix and the next free number. Never reuse or renumber one.
- **Behavior:** one observable result, in an EARS pattern: "The X shall Y",
  "When T, the X shall Y", "While S, ...", "If T, then the X shall Y", or
  "Where F, ...". Say what happens, not which code does it.
- **Proof:** each test layer that must prove it, separated by commas. Other
  evidence is `kind: detail`, such as `benchmark: make bench`, without commas.
- **Source:** who or what asked for it. Write "proposed by the agent" for one
  the user did not ask for, and get agreement.
- **Module:** the owner in the architecture map. Optional. **Contract:** who
  outside depends on it. Optional.
- **Status:** `proposed`, `active` or `retired`, with a date and reason.
- **Revision:** starts at 1. Raise it when the meaning changes.

Split an entry if half of it could fail alone. Keep examples in tests.

Cite the ID in the test's name, with the catalog's digits: `CTX-02: ignores a
draft parameter`, `test_ctx_02_ignores_draft`, or `TestCTX_02_IgnoresDraft` in
Go. Cite a later revision as `CTX-02@2` or `ctx_02_r2`. Retire an entry; never
delete it.
