"""Antarmuka SkripsiKit. Jalankan dengan Python 3.10 atau lebih baru."""

import argparse
import os
import shutil
import subprocess
import sys
import venv
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PY = ROOT / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


def main():
    os.chdir(ROOT)
    parser = argparse.ArgumentParser(description="SkripsiKit • naskah dan identitas tetap di lokal/")
    cmds = parser.add_subparsers(dest="cmd", required=True)
    for name in ("setup", "doctor", "diagram", "cetak-ulang", "test"):
        cmds.add_parser(name)
    cmds.add_parser("init").add_argument("--defaults", action="store_true")
    for name in ("check", "proposal", "skripsi", "pdf"):
        cmds.add_parser(name).add_argument("--strict", action="store_true")
    cmds.add_parser("konfirmasi-cetak").add_argument("--file", type=Path, required=True)
    args = parser.parse_args()
    if args.cmd == "setup":
        if not PY.exists():
            venv.create(ROOT / ".venv", with_pip=True)
        subprocess.run([PY, "-m", "pip", "install", "-r", "requirements.txt"], check=True)
        if (ROOT / ".git").is_dir() and shutil.which("git"):
            hook = subprocess.run(
                ["git", "config", "--get", "core.hooksPath"], capture_output=True, check=False
            )
            if hook.returncode == 1:
                subprocess.run(["git", "config", "--local", "core.hooksPath", ".githooks"], check=True)
            elif hook.stdout.strip() != b".githooks":
                print("Hook Git yang sudah ada dipertahankan. Periksa privasi secara manual.")
        print("Lanjutkan dengan python kit.py doctor dan python kit.py init")
        return
    if not PY.exists():
        raise SystemExit("Jalankan python kit.py setup dahulu.")
    if Path(sys.prefix).resolve() != (ROOT / ".venv").resolve():
        raise SystemExit(subprocess.call([PY, "kit.py", *sys.argv[1:]]))
    if args.cmd == "test":
        raise SystemExit(subprocess.call([PY, "-m", "unittest", "discover", "-s", "tests", "-v"]))
    from tools.project import run

    run(args)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, TypeError, subprocess.SubprocessError) as exc:
        raise SystemExit(f"Gagal: {exc}") from exc
