---
name: Independent External Reproduction & Audit Submission
about: Submit an independent third-party verification or reproduction receipt for CAIN-42
title: "[EXTERNAL AUDIT] <Your Handle / Org> — <Bundle ID>"
labels: external-review
---

## Reviewer Disclosure
- **Reviewer Name / Handle / Affiliation:**
- **Conflict of Interest / Independence Statement:** (e.g., unpaid independent review, no affiliation with FIRME AI CORPORATION)
- **Public Verification Key / Signed Commit URL (optional):**

## Scope Verified
- [ ] Offline cryptographic bundle verification (`python3 -I verify_cain42_external.py`)
- [ ] Full clean-room benchmark re-execution (`run_extbench_rsi1.py` or `KSR` harness)
- [ ] Tamper-rejection checks passed

## Machine-Generated Receipt
Paste the JSON output from `python3 -I verify_cain42_external.py`:

```json
{
}
```

## Findings, Discrepancies, or Critique
(Negative findings, bugs, statistical critiques, and failure modes are explicitly welcomed.)
