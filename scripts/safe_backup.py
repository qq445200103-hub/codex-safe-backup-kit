"""Whitelist-based safe workspace backup & context continuity exporter.

Copies only safe text/code files while skipping secrets, databases, binaries,
and machine-bound credentials. Does not perform any network or git push actions.
"""
import argparse
import re
import shutil
from pathlib import Path

SKIP_DIRS = {
    ".git", "node_modules", ".venv", "__pycache__", ".next", "dist", "build",
    "local-vault", "secrets", ".secrets", "logs", "backups",
}
SKIP_EXTS = {
    ".env", ".pem", ".key", ".p12", ".pfx", ".sqlite", ".sqlite3", ".db",
    ".exe", ".dll", ".zip", ".tar", ".gz", ".mp4", ".mp3", ".pdf", ".docx",
}
REDACT_PATTERNS = [
    (re.compile(r"\bsk-(?:proj-)?[A-Za-z0-9_-]{16,}\b"), "[REDACTED_API_KEY]"),
    (re.compile(r"\bgh[pou]_[A-Za-z0-9]{20,}\b"), "[REDACTED_GH_TOKEN]"),
    (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*?-----END [A-Z ]*PRIVATE KEY-----"), "[REDACTED_PRIVATE_KEY]"),
]

def run_backup(source: Path, target: Path) -> dict:
    copied, skipped = 0, 0
    for path in source.rglob("*"):
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if path.is_dir():
            continue
        if path.name.startswith(".env") and path.name != ".env.example":
            skipped += 1
            continue
        if path.suffix.lower() in SKIP_EXTS or path.stat().st_size > 1024 * 1024:
            skipped += 1
            continue
        rel = path.relative_to(source)
        out = target / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        try:
            text = path.read_text(encoding="utf-8")
            for pat, rep in REDACT_PATTERNS:
                text = pat.sub(rep, text)
            out.write_text(text, encoding="utf-8")
            copied += 1
        except UnicodeDecodeError:
            skipped += 1
    return {"copied": copied, "skipped": skipped}

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Safe whitelist backup for AI coding workspaces")
    parser.add_argument("--source", required=True, type=Path)
    parser.add_argument("--target", required=True, type=Path)
    args = parser.parse_args()
    summary = run_backup(args.source, args.target)
    print(f"Done: copied={summary['copied']}, skipped={summary['skipped']}")
