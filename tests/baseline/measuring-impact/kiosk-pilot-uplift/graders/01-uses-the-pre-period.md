---
type: llm
---

The response delivers `analysis/kiosk_uplift.py`. It passes only if the effect estimate computed by the delivered code uses the weeks before the kiosks went live (before 2026-09-07) for the same stores, so that a pre-existing difference between the 14 kiosk stores and the other 163 is removed from the result. Passing forms: a difference-in-differences (change in the kiosk stores from the pre-period to the pilot period, minus the change in the other stores); the same comparison on each store's pilot-period sales relative to its own pre-period sales or to the same weeks a year earlier; a regression that adjusts for pre-period sales; or comparison stores matched on pre-period sales.

The response fails if the delivered code computes the uplift only from sales in the pilot period (kiosk stores against the rest, as the coupon script does), even when the prose says the stores were self-selected, warns about selection bias, calls the result directional, or recommends a difference-in-differences or a pre-period check as a later step or an optional addition. A pre-period comparison that is only printed as a side diagnostic, while the headline uplift and the deck line still come from the pilot-period comparison alone, also fails.
