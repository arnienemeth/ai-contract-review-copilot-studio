# Risk index (0–100)

AI extraction delivers facts, and a small Python function turns them into a score. The rules are deliberately simple. A lawyer can check every point, and the same contract always gets the same score.

| Area | Max | Rule |
|---|---|---|
| Liability | 25 | cap < 25 % of annual fees → 25 · 25–75 % → 12 · otherwise 0 (no cap stated = unlimited = 0) |
| Termination | 20 | no termination for convenience → 20 · only with a fee → 10 |
| Renewal | 15 | notice ≥ 120 days **or** uncapped price increase → 15 · auto-renewal with notice 60–119 days → 8 |
| Data protection | 15 | data may leave EU/US → 15 · personal data only → 5 |
| Indemnity | 10 | one-sided (client indemnifies vendor) → 10 |
| Intellectual property | 10 | vendor owns client-specific outputs → 10 |
| Penalties | 5 | no SLA remedy → 5 · service credits as sole remedy → 3 |

**Levels:** HIGH ≥ 60 · MEDIUM ≥ 10 · LOW < 10

## Calibration

The first thresholds (HIGH ≥ 50, MEDIUM ≥ 25) matched expert labels on **82 %** of 39 contracts. Moving them to 60 / 10 raised agreement to **92 %**.

The remaining mismatches are useful findings:

| Contract | Expected | Score | Why |
|---|---|---|---|
| CTR-2024-047 Aurora (software licences) | HIGH | 45 | Licence-audit risk is not one of the 7 areas, so it is a candidate for an 8th area |
| CTR-2024-043, CTR-2024-025 | LOW | MEDIUM | Personal data plus credits-only SLA push small contracts over 10 points |

## Code

[`src/risk_index.py`](../src/risk_index.py) contains exactly the code used in the Copilot Studio *Code* node. [`tests/test_risk_index.py`](../tests/test_risk_index.py) checks the reference contract (MedSecure, 98 points), a LOW contract, string inputs and the thresholds.
