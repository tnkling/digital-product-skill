import json
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from scripts.check import run, unique_keys


class Production(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        self.folder = self.root / "Customer"
        self.folder.mkdir()
        self.out = self.root / "Uploads"
        self.plan = {"files": {}, "uploads": {}}

    def add(self, name, data=b"demo", **settings):
        path = self.folder / name
        path.write_bytes(data)
        self.plan["files"][name] = settings
        self.plan["uploads"][name] = [name]
        return path

    def test_inventory_and_zip(self):
        self.add("A.txt")
        self.add("B.txt", b"second")
        self.plan["uploads"] = {"Pair.zip": ["A.txt", "B.txt"]}
        result = run(self.plan, self.folder)
        self.assertFalse(result["built"])
        self.assertEqual(list(self.root.iterdir()), [self.folder])
        report = run(self.plan, self.folder, self.out)
        self.assertTrue(report["built"])
        with ZipFile(self.out / "Pair.zip") as z:
            self.assertEqual(z.namelist(), ["A.txt", "B.txt"])
            self.assertEqual(z.read("B.txt"), b"second")
        self.assertEqual(report["uploads"]["Pair.zip"]["bytes"], (self.out / "Pair.zip").stat().st_size)

    def test_sources_remain_separate(self):
        self.add("Guide.txt")
        (self.folder / "master.psd").write_bytes(b"private")
        with self.assertRaisesRegex(ValueError, "Extra"):
            run(self.plan, self.folder, self.out)
        self.assertFalse(self.out.exists())

    def test_missing_and_empty(self):
        path = self.add("Missing.txt", b"")
        with self.assertRaisesRegex(ValueError, "Empty"):
            run(self.plan, self.folder)
        path.unlink()
        with self.assertRaisesRegex(ValueError, "Missing"):
            run(self.plan, self.folder)

    def test_no_overwrite(self):
        self.add("Doc.txt")
        self.out.mkdir()
        with self.assertRaises(ValueError):
            run(self.plan, self.folder, self.out)
        with self.assertRaises(ValueError):
            run(self.plan, self.folder, self.folder / "Uploads")

    def test_path_escape(self):
        self.add("Guide.txt")
        for name in ["../escape.zip", "C:\\dir\\file.zip", ".secret.zip", "NUL.zip"]:
            self.plan["uploads"] = {name: ["Guide.txt"]}
            with self.assertRaises(ValueError):
                run(self.plan, self.folder)

    def test_symlink(self):
        path = self.add("Guide.txt")
        path.unlink()
        try:
            path.symlink_to(Path(__file__).resolve())
        except OSError:
            self.skipTest("No symlink support")
        with self.assertRaises(ValueError):
            run(self.plan, self.folder)

    def test_no_duplicate_inputs(self):
        self.add("Doc.txt")
        self.plan["uploads"]["Bundle.zip"] = ["Doc.txt"]
        with self.assertRaises(ValueError):
            run(self.plan, self.folder)
        with self.assertRaises(ValueError):
            json.loads('{"a":1,"a":2}', object_pairs_hook=unique_keys)

    def test_store_limits_on_outer_files(self):
        self.plan["profile"] = "etsy"
        for i in range(6):
            self.add(f"{i}.txt")
        with self.assertRaisesRegex(ValueError, "five"):
            run(self.plan, self.folder)
        self.plan["uploads"] = {"Bundle.zip": list(self.plan["files"])}
        run(self.plan, self.folder)

    def test_actual_file_limit(self):
        self.plan["profile"] = "etsy"
        with self.add("Guide.txt").open("ab") as f:
            f.truncate(20000001)
        with self.assertRaisesRegex(ValueError, "20 MB"):
            run(self.plan, self.folder, self.out)
        self.assertFalse(self.out.exists())

    def test_unsupported_direct_extension(self):
        self.add("Pattern.svg", b"<svg/>")
        run(self.plan, self.folder)
        self.plan["profile"] = "etsy"
        with self.assertRaises(ValueError):
            run(self.plan, self.folder)

    def test_raster_print(self):
        from PIL import Image
        f = self.add("Proof.png", print_inches=[2, 3], min_ppi=300)
        Image.new("RGB", (600, 900)).save(f)
        self.assertEqual(run(self.plan, self.folder)["files"][f.name]["effective_ppi"], 300)
        spec = self.plan["files"][f.name]
        spec["print_inches"] = [4, 6]
        with self.assertRaisesRegex(ValueError, "150.00"):
            run(self.plan, self.folder)
        spec["print_inches"] = [2, 2]
        with self.assertRaisesRegex(ValueError, "ratio"):
            run(self.plan, self.folder)

    def test_mislabeled_file(self):
        from PIL import Image
        Image.new("RGB", (15, 10)).save(self.add("Wrong.jpg"), format="PNG")
        with self.assertRaisesRegex(ValueError, "Extension"):
            run(self.plan, self.folder)

    def test_second_page_wrong_size(self):
        from pypdf import PdfWriter
        f = self.add("Letter.pdf", pages=2, page_mm=[215.9, 279.4])
        writer = PdfWriter()
        writer.add_blank_page(width=612, height=792)
        writer.add_blank_page(width=595, height=842)
        writer.write(str(f))
        with self.assertRaisesRegex(ValueError, "Page 2"):
            run(self.plan, self.folder)

    def test_documented_plan(self):
        from pypdf import PdfWriter
        text = Path("references/packaging.md").read_text(encoding="utf-8")
        plan = json.loads(text.split("```json")[1].split("```")[0])
        for name, settings in plan["files"].items():
            path = self.folder / name
            if settings:
                width, height = settings["page_mm"]
                doc = PdfWriter()
                doc.add_blank_page(width=width * 72 / 25.4, height=height * 72 / 25.4)
                doc.write(str(path))
            else:
                path.write_text("Choose your paper size.")
        report = run(plan, self.folder, self.out)
        self.assertEqual(len(report["uploads"]), 2)
        self.assertEqual(len(report["files"]), 3)
