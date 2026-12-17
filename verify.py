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
    file = (Path(".") if lib == "Reader_BNC" else base) / (lib + ".pretty") / (name + ".kicad_mod")
    footprint = file.read_text(encoding="utf-8")
    pads = set(re.findall(r'\(pad "([^"]+)"', footprint))
    assert pads == pins[comp.get("ref")], file
    assert '(model "' in footprint, file

for i in range(3):
    j, r, c = i + 1, 2*i + 1, 3*i + 1
    assert {f"J{j}.1", f"U{j}.4", f"R{r}.1", f"C{c}.1"} in nets
    assert {f"U{j}.1", f"R{r}.2", f"C{c}.2", f"R{r+1}.1"} in nets
    assert {f"U4.{(3, 6, 7)[i]}", f"R{r+1}.2", f"C{c+1}.1"} in nets

for group in [
    "U4.1 U6.5 U8.4 U1.5 U2.5 U3.5 C11.1 C12.1",
    "U4.20 U7.5 U5.2 R7.1 R8.2 Y1.1 Y1.4 C13.1 C14.1",
    "U4.2 U4.19 U4.4 U4.5 U4.8 U5.41 J1.2 J2.2 J3.2 J4.SH J5.2 "
    "U1.3 U2.3 U3.3 U8.2 U8.3 U8.5 Y1.2 C10.2 C25.2 C26.2",
    "U8.6 U1.2 U2.2 U3.2 C26.1 C28.1 C29.1 C30.1",
    "U8.1 C24.1", "U8.8 C24.2", "U8.7 C25.1", "U4.18 C10.1",
    "U4.12 U5.23 R7.2", "U4.14 U5.21", "U4.16 U5.19",
    "U4.15 U5.20", "U4.13 U5.22", "U4.11 U5.26 R8.1",
    "Y1.3 R15.1", "R15.2 U4.17", "J5.1 R16.2 R17.1", "U5.4 R16.1",
    "U5.13 R11.1", "U5.14 R12.1", "D1.1 J4.A7 J4.B7",
    "D1.3 J4.A6 J4.B6", "D1.6 R11.2", "D1.4 R12.2",
]:
    assert any(set(group.split()) <= net for net in nets), group

import csv
with open("BOM.csv", newline="") as file:
    rows = list(csv.DictReader(file))[:-1]
omit = set("J3 U3 R5 R6 C7 C8 C9 C30".split())
seen = set()
for row in rows:
    refs = set(row["References"].split())
    assert not refs & seen
    seen.update(refs)
    assert len(refs) == int(row["Qty 3ch"])
    assert len(refs - omit) == int(row["Qty 2ch"])
    for ref in refs:
        comp = tree.find(f".//comp[@ref='{ref}']")
        assert comp.findtext("footprint") == row["KiCad footprint"]
        for field in ("MPN", "Source"):
            assert comp.findtext(f"fields/field[@name='{field}']") == row[field]
assert seen == pins.keys()
print(f"Checked {len(pins)} components, both BOM variants and critical nets")
