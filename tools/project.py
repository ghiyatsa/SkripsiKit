import base64
import os
import re
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

import yaml
from pypandoc import get_pandoc_path

LOCAL = Path("lokal")
OUT = LOCAL / "hasil"
PROFILES = Path("templates/profil")
STAGES = ("proposal", "skripsi")


def read_yaml(path):
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as e:
        raise ValueError(f"YAML tidak valid di {path}: {e}") from e
    if not isinstance(data, dict):
        raise TypeError(f"Harus berupa pasangan kunci dan nilai: {path}")
    return data


def office():
    for app in (
        "soffice",
        "libreoffice",
        "/Applications/LibreOffice.app/Contents/MacOS/soffice",
        os.getenv("PROGRAMFILES", "C:/Program Files") + "/LibreOffice/program/soffice.com",
    ):
        if exe := shutil.which(app):
            return exe
    return None


def init(defaults):
    if LOCAL.exists():
        raise ValueError("lokal/ sudah ada. Edit lokal/config.yaml tanpa menimpa naskah.")
    cfg = read_yaml(Path("templates/config.yaml"))
    if not defaults:
        print("Enter untuk melewati. Identitas dapat diisi sendiri nanti di lokal/config.yaml.")
        for key, label in [
            ("profil", "Profil (umum/unimal-teknik)"),
            ("tahap", "Tahap (proposal/skripsi)"),
            ("judul", "Judul atau topik"),
            ("metode", "Metode penelitian"),
            ("universitas", "Universitas"),
            ("fakultas", "Fakultas"),
            ("prodi", "Program studi"),
            ("nama", "Nama"),
            ("nim", "NIM"),
            ("kota", "Kota"),
            ("tahun", "Tahun"),
            ("tanggal_pengantar", "Tanggal tetap kata pengantar"),
        ]:
            cfg[key] = input(f"{label} [{cfg[key]}] ").strip() or cfg[key]
        cfg["pembimbing"] = [
            s.strip() for s in input("Pembimbing (pisahkan dengan titik koma) ").split(";") if s.strip()
        ]
    settings(cfg)
    with TemporaryDirectory(dir=".") as tmp:
        work = Path(tmp) / "lokal"
        shutil.copytree("templates/proyek", work)
        (work / "config.yaml").write_text(
            yaml.safe_dump(cfg, sort_keys=False, allow_unicode=True), encoding="utf-8"
        )
        for directory in ("assets", "data", "hasil"):
            (work / directory).mkdir()
        work.rename(LOCAL)
    print("Siap. Edit lokal/config.yaml dan lokal/bab1.md. Jalankan python kit.py check.")


def settings(cfg):
    base = read_yaml(Path("templates/config.yaml"))
    if missing := base.keys() - cfg.keys():
        raise ValueError(f"Konfigurasi belum lengkap: {sorted(missing)}")
    if cfg["tahap"] not in STAGES or cfg["profil"] not in [p.stem for p in PROFILES.glob("*.yaml")]:
        raise ValueError("Periksa tahap dan nama profil.")
    if not isinstance(cfg["pembimbing"], list) or not isinstance(cfg["istilah"], dict):
        raise TypeError("Gunakan daftar pembimbing dan pemetaan istilah.")
    fmt = read_yaml(PROFILES / (cfg["profil"] + ".yaml"))
    if not isinstance(cfg["format"], dict) or cfg["format"].keys() - fmt.keys():
        raise ValueError("Kunci format tidak dikenal. Lihat templates/profil.")
    fmt.update(cfg["format"])
    if fmt["kertas"] not in ("A4", "Letter") or not str(fmt["font"]).strip():
        raise ValueError("Pilih A4 atau Letter dan isi nama font.")
    for field in ("atas", "kiri", "bawah", "kanan", "ukuran", "spasi"):
        limit = 28 if field == "ukuran" else 7
        if not isinstance(fmt[field], (int, float)) or not 0 < fmt[field] <= limit:
            raise ValueError(f"Nilai format tidak valid: {field}")
    return fmt


def local_file(value):
    path = (LOCAL / value).resolve()
    if not path.is_relative_to(LOCAL.resolve()) or not path.is_file():
        raise ValueError(f"Berkas harus tersedia di lokal/: {value}")
    return path


def content(name):
    raw = local_file(name + ".md").read_text(encoding="utf-8")
    return re.sub(r"<!--.*?-->", "", raw, flags=re.DOTALL).strip()


def manuscript(cfg, stage, strict):
    parts = []
    if intro := content("pengantar"):
        date = cfg["tanggal_pengantar"]
        if not date:
            raise ValueError("Isi tanggal_pengantar sekali untuk kata pengantar.")
        parts.append(f"# KATA PENGANTAR\n\n{intro}\n\n{cfg['kota']}, {date}\n\n{cfg['nama']}")
    if stage == "skripsi" and (abstract := content("abstrak")):
        parts.append("# ABSTRAK\n\n" + abstract)
    for i in range(1, 4 if stage == "proposal" else 6):
        chapter = content(f"bab{i}")
        if len(re.findall(r"^# .+", chapter, re.MULTILINE)) != 1 or not chapter.startswith("# "):
            raise ValueError(f"bab{i}.md perlu satu judul utama di awal.")
        parts.append(chapter)
    if stage == "proposal" and (schedule := content("jadwal")):
        parts.append("# JADWAL PELAKSANAAN PENELITIAN\n\n" + schedule)
    text = "\n\n".join(parts)
    appendix = content("lampiran")
    if re.search(r"(?<!\w)@[\w]", text + appendix):
        parts.append("# DAFTAR PUSTAKA\n\n::: {#refs}\n:::")
    if appendix:
        parts.append("# LAMPIRAN\n\n" + appendix)
    source = "\n\n".join(parts)
    warnings = []
    if "TODO" in source:
        warnings.append("Masih ada TODO di naskah.")
    example = read_yaml(Path("templates/config.yaml"))
    for key in ("judul", "nama", "nim", "universitas", "fakultas", "prodi", "kota", "tahun", "metode"):
        if not cfg[key] or cfg[key] == example[key]:
            warnings.append("Belum diisi: " + key)
    for term, choice in cfg["istilah"].items():
        if re.search(r"\b" + re.escape(term) + r"\b", source, re.IGNORECASE):
            warnings.append(f"Periksa istilah {term}, gunakan {choice}.")
    for msg in warnings:
        print("Catatan:", msg)
    if warnings and strict:
        raise ValueError("Lengkapi catatan sebelum pemeriksaan akhir.")
    return source


def convert(cfg, source, target):
    # Pandoc dalam sandbox tidak dapat membaca gambar langsung dari disk.
    def embed(match):
        image = local_file(match[2])
        if not image.is_relative_to((LOCAL / "assets").resolve()):
            raise ValueError("Gambar harus berada di lokal/assets/.")
        mime = "png" if image.suffix.lower() == ".png" else "jpeg"
        data = base64.b64encode(image.read_bytes()).decode("ascii")
        return f"{match[1]}data:image/{mime};base64,{data})"

    source = re.sub(
        r"(!\[[^\]\n]*\]\()(assets/[^()\n]+\.(?:png|jpe?g))\)", embed, source, flags=re.IGNORECASE
    )
    csl = Path("styles/apa.csl").resolve() if cfg["sitasi"] == "apa" else local_file(cfg["sitasi"])
    args = [
        get_pandoc_path(),
        "--sandbox",
        "--from=markdown-yaml_metadata_block-raw_html-raw_tex-raw_attribute",
        "--to=docx",
        "--citeproc",
        "--bibliography=references.bib",
        "--csl",
        str(csl),
        "--metadata=lang:id-ID",
        "--fail-if-warnings",
        "-o",
        str(target.resolve()),
    ]
    subprocess.run(args, input=source.encode("utf-8"), cwd=LOCAL, check=True)


def run(args):
    if args.cmd == "doctor":
        for name, exe in [
            ("Pandoc", get_pandoc_path()),
            ("LibreOffice", office()),
            ("Mermaid (opsional)", shutil.which("mmdc")),
        ]:
            print(name, exe or "belum ditemukan")
        return
    if args.cmd == "init":
        return init(args.defaults)
    if not (LOCAL / "config.yaml").exists():
        raise ValueError("Jalankan python kit.py init dahulu.")
    cfg = read_yaml(LOCAL / "config.yaml")
    fmt = settings(cfg)
    OUT.mkdir(exist_ok=True)
    if args.cmd in ("konfirmasi-cetak", "cetak-ulang"):
        from .printing import print_task

        return print_task(args, cfg["tahap"])
    if args.cmd == "diagram":
        files = list((LOCAL / "assets").glob("*.mmd"))
        if not files or not shutil.which("mmdc"):
            raise ValueError("Perlu lokal/assets/*.mmd dan Mermaid CLI (mmdc).")
        for path in files:
            subprocess.run(
                [shutil.which("mmdc"), "-i", path, "-o", path.with_suffix(".png"), "-s", "3"], check=True
            )
        return
    stage = args.cmd if args.cmd in STAGES else cfg["tahap"]
    source = manuscript(cfg, stage, args.strict)
    if cfg["logo"]:
        local_file(cfg["logo"])
    with TemporaryDirectory(dir=OUT) as tmp:
        path = Path(tmp).resolve() / (stage + ".docx")
        convert(cfg, source, path)
        if args.cmd == "check":
            print("Struktur dan konversi Pandoc lulus untuk", stage)
            return
        from .document import build

        build(path, stage, cfg, fmt, args.cmd == "pdf")
        for file in [path, path.with_suffix(".pdf")]:
            if file.exists():
                file.replace(OUT / file.name)
                print("Tersimpan:", OUT / file.name)
