"""Tests for snoozey-docs/scripts/present.py."""
import contextlib, importlib.util, io, shutil, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("present", ROOT / "snoozey-docs/scripts/present.py")
pr = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(pr)

DECK = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Springfield search report</title>
<link rel="stylesheet" href="deck.css">
</head>
<body class="deck">
<section class="slide cover-slide"><h1>Riverside Plumbing Co is easy to miss</h1></section>
<section class="slide">
  <h2>Three findings</h2>
  <div class="card"><h3>Maps</h3><p><b data-count>1,240</b> searches</p></div>
  <ul><li>One</li><li>Two</li></ul>
  <img src="grid/plumber.svg" alt="Grid">
</section>
</body>
</html>
"""


class Present(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.deck = self.tmp / "report.html"
        self.deck.write_text(DECK, encoding="utf-8")

    def run_main(self, args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = pr.main(args)
        return code, out.getvalue(), err.getvalue()

    def test_default_output(self):
        code, out, _ = self.run_main([str(self.deck)])
        self.assertEqual(code, 0)
        target = self.tmp / "report-interactive.html"
        self.assertEqual(out.strip(), str(target))
        html = target.read_text()
        self.assertIn('<html lang="en" class="deck">', html)
        self.assertIn('href="deck.css"', html)
        self.assertIn('src="grid/plumber.svg"', html)
        self.assertLess(html.index("<style data-presenter>"), html.index("</head>"))
        self.assertLess(html.index("<script data-presenter>"), html.index("</body>"))
        for feature in ("ArrowRight", "PageDown", "touchstart", "requestFullscreen", "replaceState",
                        "prefers-reduced-motion", "data-count", "--d-w", "60"):
            self.assertIn(feature, html)
        self.assertNotIn("https://", html)
        self.assertEqual(html.count('class="slide'), 2)

    def test_other_folder_rewrites_paths(self):
        out = self.tmp / "present" / "talk.html"
        code, _, _ = self.run_main([str(self.deck), str(out)])
        self.assertEqual(code, 0)
        html = out.read_text()
        self.assertIn('href="../deck.css"', html)
        self.assertIn('src="../grid/plumber.svg"', html)

    def test_existing_html_class_kept(self):
        self.assertIn('class="dark deck"', pr.add_deck_class('<html class="dark"><body></body></html>'))
        self.assertEqual(pr.add_deck_class('<html class="deck">'), '<html class="deck">')

    def test_no_slides_fails(self):
        plain = self.tmp / "notes.html"
        plain.write_text("<html><body class='doc'><p>Hi</p></body></html>")
        code, _, err = self.run_main([str(plain)])
        self.assertNotEqual(code, 0)
        self.assertIn("no <section", err)

    def test_refuses_presenter_file_and_missing_file(self):
        self.run_main([str(self.deck)])
        code, _, _ = self.run_main([str(self.tmp / "report-interactive.html"), str(self.tmp / "again.html")])
        self.assertNotEqual(code, 0)
        code, _, _ = self.run_main([str(self.tmp / "missing.html")])
        self.assertNotEqual(code, 0)


if __name__ == "__main__":
    unittest.main()
