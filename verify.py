"""Run from the project directory. Set KICAD10_FOOTPRINT_DIR if needed."""
import os
import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

base = Path(os.getenv("KICAD10_FOOTPRINT_DIR", "/usr/share/kicad/footprints"))
with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp) / "reader.xml"
    subprocess.run(["kicad-cli", "sch", "export", "netlist", "--format",
                    "kicadxml", "-o", str(path), "Reader.kicad_sch"], check=True)
    tree = ET.parse(path)

nets = []
pins = {}
for net in tree.findall(".//net"):
    nodes = set()
    for node in net.findall("node"):
        ref, pin = node.get("ref"), node.get("pin")
        pins.setdefault(ref, set()).add(pin)
        nodes.add(f"{ref}.{pin}")
    nets.append(nodes)

for comp in tree.findall(".//comp"):
    lib, name = comp.findtext("footprint").split(":")
    file = base / (lib + ".pretty") / (name + ".kicad_mod")
    footprint = file.read_text(encoding="utf-8")
    pads = set(re.findall(r'\(pad "([^"]+)"', footprint))
    assert pads == pins[comp.get("ref")], file
    assert '(model "' in footprint, file

for i in range(3):
    j, r, c = i + 1, 2*i + 1, 3*i + 1
    assert {f"J{j}.1", f"U{j}.4", f"R{r}.1", f"C{c}.1"} in nets
    assert {f"U{j}.1", f"R{r}.2", f"C{c}.2", f"R{r+1}.1"} in nets
    assert {f"U4.{5+i}", f"R{r+1}.2", f"C{c+1}.1"} in nets

for group in ["U4.8 U1.3 U2.3 U3.3 R15.2 R16.1 C22.1",
              "U4.1 U4.20 U6.5 R7.1 R8.2", "U5.2 U7.5",
              "U4.2 U4.3 U4.19 U5.41 J1.2 J2.2 J3.2 J4.SH",
              "U4.13 U5.18", "U4.14 U5.20", "U4.15 U5.19",
              "U4.16 U5.21", "U4.17 U5.17", "U5.13 R11.1",
              "U5.14 R12.1", "D1.1 J4.A7 J4.B7", "D1.3 J4.A6 J4.B6",
              "D1.6 R11.2", "D1.4 R12.2"]:
    assert any(set(group.split()) <= net for net in nets), group
print(f"Checked {len(pins)} components and critical nets")
