"""Susun sampul, bagian awal, isi, dan daftar isi dari naskah Pandoc."""

import subprocess

import pymupdf
from docx import Document
from docx.enum.text import WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

from .project import local_file, office


def field(p, instruction):
    node = OxmlElement("w:fldSimple")
    node.set(qn("w:instr"), instruction)
    p._p.append(node)


def number(section, fmt):
    node = OxmlElement("w:pgNumType")
    node.set(qn("w:fmt"), fmt)
    node.set(qn("w:start"), "1")
    section._sectPr.insert_element_before(node, "w:cols", "w:docGrid")
    section.footer.is_linked_to_previous = False
    p = section.footer.paragraphs[0]
    p.alignment = 1
    field(p, "PAGE")


def render(path):
    exe = office()
    if not exe:
        raise ValueError("Pasang LibreOffice untuk PDF. Gunakan proposal atau skripsi untuk DOCX saja.")
    profile = (path.parent / "lo").as_uri()
    subprocess.run(
        [
            exe,
            "-env:UserInstallation=" + profile,
            "--headless",
            "--convert-to",
            "pdf",
            "--outdir",
            path.parent,
            path,
        ],
        check=True,
        timeout=150,
    )
    if not path.with_suffix(".pdf").exists():
        raise ValueError("LibreOffice tidak menghasilkan PDF.")


def build(path, stage, cfg, fmt, pdf):
    doc = Document(path)
    text = doc.paragraphs
    chapters = [p for p in text if p.style.name == "Heading 1" and p.text.startswith("BAB ")]
    if not chapters:
        raise ValueError("Awali judul bab dengan BAB dan nomor Romawi.")
    first = chapters[0]
    section = doc.sections[0]
    w, h = (21, 29.7) if fmt["kertas"] == "A4" else (21.59, 27.94)
    section.page_width, section.page_height = Cm(w), Cm(h)
    section.left_margin, section.right_margin = Cm(fmt["kiri"]), Cm(fmt["kanan"])
    section.top_margin, section.bottom_margin = Cm(fmt["atas"]), Cm(fmt["bawah"])
    width = w - fmt["kiri"] - fmt["kanan"]
    for key in (
        "Normal",
        "Body Text",
        "First Paragraph",
        "Heading 1",
        "Heading 2",
        "Heading 3",
        "Caption",
        "Bibliography",
        "Footer",
    ):
        if key not in doc.styles:
            continue
        style = doc.styles[key]
        style.font.name = fmt["font"]
        fonts = style.element.get_or_add_rPr().rFonts
        for attr in ("asciiTheme", "hAnsiTheme"):
            fonts.attrib.pop(qn("w:" + attr), None)
        style.font.size = Pt(fmt["ukuran"])
        style.font.color.rgb = RGBColor(0, 0, 0)
        pf = style.paragraph_format
        pf.line_spacing = fmt["spasi"]
        if key in ("Normal", "Body Text", "First Paragraph"):
            pf.space_after = Pt(0)
            pf.alignment = 3
        if key.startswith("Heading"):
            style.font.bold = True
            pf.keep_with_next = True
            if key == "Heading 1":
                pf.alignment = 1
                pf.space_before = Pt(0)
    for shape in doc.inline_shapes:
        if shape.width > Cm(width):
            shape.height = int(shape.height * Cm(width) / shape.width)
            shape.width = Cm(width)
    for p in text:
        if p.style.name == "Heading 1" and p._p is not text[0]._p and p._p is not first._p:
            p.paragraph_format.page_break_before = True
        if p.style.name in ("First Paragraph", "Body Text") and not p._p.xpath(".//w:drawing"):
            p.paragraph_format.first_line_indent = Cm(1.25)
    for table in doc.tables:
        if table.rows:
            table.rows[0]._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))

    anchor = text[0]

    def center(value, space=0):
        p = anchor.insert_paragraph_before(style="Normal")
        p.alignment = 1
        p.paragraph_format.space_before = Pt(space)
        p.add_run(str(value)).bold = True
        return p

    center(stage.upper(), 12)
    center(cfg["judul"], 22)
    if cfg["logo"]:
        center("", 24).add_run().add_picture(str(local_file(cfg["logo"])), width=Cm(3.5))
    center(cfg["nama"], 36)
    center(cfg["nim"])
    if cfg["pembimbing"]:
        center("Pembimbing", 18)
        for name in cfg["pembimbing"]:
            center(name)
    center(cfg["prodi"], 54)
    for key in ("fakultas", "universitas", "kota", "tahun"):
        center(cfg[key])

    # Pindahkan pemisah bagian ke depan teks yang sudah dibuat Pandoc.
    def split_before(p):
        section = doc.add_section()
        p._p.addprevious(doc.paragraphs[-1]._p)
        return section

    number(split_before(anchor), "lowerRoman")
    heading = first.insert_paragraph_before("DAFTAR ISI", style="Normal")
    heading.alignment = 1
    heading.runs[0].bold = True
    heading.paragraph_format.page_break_before = anchor._p is not first._p
    heading.paragraph_format.space_after = Pt(16)
    number(split_before(first), "decimal")
    split = first._p.getprevious()
    if not pdf:
        p = doc.add_paragraph()
        split.addprevious(p._p)
        field(p, 'TOC \\o "1-3" \\h \\z \\u')
        update = OxmlElement("w:updateFields")
        update.set(qn("w:val"), "true")
        doc.settings.element.append(update)
        doc.save(path)
        print("Di Word, perbarui daftar isi dengan Ctrl+A lalu F9.")
        return

    # Nomor aktual berasal dari penanda halaman PDF yang dihasilkan LibreOffice.
    entries = []
    for p in text:
        if p.style.name not in ("Heading 1", "Heading 2", "Heading 3"):
            continue
        line = doc.add_paragraph(style="Normal")
        split.addprevious(line._p)
        line.alignment = 0
        line.paragraph_format.left_indent = Cm((int(p.style.name[-1]) - 1) * 0.55)
        line.paragraph_format.tab_stops.add_tab_stop(
            Cm(width - 0.05), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS
        )
        line.add_run(p.text + "\t")
        entries.append((p, line.add_run("0")))
    for _ in range(4):
        doc.save(path)
        path.with_suffix(".pdf").unlink(missing_ok=True)
        render(path)
        with pymupdf.open(path.with_suffix(".pdf")) as result:
            outline = [r for r in result.get_toc() if r[0] <= 3]
            if len(outline) != len(entries):
                raise ValueError("Periksa judul di naskah dan penanda PDF. Jumlah entri berbeda.")
            start = next(r[2] for r, (p, _) in zip(outline, entries) if p._p is first._p)
            if start < 3:
                raise ValueError("Bagian awal tidak lengkap.")
            changed = False
            for (_, _, index), (_, run) in zip(outline, entries):
                label = result[index - 1].get_text(sort=True).strip().split()[-1]
                if index >= start and label != str(index - start + 1):
                    raise ValueError("Nomor di kaki halaman tidak sesuai daftar isi.")
                if not label or index < 2:
                    raise ValueError("Nomor halaman daftar isi tidak tersedia.")
                if run.text != label:
                    run.text = label
                    changed = True
            if not changed:
                print(f"PDF terverifikasi: {len(result)} halaman, {len(entries)} entri daftar isi.")
                return
    raise ValueError("Nomor halaman belum stabil. Periksa panjang judul.")
