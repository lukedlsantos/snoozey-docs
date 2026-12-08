# snoozey-docs

A Claude Code skill that makes proposals, plans, reports, one-pagers and slide decks as clean HTML first, in plain language, with flowcharts. It prints the PDF only when you ask.

## Who it is for

Web designers, agencies and freelancers who send client documents and decks and want them consistent, easy to read on a phone, and quick to produce.

## What it does

- Starts every document or deck from a template (`docs.py new doc` or `new deck`), with the stylesheet and fonts copied next to the HTML so it works offline.
- Checks the wording and layout (`docs.py check`): sentences over 25 words, layout rules, page count and a preview image.
- Turns a deck into a presenter version (`docs.py present`): one slide at a time, Next and Back, arrow keys or swipe, full screen, with headings, cards and flow steps animating in.
- Prints a PDF only on request (`docs.py pdf`), so you review in HTML first.
- Teaches plain writing: start with the answer, short sentences, one idea each, explain a term once, use a table only to compare.
- Draws flowcharts in HTML (`.flow`) for processes, handoffs and timelines, so they print cleanly and are easy to edit.

## See it work

What you get when you use it:

- A one-page client document or a 6 to 8 slide deck in the snoozey look: dawn gradient, cream and ink, Inter Tight, the butter-z wordmark.
- `<deck>-interactive.html` beside the deck, the version you present from.
- A PDF that matches the HTML, with its page count reported, after you say to convert.
- A deck and a document template you can restyle by editing one stylesheet.

## Install

Clone the repo and copy the skill folder into Claude Code's skills folder:

```sh
git clone https://github.com/lukedlsantos/snoozey-docs.git
cp -R snoozey-docs/snoozey-docs ~/.claude/skills/
```

To use it in one project only, copy it into `.claude/skills/` inside that project instead. Start a new Claude Code session so the skill is picked up.

## Requirements

- Claude Code.
- Python 3.9 or newer. The scripts use the standard library only.
- Google Chrome or Chromium, for the preview image and the PDF.
- No API keys.

## Works with other skills

- [snoozey-seo](https://github.com/lukedlsantos/snoozey-seo): uses this skill to build its client deck.
- [snoozey-design](https://github.com/lukedlsantos/snoozey-design): uses the same look for its review tool.

This skill works on its own.

## Make it yours

The look is in `assets/brand.css`, written as tokens (colours, fonts, deck sizes). Edit the tokens, swap the fonts in `assets/fonts/` and replace `assets/tile.svg` to restyle every document. Run `docs.py assets <folder>` to refresh an existing folder. A brand-free edition for partner agencies is available on request.

## Tests

One test file covers the presenter version: default output, path rewriting, kept classes and the error cases.

```sh
python3 -m unittest discover -s tests -v
```

## More snoozey skills

Website skills:

- [snoozey-design](https://github.com/lukedlsantos/snoozey-design): design, build and check a website
- [snoozey-website-samples](https://github.com/lukedlsantos/snoozey-website-samples): five page styles, your picks, a local review hub
- [snoozey-quiet-minimal](https://github.com/lukedlsantos/snoozey-quiet-minimal): quiet minimal homepages
- [snoozey-showcase-video](https://github.com/lukedlsantos/snoozey-showcase-video): a cinematic video of a finished site
- [snoozey-seo](https://github.com/lukedlsantos/snoozey-seo): SEO and local SEO checks

Other skills:

- [snoozey-reels](https://github.com/lukedlsantos/snoozey-reels)
- [snoozey-carousel](https://github.com/lukedlsantos/snoozey-carousel)
- [snoozey-captions](https://github.com/lukedlsantos/snoozey-captions)
- [snoozey-gtm](https://github.com/lukedlsantos/snoozey-gtm)
- [snoozey-capcut-editor](https://github.com/lukedlsantos/snoozey-capcut-editor)
- [snoozey-reel-copy](https://github.com/lukedlsantos/snoozey-reel-copy)
- [reanimate-snoozey](https://github.com/lukedlsantos/reanimate-snoozey)
- [snoozey-humanizer](https://github.com/lukedlsantos/snoozey-humanizer)

## Licence

MIT, copyright snoozey. Third-party parts keep their own licences; see [NOTICE.md](NOTICE.md).
