"""Bandingkan posisi lembar pada dua cetakan satu sisi."""

import base64
import hashlib
import shutil
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory

import pymupdf

from .project import LOCAL, OUT

ARCHIVE = LOCAL / "arsip"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def confirm(path):
    if not path.is_file():
        raise ValueError("Pilih PDF lengkap yang benar-benar dicetak.")
    with pymupdf.open(path) as doc:
        stage = (
            doc[0].get_text().strip().splitlines()[0].strip().lower()
            if len(doc) and doc[0].get_text().strip()
            else ""
        )
        if not doc.is_pdf or stage not in ("proposal", "skripsi"):
            raise ValueError("Gunakan PDF lengkap hasil SkripsiKit.")
        required = ["BAB I ", "BAB II ", "BAB III "]
        if stage == "skripsi":
            required += ["BAB IV ", "BAB V "]
        headings = [t for level, t, _ in doc.get_toc() if level == 1]
        if not all(any(t.startswith(prefix) for t in headings) for prefix in required):
            raise ValueError("Bab tidak lengkap. Pilih PDF asli, bukan potongan halaman.")
    folder = ARCHIVE / stage
    folder.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=folder) as tmp:
        dest = Path(tmp) / "acuan.pdf"
        shutil.copyfile(path, dest)
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
        dest.replace(folder / f"{stamp}-{digest(dest)}.pdf")
    print("Acuan tersimpan untuk", stage)


def preview(page):
    data = base64.b64encode(page.get_pixmap().tobytes("png")).decode()
    return f'<img alt="Halaman PDF {page.number + 1}" src="data:image/png;base64,{data}">'


def compare(old, new, output):
    report = [
        '<!doctype html><html lang="id"><meta charset="utf-8"><title>Perbandingan cetak</title>',
        "<style>body{font:16px system-ui;background:#f0f5f4;margin:4%}img{width:48%;margin:1%}</style>",
        "<h1>Perubahan per halaman PDF</h1><p>Urutan gambar mengikuti versi lama lalu versi baru.</p>",
    ]
    changed = []
    with pymupdf.open(old) as a, pymupdf.open(new) as b:
        for i in range(max(len(a), len(b))):
            if (
                i < min(len(a), len(b))
                and a[i].get_pixmap(dpi=144).digest == b[i].get_pixmap(dpi=144).digest
            ):
                continue
            message = (
                "diganti"
                if i < min(len(a), len(b))
                else ("baru" if i < len(b) else "lepaskan dari cetakan lama")
            )
            report.append(f"<h2>PDF {i + 1} · {message}</h2>")
            if i < len(a):
                report.append(preview(a[i]))
            if i < len(b):
                report.append(preview(b[i]))
                changed.append(i)
        output.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=output.parent) as tmp:
            path = Path(tmp) / "paket.pdf"
            if changed:
                b.select(changed)
                b.save(path, garbage=4, deflate=True)
                with pymupdf.open(path) as check:
                    if len(check) != len(changed) or any(
                        x.get_pixmap().digest != y.get_pixmap().digest for x, y in zip(check, b)
                    ):
                        raise ValueError("Hasil cetak ulang tidak cocok.")
                path.replace(output)
            else:
                output.unlink(missing_ok=True)
    output.with_suffix(".html").write_text("\n".join(report) + "</html>", encoding="utf-8")
    return [i + 1 for i in changed]


def print_task(args, stage):
    if args.cmd == "konfirmasi-cetak":
        return confirm(args.file)
    baseline = max((ARCHIVE / stage).glob("*.pdf"), default=None)
    if not baseline or not baseline.name.endswith(digest(baseline) + ".pdf"):
        raise ValueError("Acuan tidak ada atau berubah. Konfirmasikan PDF asli yang dicetak.")
    current = OUT / (stage + ".pdf")
    if not current.exists():
        raise ValueError("Bangun PDF terbaru dahulu.")
    pages = compare(baseline, current, OUT / "cetak-ulang.pdf")
    print("Indeks PDF baru:", pages, "• Periksa lokal/hasil/cetak-ulang.html sebelum mencetak.")
