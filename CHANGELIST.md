# Changes for the next revision

Known changes to make in the next hardware revision. The current boards (rev3.3) ship as they are.

| Change | Why |
| --- | --- |
| LED strip driver Q6: wire it like the OpenFC Lite 30x30 (gate to 3.3 V, GPIO8 to the source, drain to the pad) | Q6 now has its gate on GPIO8 and source on GND, which inverts the signal. The target needs `ENABLE_LED_STRIP_INVERSION 1`, and firmware without it drives the strip wrongly |
| Gyro (U9) still open. Candidate: BMI423 | Betaflight accepts the BMI270 only as a second source. The ICM-42688-P is too expensive. The BMI423 driver is on Betaflight master (#15742, uses the BMI270 pin-out) but not in 2026.6 |
