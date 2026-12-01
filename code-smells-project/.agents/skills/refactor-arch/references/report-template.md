# Report Templates (Phases 1, 2, and 3)

Use these exact structural formats when printing output in each phase.

---

## Phase 1 Output Template

```text
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      <Language + runtime version if known>
Framework:     <Framework + version if known>
Dependencies:  <Comma-separated dependencies from manifest (note any unused)>
Domain:        <Concise domain description and main entities/flows>
Architecture:  <Current architecture style and concrete observations>
Source files:  <N> files analyzed (~<LOC> lines of code)
DB tables:     <Comma-separated table/collection names, or "None detected">
================================
```

---

## Phase 2 Output Template

- Sort findings strictly in order: `CRITICAL` → `HIGH` → `MEDIUM` → `LOW`.
- Every finding **must** include an exact `File: <path>:<line or start-end>` reference.
- Group or list every distinct finding clearly; never merge unrelated issues just to shorten the report.
- Always end Phase 2 with the confirmation prompt and **wait for user input**.

```text
================================
ARCHITECTURE AUDIT REPORT
================================
Project: <project-directory-name>
Stack:   <Language + Framework>
Files:   <N> analyzed | ~<LOC> lines of code

## Summary
CRITICAL: <n> | HIGH: <n> | MEDIUM: <n> | LOW: <n>

## Findings

### [<SEVERITY>] <Short Anti-Pattern Title>
File: <relative/path/to/file>:<line-or-range>
Description: <Specific description citing symbols, functions, or patterns observed.>
Impact: <Concrete architectural, security, performance, or maintainability impact.>
Recommendation: <Actionable fix aligned with the MVC refactoring plan.>

(repeat for all findings ordered CRITICAL -> HIGH -> MEDIUM -> LOW)

================================
Total: <total> findings
================================

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
```

---

## Phase 3 Output Template

Only output this after refactoring is complete **and** runtime validation checks have actually been executed and passed:

```text
================================
PHASE 3: REFACTORING COMPLETE
================================
## New Project Structure
<actual directory tree of the refactored project>

## Summary of Changes
- <Brief bullet points mapping key anti-patterns fixed, deprecated APIs replaced, and API contracts preserved>

## Validation
  ✓ <Syntax/import checks passed>
  ✓ Application boots without errors
  ✓ <Endpoints tested and confirmed working (list tested routes/methods)>
  ✓ Anti-patterns and deprecated APIs resolved
================================
```
