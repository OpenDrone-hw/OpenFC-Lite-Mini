# OpenFC Lite 20x20

Open source Betaflight flight controller built on the RP2354A, 20 x 20 mm
mounting pattern, part of the incutec OpenDrone line.

<p>
<img src="images/front.png" width="400" alt="OpenFC Lite 20x20 top" />
<img src="images/back.png" width="400" alt="OpenFC Lite 20x20 bottom" />
</p>

[![Status](https://img.shields.io/endpoint?url=https://opendrone.be/api/status/OpenFC-Lite-Mini.json)](https://github.com/OpenDrone-hw/.github/blob/main/CONTRIBUTING.md#the-life-of-a-project)
[![Shop](https://img.shields.io/badge/shop-opendrone.be-ffb700)](https://opendrone.be/products/openfc-lite)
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
| UARTs | 3 |
| General-purpose I/O | 4 PWM-capable pins (GPIO22-25) on the 8-pin connector; the Betaflight target runs bidirectional DShot on them |
| RX | External, CRSF or SBUS |
| Input | 3-6S* LiPo (9.0-25.2 V) |
| BEC | 10 V switchable + 5 V always-on, 3 A |
| Current sense | Yes |
| USB | USB-C |
| Mounting | 20 x 20 mm, 3.0 mm holes |
| Dimensions | 26.9 x 26.9 mm |
| PCB | 6-layer, 1.6 mm |

* Also runs on 2S; the 10 V VTX output then follows the battery voltage instead of holding 10 V.

DJI O3 or O4 together with a receiver: remove the SBUS wire (pin 6) from the DJI cable. Connector pin 6 is on the same net as the RX1 pad (UART1 RX, the default receiver input), so the air unit's SBUS output and the receiver drive one line and the receiver is not detected.

Technical write-up, part list and layout constraints: [AGENTS.md](AGENTS.md).

## Firmware

Betaflight 2026.6.3, target `OPENFC_LITE_MINI` (manufacturer `ODRO`). Boards flashed before 3 December 2026 report `OPENFC_LITE_MINI_RP2350A`: the same firmware under its earlier name. The image is in
[`firmware/`](firmware/); older ones are in `firmware/archive/`. How it is
built and tested: `OPENDRONE.md` in
[OpenDrone-hw/betaflight](https://github.com/OpenDrone-hw/betaflight/blob/opendrone/2026.6/OPENDRONE.md),
branch `opendrone/2026.6`.

To update:

1. In the Betaflight App, CLI tab: run `diff all` and save the output.
2. Run `bl rom`. The board reboots as a USB drive named `RP2350`.
3. Copy the `.uf2` from `firmware/` onto that drive. The board restarts on
   its own.
4. Reconnect, paste the saved `diff all` into the CLI and run `save`.

## In the line

What pairs with what, and what is available:
[opendrone.be](https://opendrone.be).

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

Hardware licensed under [CERN-OHL-S-2.0](https://ohwr.org/cern_ohl_s_v2.txt),
see [LICENSE](LICENSE).
