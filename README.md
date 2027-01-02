# OpenFC Lite 20x20

Open source Betaflight flight controller built on the RP2354A, 20 x 20 mm
mounting pattern, part of the incutec OpenDrone line.

<p>
<img src="images/front.png" width="400" alt="OpenFC Lite 20x20 top" />
<img src="images/back.png" width="400" alt="OpenFC Lite 20x20 bottom" />
</p>

[![Status](https://img.shields.io/endpoint?url=https://opendrone.be/api/status/OpenFC-Lite-Mini.json)](https://github.com/OpenDrone-hw/.github/blob/main/CONTRIBUTING.md#the-life-of-a-project)
[![Shop](https://img.shields.io/badge/shop-opendrone.be-ffb700)](https://opendrone.be/products/openfc-lite?Model=20%C3%9720)
[![Discord](https://img.shields.io/badge/Discord-%23flight--controllers-5865F2?logo=discord&logoColor=white)](https://discord.com/channels/1494019459822653512/1494783056026796262)
[![Video](https://img.shields.io/badge/YouTube-How%20Flight%20Controllers%20Work-FF0000?logo=youtube&logoColor=white)](https://www.youtube.com/watch?v=XDYZoMRJFeQ)
[![OSHWA](https://img.shields.io/badge/OSHWA-BE000027-0099b0)](https://certification.oshwa.org/be000027.html)

## Specifications

| | |
|---|---|
| Firmware | Betaflight |
| MCU | RP2354A |
| IMU | BMI270 |
| Barometer | None |
| Blackbox | microSD |
| OSD | Analog and digital |
| Analog VTX control | SmartAudio or IRC Tramp, on pad TP0 |
| UARTs | 3 |
| General-purpose I/O | 4 PWM-capable pins (GPIO22-25) on the 8-pin connector, bidirectional DShot in Betaflight |
| RX | External, CRSF or SBUS |
| Input | 3-6S* LiPo (9.0-25.2 V) |
| BEC | 10 V switchable + 5 V always-on, 3 A |
| Current sense | Yes |
| USB | USB-C |
| Mounting | 20 x 20 mm, 3.0 mm holes |
| Dimensions | 26.9 x 26.9 mm |
| PCB | 6-layer, 1.6 mm |

* 2S also works. The 10 V output then drops to battery voltage.

DJI O3 or O4: the SBUS wire (VTX connector pin 6) reaches UART1 RX, the default receiver input, only through solder jumper JP1, which ships open. A receiver on the RX1 pad works with the stock DJI cable. To take SBUS from the air unit instead, bridge JP1. On a rev3.3 FC pin 6 is wired to RX1 directly: remove the SBUS wire from the DJI cable when a receiver is fitted.

Technical write-up, part list and layout constraints: [AGENTS.md](AGENTS.md).

The schematic is also published as a PDF, so you can read it without KiCad:
open the [latest release](https://github.com/OpenDrone-hw/OpenFC-Lite-Mini/releases/latest)
and download `OpenFC-Lite-Mini-<rev>-schematic.pdf` from its assets.

## Firmware

The FC runs Betaflight. INAV has a test version for it, see [Other firmware](#other-firmware).

| | |
|---|---|
| Firmware | [Betaflight](https://github.com/betaflight/betaflight) |
| Ships with | 2026.12.0-alpha or 2026.6.3 |
| Newest tested | 2026.6.3 |
| Official release | None yet. [Betaflight has the FC](https://github.com/betaflight/config/pull/1284), but not in a stable version |
| Our file | [2026.6.3](firmware/OpenFC-Lite-Mini-rev3.3_betaflight_2026.6.3-f5f05a4_cfg-673b338_OPENFC_LITE_MINI_RP2350A.uf2), for rev3.3 and rev3.4 |
| SHA-256 | `d489c7a7f2aca037af8bce38565ba8daab54338bbd73aadcc2047e39e1eedf53` |
| Source of 2026.6.3 | [Betaflight](https://github.com/OpenDrone-hw/betaflight/tree/f5f05a4fce3358e79d68fd35619918ed5afc10f5), [target](https://github.com/OpenDrone-hw/betaflight-config/tree/673b3380f19eb833f2eeee0a8f6fb16ae091eb24), [how it is built](https://github.com/OpenDrone-hw/betaflight/blob/opendrone/2026.6/OPENDRONE.md#build) |
| Source of 2026.12.0-alpha | [Betaflight](https://github.com/betaflight/betaflight/tree/d593400a05a5e142c0f6f83cc45c237ef078c634), [target](https://github.com/OpenDrone-hw/betaflight-config/tree/a2b666618fdbd87c7de965a1d102bff0543a020a) |
| Name in the CLI | `OPENFC_LITE_MINI_RP2350A` |
| How to update | [opendrone.be/guides/flash](https://opendrone.be/guides/flash) |

Type `version` in the CLI tab to see what your FC runs. Use our file until a
stable Betaflight has this FC.

Other builds are in the [archive](firmware/archive/).

### Other firmware

| | |
|---|---|
| INAV | [Test version](https://github.com/iNavFlight/inav/pull/12236), no release yet. No analog OSD or bidirectional DShot. Check the gyro direction before you fly: [INAV's page](https://github.com/iNavFlight/inav/blob/next-10.1/docs/boards/OPENFC_LITE_MINI.md) |
| ArduPilot | Not yet. [Support for the chip](https://github.com/ArduPilot/ardupilot/pull/32995) is in review |
| PX4 | No, PX4 [does not support the chip](https://github.com/PX4/PX4-Autopilot/issues/24187) |

## Connectors

In the [back view](images/back.png), the microSD slot is on the left and
USB-C is on the right. TX and RX are named from the controller's side.

- **P1** is the upper eight-pin socket. From right to left, pins 1-8 are
  battery, ground, current sense, telemetry, M1, M2, M3 and M4. The cable goes
  pin 1 to pin 1 on an OpenESC.
  Pin 4 shares the `RP0` pad. OpenESC leaves it unused and returns telemetry
  over the motor signal lines.
- **U8** is the lower six-pin socket. From left to right, pins 1-6 are
  switched 10 V, ground, TX0, RX0, ground and DJI SBUS.
  Pin 6 reaches the `RX1` pad only through solder jumper JP1, open as shipped.

The 10 V output (U8 pin 1 and the `10v` pad) is on as soon as the battery is
connected, and off on USB power alone. With Betaflight 2026.6.3,
mode `USER1` in the Modes tab turns it off.

**Analog OSD**: Betaflight starts set up for a digital video system. In
the OSD tab set Video Format to Auto, PAL or NTSC and save.

**Analog VTX control** (SmartAudio or IRC Tramp): solder the control wire to pad
`TP0` and set PIO UART0 to `VTX (TBS SmartAudio)` or `VTX (IRC Tramp)` in the
Ports tab. `TX0` and `TX1` do not work for this: the VTX answers on the same
wire, and UART0 and UART1 cannot listen on their TX pin. A GPS then goes on
`TX0` and `RX0`.

These steps are for the build on [opendrone.be/guides/flash](https://opendrone.be/guides/flash).
Type `version` in the CLI tab; if yours is another one, update.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). What pairs with what, and what is
available: [opendrone.be](https://opendrone.be).

## License

Hardware licensed under [CERN-OHL-S-2.0](https://ohwr.org/cern_ohl_s_v2.txt),
see [LICENSE](LICENSE).
