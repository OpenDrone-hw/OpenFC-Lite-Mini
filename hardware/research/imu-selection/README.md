# OpenFC Lite 20x20 IMU

## Shared footprint

The Mini uses a common 3.0 × 2.5 mm LGA-14 pattern at U9. Rev3.3 fits
the BMI270. The 1.8 V supply goes to pin 8, the 3.3 V I/O supply to pin 5
and the interrupt on pin 4 to GPIO9.

- **Pins 2 and 3** are grounded. Bosch specifies open or VDDIO for ASDx and
  ASCx when the auxiliary interface is unused and explicitly excludes ground.
- **Pin 9** is an isolated pad labelled `/IMU/CLKIN`. It is INT2 on the BMI270.
  There is no clock connection to the processor on the Mini.
- **Pins 10 and 11** are open. The separate exception for grounding these
  pins with OIS disabled applies only to this pair.

See the [BMI270 data sheet, table 22](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmi270-ds000.PDF#page=135).
The board has 0.600 × 0.270 mm lands. Bosch recommends
[0.475 × 0.250 mm with ±0.050 mm tolerance](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmi270-ds000.PDF#page=145)
for the BMI270. The shared lands are longer. Check solder coverage and pin 1
orientation for each part. A common package alone cannot establish electrical
compatibility.

## Comparing sensors

The [June 2026 investigation](https://github.com/OpenDrone-hw/OpenFC-Lite-Mini/blob/6658782b7e5b24397c7933e6b33aea35efc1d116/hardware/research/imu-selection/README.md)
recorded the original candidates and observations. Its conclusion about
grounding the unused auxiliary pins conflicts with table 22.

The two early logs used different filters and different throttle profiles.
LOG00083 covered 135 seconds with the gyro low-pass filter off. LOG00090
covered six seconds with a dynamic filter. The log headers did not identify
the fitted sensor. These recordings cannot rank the sensors or separate
supply noise, vibration and interrupt timing.

For a comparison, record the board revision and sensor alongside the log.
Check the sensing axes against the target alignment and confirm interrupt
timing under load. Use the same airframe, mounting, sample rate, filter
settings and throttle profile. Compare the unfiltered traces over equivalent
intervals. Keep the supply trace with the corresponding run.
