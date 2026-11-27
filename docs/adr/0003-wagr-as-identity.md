# ADR 0003: WAGR measured as an identity, so it holds for any selection

**Status:** Accepted

## Context
The funder method reports a weighted average revenue growth (WAGR). Each SME's growth (latest vs baseline) is weighted by its share of baseline turnover. A naive DAX measure sums per-programme contributions. That's correct for one programme, but wrong as soon as a user selects a funder or a family, because the weights were normalised per programme.

## Decision
- Gold stores, per SME, the baseline (mean of its first 3 clean months), the latest value (mean of its last 3), the growth, the weight and the contribution.
- The DAX **WAGR** measure is written as its identity, `SUM(latest) / SUM(baseline) − 1`. That equals Σ wᵢgᵢ for *whatever is selected*, because the weights re-normalise automatically.
- **WAGR Contribution** divides by the baseline of the **current selection** (`ALLSELECTED`), so contributions always sum to the displayed WAGR.
- The DQ gate asserts the identity for every programme.

## Consequences
- One measure answers questions at programme, family and funder level.
- Late reports after a steering committee move WAGR, so figures are snapshotted before they're presented.
