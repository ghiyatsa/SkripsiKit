"""Periksa isi indeks Git sebelum commit, termasuk berkas yang dipaksa masuk."""

import re
import subprocess
import sys
from pathlib import PurePosixPath

ROOTS = {
    "AGENTS.md",
    "CLAUDE.md",
    "GEMINI.md",
    "README.md",
    "LICENSE",
    "Makefile",
    ".gitignore",
    ".gitattributes",
    "kit.py",
    "requirements.txt",
}
FOLDERS = {"tools", "templates", "tests", "docs", ".github", ".githooks", "styles"}
TYPES = {".py", ".md", ".yaml", ".yml", ".bib", ".csl"}
PRIVATE = re.compile(
    r"(?i)(?:[\w.+-]+@[\w.-]+\.[a-z]{2,}|\b(?:\d[ -]?){9,18}\b|"
    r"(?:[A-Z]:[\\/]+Users[\\/]|/(?:home|Users)/)[^/\\\s]+|"
    r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|"
    r"(?:gh[pousr]_|github_pat_|sk-)[A-Za-z0-9_-]{20,})"
)


def allowed(name, data):
    path = PurePosixPath(name)
    if (
        name not in ROOTS
        and name != ".githooks/pre-commit"
        and (path.parts[0] not in FOLDERS or path.suffix not in TYPES)
    ):
        return False
    if b"\x00" in data:
        return False
    # Identitas penyusun CSL berasal dari kredit gaya pustaka pihak ketiga.
    text = data.decode("utf-8")
    if name == "styles/apa.csl":
        text = re.sub(r"<email>[^<]+</email>|<uri>https://orcid.org/[0-9-]+</uri>", "", text)
    return not PRIVATE.search(text)


if __name__ == "__main__":

    def git(*args):
        return subprocess.check_output(["git", *args])

    files = (
        git("ls-files", "-z")
        if "--all" in sys.argv
        else git("diff", "--cached", "--name-only", "--diff-filter=ACMRT", "-z")
    )
    rejected = 0
    for raw in files.split(b"\0"):
        if raw:
            name = raw.decode("utf-8")
            if not allowed(name, git("show", ":" + name)):
                rejected += 1
                print("Periksa berkas lokal atau data sensitif:", name)
    sys.exit(1 if rejected else 0)
