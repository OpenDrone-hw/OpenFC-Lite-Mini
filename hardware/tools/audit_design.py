#!/usr/bin/env python3
"""Check the OpenFC Lite 20x20 schematic and optionally a Betaflight config.h."""

from __future__ import annotations

import argparse
import collections
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

HW = Path(__file__).resolve().parents[1]
REPO = HW.parent
SCH = HW / "OpenFC.kicad_sch"
AGENTS = REPO / "AGENTS.md"
MAC_CLI = "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"

PASSIVE = re.compile(r"^(R|C|L|FB|TP)\d")
RAIL_33 = re.compile(r"(^|/)\+?3(\.3|V3)V?$", re.I)


# ---------- netlist ----------

def export_netlist(cli: str):
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "board.xml"
        subprocess.run([cli, "sch", "export", "netlist", "--format", "kicadxml",
                        "-o", str(out), str(SCH)], check=True, stdout=sys.stderr)
        root = ET.parse(out)

    parts = {}
    for comp in root.findall("./components/comp"):
        props = {p.get("name"): p.get("value", "") for p in comp.findall("property")}
        # The J-series solder pads are DNP but still carry signals.
        if "exclude_from_board" in props or ("dnp" in props and not comp.get("ref").startswith("J")):
            continue
        parts[comp.get("ref")] = {
            "value": comp.findtext("value", ""),
            "footprint": comp.findtext("footprint", "").split(":")[-1],
            "mpn": props.get("MPN", ""),
            "lcsc": props.get("LCSC", ""),
            "dnp": "dnp" in props,
            "sheet": comp.find("sheetpath").get("names").strip("/") or "root",
        }

    nets = {}       # net name -> [(ref, pin, function)]
    pin_net = collections.defaultdict(dict)  # ref -> pin -> net
    for net in root.findall("./nets/net"):
        name = net.get("name")
        nodes = [(n.get("ref"), n.get("pin"), n.get("pinfunction", ""))
                 for n in net.findall("node") if n.get("ref") in parts]
        nets[name] = nodes
        for ref, pin, _ in nodes:
            pin_net[ref][pin] = name
    return parts, nets, pin_net


# ---------- AGENTS.md GPIO map ----------

def documented_gpio():
    text = AGENTS.read_text()
    m = re.search(r"### GPIO map\n(.*?)(\n\n|\Z)", text, re.S)
    if not m:
        sys.exit("AGENTS.md has no '### GPIO map' table")
    doc = {}
    for line in m.group(1).splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) != 2 or not re.match(r"^\d", cells[0]):
            continue
        nums = []
        for part in cells[0].split(","):
            a, _, b = part.strip().partition("-")
            nums += range(int(a), int(b or a) + 1)
        for n in nums:
            if n in doc:
                sys.exit(f"Duplicate GPIO{n} in AGENTS.md")
            doc[n] = cells[1]
    return doc


def target_pins(path):
    """Read literal pin assignments from a flat Mini target header."""
    text = re.sub(r"/\*.*?\*/|//[^\n]*", " ", path.read_text(), flags=re.S)
    if re.search(r"^\s*#\s*(if|include|undef)", text, re.M):
        sys.exit("Expected a flat config.h with literal pin definitions")
    defines = {}
    for name, value in re.findall(r"^[ \t]*#[ \t]*define[ \t]+(\w+)\b(.*)$", text, re.M):
        if name in defines:
            sys.exit(f"Duplicate definition of {name}")
        defines[name] = value.strip()
    identity = (defines.get("MANUFACTURER_ID"), defines.get("BOARD_NAME"))
    if defines.get("FC_TARGET_MCU") != "RP2350A" or identity not in {
        ("ODRO", "OPENFC_LITE_MINI"), ("OPDR", "OPENFC_LITE_MINI_RP2350A")
    }:
        sys.exit("Expected ODRO OPENFC_LITE_MINI or OPDR OPENFC_LITE_MINI_RP2350A on RP2350A")
    pins = {}
    for name, value in defines.items():
        if name.endswith("_PIN"):
            if not re.fullmatch(r"PA(?:0|[1-9][0-9]*)", value):
                sys.exit(f"Expected a literal PA pin for {name}, found {value!r}")
            pins[name[:-4]] = int(value[2:])
    return " ".join(identity), pins


def signal(net):
    """Translate KiCad signal names into the target's pin names."""
    name = net.rsplit("/", 1)[-1].replace(".", "_")
    if re.fullmatch(r"M[1-4]", name):
        return "MOTOR" + name[1]
    aliases = {
        "GYRO_INT": "GYRO_1_EXTI", "CS": "GYRO_1_CS", "FLASH_CS": "SDCARD_SPI_CS",
        "PU0RX": "PIOUART0_RX", "U1RX": "UART1_RX", "LED_STRIP_L": "LED_STRIP",
        "10V_ENABLE": "PINIO1", "ESC_CURR": "ADC_CURR",
    }
    return aliases.get(name, name.replace("_MOSI", "_SDO").replace("_MISO", "_SDI"))


# ---------- helpers ----------

def md_table(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join(["---"] * len(headers)) + "|"]
    out += ["| " + " | ".join(str(x) for x in r) + " |" for r in rows]
    return "\n".join(out)


def two_pin_partner(pin_net, ref, net):
    """For a two-pin part on `net`, the net on its other pin."""
    others = [n for n in pin_net[ref].values() if n != net]
    return others[0] if len(pin_net[ref]) == 2 and len(others) == 1 else None


def caps_to_gnd(nets, pin_net, net):
    return sorted({r for r, _, _ in nets.get(net, []) if r.startswith("C")
                   and two_pin_partner(pin_net, r, net) == "GND"})


def pullup_33(nets, pin_net, net):
    return sorted({r for r, _, _ in nets.get(net, []) if r.startswith("R")
                   and RAIL_33.search(two_pin_partner(pin_net, r, net) or "")})


def find_ref(parts, pattern, field="value"):
    refs = [r for r, p in parts.items() if re.search(pattern, p[field], re.I)]
    return sorted(refs)[0] if refs else None


# ---------- audit ----------

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--kicad-cli", default=shutil.which("kicad-cli") or MAC_CLI)
    ap.add_argument("--target", type=Path, metavar="config.h", help="compare literal Betaflight pin assignments")
    args = ap.parse_args()

    target = target_pins(args.target) if args.target else None
    parts, nets, pin_net = export_netlist(args.kicad_cli)
    doc = documented_gpio()
    lines, findings = [], []
    W = lines.append

    mcu = find_ref(parts, r"^RP235[04]A")
    imu = find_ref(parts, r"BMI2|ICM-?4|LSM6")
    sd = find_ref(parts, r"TF-|micro ?SD")
    if not mcu:
        sys.exit("no RP235xA found in the schematic")

    W("# OpenFC Lite 20x20 design audit\n")
    W(f"Netlist exported from `{SCH.name}` with kicad-cli. MCU {mcu} ({parts[mcu]['value']}), "
      f"IMU {imu} ({parts[imu]['value'] if imu else '-'}), microSD {sd or '-'}.\n")

    # 1. Parts
    W("## 1. Active parts and connectors\n")
    rows = []
    for ref in sorted(parts, key=lambda r: (re.sub(r"\d", "", r), int(re.sub(r"\D", "", r) or 0))):
        p = parts[ref]
        if PASSIVE.match(ref):
            continue
        rows.append([ref + (" DNP" if p["dnp"] else ""), p["value"], p["mpn"] or "-",
                     p["lcsc"] or "-", p["footprint"], p["sheet"]])
    W(md_table(["Ref", "Value", "MPN", "LCSC", "Footprint", "Sheet"], rows))
    counts = collections.Counter(PASSIVE.match(r).group(1) for r in parts if PASSIVE.match(r))
    W("\nPassives: " + ", ".join(f"{n} {k}" for k, n in sorted(counts.items())) + ".\n")

    # 2. GPIO map against AGENTS.md
    W("## 2. GPIO map\n")
    wired = {int(match[1]): net for net, nodes in nets.items() for ref, _, func in nodes
             if ref == mcu and (match := re.match(r"GPIO(\d+)", func))}
    observed = {}
    rows = []
    for g in sorted(set(range(30)) | wired.keys() | doc.keys()):
        net = wired.get(g, "")
        others = sorted({r for r, _, _ in nets.get(net, []) if r != mcu})
        if g not in doc:
            findings.append(("MED", f"GPIO{g} missing from AGENTS.md"))
        role = signal(net)
        if not others:
            findings.append(("HIGH", f"GPIO{g} has no connection to another board reference"))
        elif role in observed:
            findings.append(("HIGH", f"{role} on both GPIO{observed[role]} and GPIO{g}"))
        else:
            observed[role] = g
        rows.append([g, doc.get(g, "-"), net or "-", ", ".join(others) or "-"])
    W(md_table(["GPIO", "AGENTS.md function", "Net", "Other refs on net"], rows))
    W("")

    # 3. Rails
    W("## 3. Power rails\n")
    rows = []
    for net in sorted(n for n in nets if re.search(r"(^|/)\+", n)):
        caps = caps_to_gnd(nets, pin_net, net)
        rows.append([f"`{net}`", len(nets[net]), len(caps), ", ".join(caps) or "-"])
    W(md_table(["Rail", "Pins", "Caps to GND", "Caps"], rows))
    W("")

    # 4. Betaflight manufacturer guideline checks
    W("## 4. Checks\n")
    if target is not None:
        identity, pins = target
        W(f"Compared {len(pins)} literal pin definitions in `{identity}` with the schematic.\n")
        for role in sorted(pins.keys() | observed.keys()):
            if pins.get(role) != observed.get(role):
                findings.append(("HIGH", f"{role}_PIN: target GPIO {pins.get(role, '–')}, "
                                         f"schematic GPIO {observed.get(role, '–')}"))
    else:
        W("No firmware target supplied. Add `--target path/to/config.h` to compare pin assignments.\n")

    # Compare complete nets. Different sheets can use the same local signal name.
    expected_nets = {role: wired[gpio] for role, gpio in observed.items()}
    expected_nets.update({"+BATT": "+BATT", "GND": "GND", "+10V": "+10V", "CURRENT": "/PADS/CURRENT"})
    for ref, expected in {
        "P1": "+BATT GND CURRENT PIOUART0_RX MOTOR1 MOTOR2 MOTOR3 MOTOR4",
        "U8": "+10V GND UART0_TX UART0_RX GND UART1_RX",
    }.items():
        for pin, role in enumerate(expected.split(), 1):
            actual = pin_net[ref].get(str(pin))
            if not actual or actual != expected_nets.get(role):
                findings.append(("HIGH", f"{ref}.{pin} expected {role}, found {actual or 'open'}"))

    for socket, pin, pad, gpio in (("P1", "4", "J44", 3), ("U8", "6", "J8", 7)):
        if not (pin_net[socket].get(pin) == pin_net[pad].get("1") == wired.get(gpio)):
            findings.append(("HIGH", f"{socket}.{pin}, {pad}.1 and GPIO{gpio} must share a net"))

    for gpio, other, value in (
        (28, pin_net["P1"].get("3"), "1k"),
        (29, "+BATT", "100k"),
        (29, "GND", "10k"),
    ):
        net = wired.get(gpio)
        if not other or not any(
            two_pin_partner(pin_net, r, net) == other
            for r, _, _ in nets.get(net, []) if r.startswith("R") and parts[r]["value"] == value
        ):
            label = "P1.3" if gpio == 28 else other
            findings.append(("HIGH", f"GPIO{gpio} has no {value} resistor to {label}"))

    for g in (28, 29):
        caps = caps_to_gnd(nets, pin_net, wired.get(g))
        if not any(parts[r]["value"] == "100n" for r in caps):
            findings.append(("HIGH", f"ADC input GPIO{g} has no 100 nF capacitor to GND"))

    for role in ("GYRO_1_CS", "SDCARD_SPI_CS", "I2C0_SDA", "I2C0_SCL"):
        g = observed.get(role)
        if g is None:
            findings.append(("MED", f"No GPIO for {role}"))
        elif not pullup_33(nets, pin_net, wired[g]):
            severity = "MED" if role.startswith("I2C") else "HIGH"
            findings.append((severity, f"{role} GPIO{g} has no pull-up to 3.3 V"))

    run = [n for p, n in pin_net[mcu].items()
           if any(r == mcu and pp == p and f.upper().startswith("RUN") for r, pp, f in nets[n])]
    if not run or not (RAIL_33.search(run[0]) or pullup_33(nets, pin_net, run[0])):
        findings.append(("HIGH", "RUN is neither tied to nor pulled up to 3.3 V"))

    led_g = observed.get("LED0")
    if led_g is None:
        findings.append(("MED", "No GPIO for the status LED"))
    else:
        leds, seen, frontier = set(), set(), [wired[led_g]]
        while frontier:  # follow series resistors from the GPIO to the LED
            net = frontier.pop()
            seen.add(net)
            for r, _, _ in nets.get(net, []):
                if r.startswith(("D", "LED")):
                    leds.add(r)
                elif r.startswith("R"):
                    partner = two_pin_partner(pin_net, r, net)
                    if partner and partner not in seen and partner != "GND" and not partner.startswith("+"):
                        frontier.append(partner)
        leds = sorted(leds)
        blue = [r for r in leds if re.search(r"blue|blu", parts[r]["value"] + parts[r]["mpn"], re.I)]
        names = ", ".join(f"{r} ({parts[r]['value']})" for r in leds)
        W(f"Status LED on GPIO{led_g}: {names or 'none'}.\n")
        if not blue:
            findings.append(("MED", f"status LED on GPIO{led_g} is not marked blue in its value or MPN"))

    W(md_table(["Severity", "Finding"], findings) if findings else "No findings.")
    print("\n".join(lines))
    return 1 if findings else 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ET.ParseError, subprocess.CalledProcessError) as error:
        sys.exit(str(error))
