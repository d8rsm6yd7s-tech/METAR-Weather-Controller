import csv
import hashlib
import json
import struct
import unittest
import zipfile
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
ENGINEERING = ROOT / "02_Engineering"
PRINTS = ROOT / "04_3D_Printing"
if not PRINTS.is_dir():
    PRINTS = ENGINEERING / "Rev_E_Print"


class EngineeringTests(unittest.TestCase):
    def test_public_engineering_files_match_manifest(self):
        with Path(__file__).with_name("engineering_sha256.json").open() as file:
            checksums = json.load(file)
        self.assertEqual(len(checksums), 28)
        for relative, expected in checksums.items():
            with self.subTest(file=relative):
                path = ROOT / relative
                if relative.startswith("02_Engineering/Rev_E_Print/"):
                    path = PRINTS / path.name
                self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), expected)

    def test_public_prints_are_closed_and_match_extents(self):
        metadata = json.loads((PRINTS / "Mesh_Checks.json").read_text())
        self.assertEqual(len(metadata["parts"]), 5)
        for name, measure in metadata["parts"].items():
            with self.subTest(part=name):
                blob = (PRINTS / name).read_bytes()
                count = struct.unpack_from("<I", blob, 80)[0]
                self.assertEqual(len(blob), 84 + count * 50)
                corners = Counter()
                edges = Counter()
                oriented = Counter()
                for offset in range(84, len(blob), 50):
                    coords = struct.unpack_from("<9f", blob, offset + 12)
                    vertices = tuple(tuple(round(x, 4) for x in coords[i:i + 3]) for i in (0, 3, 6))
                    # Discard degenerate triangles created by sub-tolerance coincident vertices.
                    if len(set(vertices)) != 3:
                        continue
                    corners.update(vertices)
                    for a, b in zip(vertices, (*vertices[1:], vertices[0])):
                        undirected = tuple(sorted((a, b)))
                        edges[undirected] += 1
                        oriented[undirected] += 1 if a < b else -1
                self.assertTrue(edges)
                self.assertEqual(set(edges.values()), {2})
                self.assertEqual(set(oriented.values()), {0})
                pending = {next(iter(corners))}
                visited = set()
                neighbors = {}
                for a, b in edges:
                    neighbors.setdefault(a, set()).add(b)
                    neighbors.setdefault(b, set()).add(a)
                while pending:
                    vertex = pending.pop()
                    visited.add(vertex)
                    pending.update(neighbors[vertex] - visited)
                self.assertEqual(len(visited), len(corners))
                bounds = [max(axis) - min(axis) for axis in zip(*corners)]
                for actual, expected in zip(bounds, measure["size_mm"]):
                    self.assertAlmostEqual(actual, expected, delta=.05)

    def test_pcb_mounting_holes_match_handoff(self):
        expected = [(2.54, 2.54), (2.54, 30.48), (48.26, 2.54), (48.26, 30.48)]
        boards = list((ROOT / "03_Manufacturer_References" / "Adafruit-Sparkle-Motion-PCB").glob("*.brd"))
        self.assertEqual(len(boards), 2)
        for file in boards:
            board = ElementTree.parse(file)
            holes = [
                (float(element.get("x")), float(element.get("y")))
                for element in board.findall(".//board/elements/element")
                if element.get("package") == "MOUNTINGHOLE_2.5_PLATED"
            ]
            self.assertEqual(sorted(holes), expected)
        rev_d = json.loads((ENGINEERING / "Rev_D/CAD/geometry_checks.json").read_text())
        self.assertEqual(sorted(map(tuple, rev_d["source_board_holes_mm"])), expected)
        self.assertEqual(sorted(map(tuple, rev_d["base_holes_mm"])),
                         [(8.04, 50.54), (8.04, 78.48), (53.76, 50.54), (53.76, 78.48)])

    def test_bom_structure_excludes_external_and_hidden_content(self):
        for name in ("BOM_Purchasing.csv", "BOM_Other_Materials.csv"):
            with (ENGINEERING / name).open(newline="") as f:
                rows = list(csv.reader(f))
            self.assertGreater(len(rows), 1)
            self.assertEqual(rows[0], ["Part name / description", "Mfg P/N", "DigiKey P/N", "Qty"])
            self.assertTrue(all(len(row) == 4 for row in rows))
            self.assertFalse(any("$" in cell or cell.startswith("=") for row in rows for cell in row))
