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

DJI O3 or O4: the SBUS wire (VTX connector pin 6) reaches UART1 RX, the default receiver input, only through solder jumper JP1, which ships open. A receiver on the RX1 pad works with the stock DJI cable. To take SBUS from the air unit instead, bridge JP1. On rev3.3 boards pin 6 is wired to RX1 directly: remove the SBUS wire from the DJI cable when a receiver is fitted.

Technical write-up, part list and layout constraints: [AGENTS.md](AGENTS.md).

The schematic is also published as a PDF, so you can read it without KiCad:
open the [latest release](https://github.com/OpenDrone-hw/OpenFC-Lite-Mini/releases/latest)
and download `OpenFC-Lite-Mini-<rev>-schematic.pdf` from its assets.

## Firmware

The board runs Betaflight. INAV, ArduPilot and PX4 have no release for it.

Which build a board ships with, which file to install and how to update:
[opendrone.be/guides/flash](https://opendrone.be/guides/flash).

**Boards before rev3.4: connect the battery before you plug in USB.** USB on its
own can damage the 3.3 V and gyro regulators
([#100](https://github.com/OpenDrone-hw/OpenFC-Lite-Mini/issues/100)). The revision is printed on
the back of the board.

The file that page installs is the OpenDrone build of Betaflight 2026.6.3,
target `OPENFC_LITE_MINI_RP2350A` (manufacturer `OPDR`), also kept here as the
[rev3.3 UF2](firmware/OpenFC-Lite-Mini-rev3.3_betaflight_2026.6.3-f5f05a4_cfg-673b338_OPENFC_LITE_MINI_RP2350A.uf2).
Despite its name it is the build flashed on both rev3.3 and rev3.4 boards.
Boards passed QC with Betaflight 2026.12.0-alpha or this 2026.6.3 build: type
`version` in the Betaflight CLI to see which one yours runs.
See the [build and test notes](https://github.com/OpenDrone-hw/betaflight/blob/opendrone/2026.6/OPENDRONE.md).

Upstream Betaflight names the board `OPENFC_LITE_MINI`
([`ODRO`](https://github.com/betaflight/config/tree/master/configs/ODRO/OPENFC_LITE_MINI)),
with the same 30 GPIO assignments but a different UF2. The
[ODRO 2026.6.3 build](firmware/archive/OpenFC-Lite-Mini-rev3.3_betaflight_2026.6.3-d6939ca_cfg-3b9d568_OPENFC_LITE_MINI.uf2)
in `firmware/archive/` did not go through board QC.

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
connected, and off on USB power alone. Mode `USER1` in the Modes tab turns it off.

**Analog OSD**: Betaflight 2026.6.3 starts set up for a digital video system. In
the OSD tab set Video Format to Auto, PAL or NTSC and save.

**Analog VTX control** (SmartAudio or IRC Tramp): solder the control wire to pad
`TP0` and set PIO UART0 to `VTX (TBS SmartAudio)` or `VTX (IRC Tramp)` in the
Ports tab. `TX0` and `TX1` do not work for this: the VTX answers on the same
wire, and UART0 and UART1 cannot listen on their TX pin. A GPS then goes on
`TX0` and `RX0`.

These steps are for Betaflight 2026.6.3. Type `version` in the CLI tab to see
what your board runs, and [update](https://opendrone.be/guides/flash) if it is
another one. 2026.12.0-alpha sets each port in the tab of its function (Video
Transmitter, GPS) and needs a Betaflight app from 2026.12 on to save it.
2026.6.0-alpha cannot do SmartAudio or IRC Tramp on any port. With 2026.12.0-alpha
the 10 V output is always on and `USER1` does nothing. With its build `d593400`
the analog OSD stays blank while the LED strip is on
([#86](https://github.com/OpenDrone-hw/OpenFC-Lite-Mini/issues/86)).

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). What pairs with what, and what is
available: [opendrone.be](https://opendrone.be).

## License

Hardware licensed under [CERN-OHL-S-2.0](https://ohwr.org/cern_ohl_s_v2.txt),
see [LICENSE](LICENSE).
