import os
import shutil
import subprocess
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import pymupdf
from docx import Document

from tools.document import build
from tools.printing import compare, confirm
from tools.privacy import allowed
from tools.project import (
    LOCAL,
    OUT,
    convert,
    init,
    local_file,
    manuscript,
    office,
    read_yaml,
    settings,
)


class ProjectTest(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(os.chdir, Path.cwd())
        for folder in ("templates", "styles"):
            shutil.copytree(folder, Path(tmp.name) / folder)
        os.chdir(tmp.name)
        init(True)
        self.cfg = read_yaml(LOCAL / "config.yaml")

    def test_privacy(self):
        self.assertFalse(allowed("lokal/config.yaml", b""))
        self.assertFalse(allowed("docs/tes.md", b"uji@" + b"example.invalid"))
        self.assertFalse(allowed("README.md", b"NIM " + b"1" * 10))
        self.assertTrue(allowed("README.md", b"Judul riset"))

    def test_safe_init(self):
        with self.assertRaises(ValueError):
            init(True)
        with self.assertRaises(ValueError):
            local_file("../templates/config.yaml")
        self.assertNotIn("BAB IV", manuscript(self.cfg, "proposal", False))
        self.assertIn("BAB V", manuscript(self.cfg, "skripsi", False))
        with self.assertRaises(ValueError):
            manuscript(self.cfg, "skripsi", True)

    def test_settings(self):
        self.cfg.update(profil="unimal-teknik", format={"spasi": 2})
        self.assertEqual(settings(self.cfg)["kiri"], 4)
        self.assertEqual(settings(self.cfg)["spasi"], 2)
        self.cfg["format"]["atas"] = -2
        with self.assertRaises(ValueError):
            settings(self.cfg)

    def test_revision(self):
        old, new, packet = [OUT / x for x in ("lama.pdf", "baru.pdf", "paket.pdf")]
        for name, text in [(old, "Asal"), (new, "Revisi")]:
            with pymupdf.open() as doc:
                doc.new_page().insert_text((40, 40), "Sama")
                doc.new_page().insert_text((40, 40), text)
                doc.save(name)
        with self.assertRaises(ValueError):
            confirm(new)
        self.assertEqual(compare(old, new, packet), [2])
        with pymupdf.open(packet) as doc:
            self.assertEqual(len(doc), 1)
            self.assertIn("Revisi", doc[0].get_text())
        self.assertEqual(compare(new, new, packet), [])
        self.assertFalse(packet.exists())

    @unittest.skipUnless(shutil.which("pandoc"), "Pandoc tidak tersedia")
    def test_missing_citation_fails(self):
        with self.assertRaises(subprocess.CalledProcessError):
            convert(self.cfg, "Sumber [@tidakada].", OUT / "uji.docx")

    @unittest.skipUnless(shutil.which("pandoc") and office(), "Perlu Pandoc dan LibreOffice")
    def test_full_document(self):
        self.cfg.update(
            profil="unimal-teknik",
            tanggal_pengantar="Tanggal Tetap",
            judul="Studi Akses Perpustakaan",
            metode="kualitatif",
        )
        for name in ("pengantar", "abstrak", "lampiran"):
            (LOCAL / (name + ".md")).write_text("Contoh uji " + name, encoding="utf-8")
        (LOCAL / "references.bib").write_text(
            "@book{dummy, title={Contoh Bibliografi Uji}, author={Contoh, A}, year={2000}}",
            encoding="utf-8",
        )
        with (LOCAL / "bab2.md").open("a", encoding="utf-8") as out:
            out.write("\n\nContoh uji [@dummy].\n\n![Uji gambar](assets/uji.png)\n")
        image = pymupdf.Pixmap(pymupdf.csRGB, (0, 0, 32, 32), False)
        image.clear_with(128)
        image.save(str(LOCAL / "assets/uji.png"))
        stage = "skripsi"
        target = (OUT / "skripsi.docx").resolve()
        convert(self.cfg, manuscript(self.cfg, stage, False), target)
        build(target, stage, self.cfg, settings(self.cfg), True)
        self.assertTrue(Document(target).inline_shapes)
        self.assertAlmostEqual(Document(target).sections[0].left_margin.cm, 4, places=2)
        confirm(target.with_suffix(".pdf"))
        with pymupdf.open(target.with_suffix(".pdf")) as result:
            text = " ".join(p.get_text() for p in result)
            for term in (
                "Tanggal Tetap",
                "BAB V",
                "DAFTAR ISI",
                "DAFTAR PUSTAKA",
                "LAMPIRAN",
                "bibliografi uji",
            ):
                self.assertIn(term.lower(), text.lower())
