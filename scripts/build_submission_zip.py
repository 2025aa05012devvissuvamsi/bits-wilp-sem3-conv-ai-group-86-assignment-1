"""Builds the single submission ZIP for Assignment 1 - Phase I (Group 86).

Run from the project root:  python scripts/build_submission_zip.py
Writes submission/Group_86_A1_PhaseI.zip (submission/ is git-ignored).

It stops if something required is missing (for example the Stream link is still
the placeholder) and prints what to fix. Use --allow-missing-link to build a
test ZIP before the video is uploaded.
"""
import argparse
import os
import sys
import zipfile
from datetime import datetime

ZIP_NAME = "Group_86_A1_PhaseI"
REPO_URL = "https://github.com/2025aa05012devvissuvamsi/bits-wilp-sem3-conv-ai-group-86-assignment-1"
REPORT_PDF = "report/Group_86_A1_PhaseI_Report.pdf"
REPORT_DOCX = "report/Group_86_A1_PhaseI_Report.docx"
SCREENSHOTS_DOC = "Screenshots_Prayogashaala_Group_86.docx"

# (path in the project, path inside the ZIP)
FILES = [
    (REPORT_PDF, "report/Group_86_A1_PhaseI_Report.pdf"),
    ("README.md", "README.md"),
    ("requirements.txt", "requirements.txt"),
    (".env.example", ".env.example"),
    ("pytest.ini", "pytest.ini"),
    ("app.py", "app.py"),
    ("CONTRIBUTIONS.md", "CONTRIBUTIONS.md"),
    ("STREAM_LINK.txt", "STREAM_LINK.txt"),
    ("86_Contribution.xlsx", "86_Contribution.xlsx"),
    (SCREENSHOTS_DOC, "evidence/screenshots/" + SCREENSHOTS_DOC),
]
FOLDERS = ["src", "tests", "scripts", "data", "evidence", "docs"]

# never packaged: runtime files, secrets, local-only material
SKIP_DIRS = {"__pycache__", ".pytest_cache", "video_scripts"}
SKIP_EXT = {".pyc", ".db", ".bak"}
SKIP_NAMES = {".env"}

PLACEHOLDER = "Paste the Microsoft Stream video link"


def stream_link():
    with open("STREAM_LINK.txt", encoding="utf-8") as f:
        text = f.read().strip()
    return "" if (not text or PLACEHOLDER in text) else text


def check(allow_missing_link):
    problems, warnings = [], []
    for path, _ in FILES:
        if not os.path.isfile(path):
            problems.append(f"missing file: {path}")
    for folder in FOLDERS:
        if not os.path.isdir(folder):
            problems.append(f"missing folder: {folder}/")
    if not os.path.isdir("evidence/transcripts"):
        problems.append("evidence/transcripts/ missing: run python scripts/run_scenarios.py")
    if not stream_link():
        msg = "STREAM_LINK.txt still has the placeholder: paste the Microsoft Stream link"
        (warnings if allow_missing_link else problems).append(msg)
    if os.path.isfile(REPORT_PDF) and os.path.isfile(REPORT_DOCX):
        if os.path.getmtime(REPORT_DOCX) > os.path.getmtime(REPORT_PDF):
            warnings.append("the report .docx is newer than the PDF: export the PDF again from Word")
    if os.path.isfile("CONTRIBUTIONS.md"):
        with open("CONTRIBUTIONS.md", encoding="utf-8") as f:
            if "[mm:ss-mm:ss]" in f.read():
                warnings.append("CONTRIBUTIONS.md still has [mm:ss-mm:ss] video timestamps")
    return problems, warnings


def skip(name):
    return name in SKIP_NAMES or os.path.splitext(name)[1] in SKIP_EXT


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--allow-missing-link", action="store_true",
                        help="build even if STREAM_LINK.txt is still the placeholder")
    args = parser.parse_args()

    problems, warnings = check(args.allow_missing_link)
    for w in warnings:
        print("WARNING:", w)
    if problems:
        print("\nNot built. Fix these first:")
        for p in problems:
            print("  -", p)
        sys.exit(1)

    os.makedirs("submission", exist_ok=True)
    out = os.path.join("submission", ZIP_NAME + ".zip")
    link = stream_link() or "[not added yet]"
    info = (f"Group 86 - Assignment 1 Phase I - P29 Personal Budgeting Conversation Coach\n"
            f"GitHub repository: {REPO_URL}\n"
            f"Repository tag: assignment-1\n"
            f"Microsoft Stream video: {link}\n"
            f"Report: report/Group_86_A1_PhaseI_Report.pdf\n"
            f"Packaged: {datetime.now():%Y-%m-%d %H:%M}\n")

    count = 0
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(f"{ZIP_NAME}/SUBMISSION_INFO.txt", info)
        for path, arc in FILES:
            z.write(path, f"{ZIP_NAME}/{arc}")
            count += 1
        for folder in FOLDERS:
            for root, dirs, files in os.walk(folder):
                dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
                for name in sorted(files):
                    if skip(name):
                        continue
                    path = os.path.join(root, name)
                    z.write(path, f"{ZIP_NAME}/{path.replace(os.sep, '/')}")
                    count += 1

    size_mb = os.path.getsize(out) / 1_000_000
    print(f"\nBuilt {out}: {count + 1} files, {size_mb:.1f} MB")
    print(info)


if __name__ == "__main__":
    main()
