#!/usr/bin/env python3
"""snoozey docs: start, check and print branded HTML documents and decks.

  docs.py new doc|deck --out FOLDER --title "Title" [--client "Client"] [--name file-name] [--date "12 November 2026"]
  docs.py assets FOLDER            refresh brand.css and fonts in FOLDER from the skill
  docs.py check FILE.html          lint the wording and layout rules, count pages, write preview PNGs
                                   (a deck also gets its interactive version refreshed)
  docs.py present DECK.html        write DECK-interactive.html: one slide at a time, animated, to present from
  docs.py pdf FILE.html [--out X]  print the PDF. Only when you say to convert.

Standard library only. Uses Google Chrome for rendering.
"""
import argparse, datetime, html, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
ASSETS = SKILL / "assets"
TEMPLATES = SKILL / "templates"
def chrome_candidates():
    pf = [os.environ.get(k) for k in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA")]
    return [
        os.environ.get("CHROME_PATH", ""),
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
        "/usr/bin/google-chrome", "/usr/bin/google-chrome-stable", "/usr/bin/chromium", "/usr/bin/chromium-browser",
        "/snap/bin/chromium",
        *[os.path.join(p, "Google", "Chrome", "Application", "chrome.exe") for p in pf if p],
        *[os.path.join(p, "Chromium", "Application", "chrome.exe") for p in pf if p],
        shutil.which("google-chrome") or "", shutil.which("chromium") or "", shutil.which("chrome") or "",
    ]


def chrome():
    for c in chrome_candidates():
        if c and Path(c).exists():
            return c
    sys.exit("Chrome or Chromium not found. Install it, or set CHROME_PATH to its executable.")


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-") or "document"


def copy_assets(folder: Path):
    folder.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ASSETS / "brand.css", folder / "brand.css")
    fonts = folder / "fonts"
    fonts.mkdir(exist_ok=True)
    src = ASSETS / "fonts"
    for f in (src.iterdir() if src.is_dir() else []):
        shutil.copy2(f, fonts / f.name)


def cmd_new(a):
    out = Path(a.out).expanduser()
    name = (a.name or slug(a.title)) + ".html"
    target = out / name
    if target.exists():
        sys.exit(f"{target} already exists. Edit it instead, or pass --name.")
    copy_assets(out)
    today = datetime.date.today()
    date = a.date or f"{today.day} {today.strftime('%B %Y')}"
    text = (TEMPLATES / f"{a.kind}.html").read_text(encoding="utf-8")
    for k, v in {"{{TITLE}}": a.title, "{{CLIENT}}": a.client or "", "{{DATE}}": date}.items():
        text = text.replace(k, html.escape(v))
    target.write_text(text, encoding="utf-8")
    print(target)


def cmd_assets(a):
    copy_assets(Path(a.folder).expanduser())
    print("Refreshed brand.css and fonts in", a.folder)


# ---------------------------------------------------------------- check
BANNED_CLASS = re.compile(r'class="[^"]*\b(chip|pill|tag|kicker|badge|eyebrow)s?\b', re.I)
DECOR_NUM = re.compile(r">\s*0[1-9]\s*<")
GLOW = re.compile(r"(text-shadow|backdrop-filter|filter:\s*blur|box-shadow:[^;\"]*rgba?\([^)]*\)\s*0\s*0)", re.I)
EXTERNAL = re.compile(r'<(?:link|script|img)\b[^>]*(?:href|src)="(https?:)?//', re.I)


def visible_text(src):
    src = re.sub(r"<(style|script)\b.*?</\1>", " ", src, flags=re.S | re.I)
    src = re.sub(r"<code\b.*?</code>", " ", src, flags=re.S | re.I)
    src = re.sub(r"<br\s*/?>|</(p|li|td|th|h[1-6]|div|span|b)>", ". ", src, flags=re.I)
    return html.unescape(re.sub(r"<[^>]+>", " ", src))


def render(html_path: Path, pdf_path: Path):
    subprocess.run([chrome(), "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={pdf_path}", html_path.resolve().as_uri()],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)


def page_count(pdf_path: Path):
    return len(re.findall(rb"/Type\s*/Page[^s]", pdf_path.read_bytes()))


def cmd_check(a):
    path = Path(a.file).expanduser()
    src = path.read_text(encoding="utf-8")
    problems, notes = [], []

    if not re.search(r"<title>[^<{]+</title>", src):
        problems.append("Missing or placeholder <title>.")
    if "{{" in src:
        problems.append("Template placeholders ({{...}}) still in the file.")
    if "brand.css" not in src:
        problems.append("Doesn't load brand.css.")
    for m in EXTERNAL.finditer(src):
        problems.append(f"Loads something from the internet: {m.group(0)[:80]}... Keep fonts and images local.")
    for m in BANNED_CLASS.finditer(src):
        problems.append(f"Chip/tag/pill style element ({m.group(1)}). These read as AI-looking.")
    if DECOR_NUM.search(src):
        problems.append("Decorative 01/02/03 numbering found. House rule: no numbering on cards, rows or steps.")
    if GLOW.search(re.sub(r"<link[^>]*>", "", src)):
        problems.append("Glow, blur or shade style found inline. No shades behind text.")
    for m in re.finditer(r"<img\b(?![^>]*\balt=)[^>]*>", src, re.I):
        problems.append(f"Image without alt text: {m.group(0)[:70]}")

    text = visible_text(src)
    dashes = len(re.findall(r"[—]", text))
    if dashes:
        problems.append(f"{dashes} em dash(es) in the text. Use a full stop, comma or colon.")
    sentences = [s.strip() for s in re.split(r"(?<=[.!?:])\s+", re.sub(r"\s+", " ", text)) if s.strip()]
    long = [s for s in sentences if len(s.split()) > 25]
    if long:
        notes.append(f"{len(long)} sentence(s) over 25 words. Split them:")
        notes += [f"  - {s[:110]}..." for s in long[:6]]
    if "flow" not in src and "<svg" not in src:
        notes.append("No flowchart. If anything here is a process with 3+ steps, draw it with .flow.")

    # Render: page count from a temporary PDF, preview PNG from a screen render.
    tmp = Path(tempfile.mkdtemp(prefix="docs-check-"))
    render(path, tmp / "check.pdf")
    pages = page_count(tmp / "check.pdf")
    deck = 'class="deck"' in src
    preview_dir = Path(tempfile.gettempdir()) / "docs-check-preview"
    preview_dir.mkdir(exist_ok=True)
    png = preview_dir / (path.stem + ".png")
    if deck:
        slides = src.count('class="slide')
        size = f"1328,{max(1, slides) * 744 + 24}"
    else:
        size = f"920,{min(max(pages, 1) * 1150, 9000)}"
    subprocess.run([chrome(), "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--window-size={size}",
                    f"--screenshot={png}", path.resolve().as_uri()],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)
    shutil.rmtree(tmp, ignore_errors=True)

    print(f"{path.name}: {pages} page(s) when printed{' (one per slide)' if deck else ''}.")
    print(f"Preview: {png}")
    if deck and not path.stem.endswith("-interactive"):
        print(f"Interactive: {make_interactive(path)}")
    for p in problems:
        print("FIX  ", p)
    for n in notes:
        print("NOTE ", n)
    if not problems:
        print("No rule breaks found.")
    sys.exit(1 if problems else 0)


def make_interactive(path: Path) -> Path:
    """Write <deck>-interactive.html beside the deck (presenter version, see present.py)."""
    out = path.with_name(f"{path.stem}-interactive.html")
    subprocess.run([sys.executable, "-I", str(Path(__file__).with_name("present.py")), str(path), str(out)],
                   check=True, stdout=subprocess.DEVNULL)
    return out


def cmd_present(a):
    path = Path(a.file).expanduser()
    if path.stem.endswith("-interactive"):
        sys.exit("That's already the interactive version. Run present on the deck itself.")
    if 'class="deck"' not in path.read_text(encoding="utf-8"):
        sys.exit("present is for decks (<body class=\"deck\">).")
    print(make_interactive(path))


def cmd_pdf(a):
    path = Path(a.file).expanduser()
    out = Path(a.out).expanduser() if a.out else path.with_suffix(".pdf")
    render(path, out)
    print(f"{out} ({page_count(out)} pages)")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    n = sub.add_parser("new"); n.add_argument("kind", choices=["doc", "deck"]); n.add_argument("--out", required=True)
    n.add_argument("--title", required=True); n.add_argument("--client"); n.add_argument("--name"); n.add_argument("--date")
    n.set_defaults(fn=cmd_new)
    s = sub.add_parser("assets"); s.add_argument("folder"); s.set_defaults(fn=cmd_assets)
    c = sub.add_parser("check"); c.add_argument("file"); c.set_defaults(fn=cmd_check)
    r = sub.add_parser("present"); r.add_argument("file"); r.set_defaults(fn=cmd_present)
    d = sub.add_parser("pdf"); d.add_argument("file"); d.add_argument("--out"); d.set_defaults(fn=cmd_pdf)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
