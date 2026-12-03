# Changes for the next revision

Known changes to make in the next hardware revision. The current boards (rev3.3) ship as they are.

| Change | Why |
| --- | --- |
| LED strip driver Q6: wire it like the OpenFC Lite 30x30 (gate to 3.3 V, GPIO8 to the source, drain to the pad) | Q6 now has its gate on GPIO8 and source on GND, which inverts the signal. The target needs `ENABLE_LED_STRIP_INVERSION 1`, and firmware without it drives the strip wrongly |
| Fit the ICM-42688-P instead of the BMI270 (U9) | Betaflight accepts the BMI270 only as a second source. The footprint, its LP5912 1.8 V LDO and the target already support the ICM-42688-P |
