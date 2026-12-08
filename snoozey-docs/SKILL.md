---
name: snoozey-docs
description: Give every document, plan, report and deck you make the snoozey look (dawn gradient, cream and ink, Inter Tight, the butter-z wordmark) as HTML first, with flowcharts and plain language, and print the PDF only when you say so. Use for any proposal, plan, field list, report, recap, one-pager or slide deck going to a client or shown on a call; any call, interview or meeting prep; any HTML page, PDF or visual made for you, including pictures shown in chat; and when you say "make it snoozey", "make a PDF", "make a deck", "presentation", "one-pager", "prep" or "convert to PDF". Not for work that carries someone else's brand.
---

# snoozey docs and decks

Every document or deck you send or present looks like snoozeyai.com and is easy to read on the first pass.

## When it applies

Every prep, HTML page and PDF gets the snoozey look, with no reminder needed.

- **Yes:** client documents and decks; call, interview and meeting preps; plans, reports and explainers made for you; any HTML page or PDF you will open; charts and pictures shown to you in chat; artifacts published for you.
- **No:** anything carrying someone else's brand. That means client websites and their samples, white-labelled templates, other agencies' deliverables, client-branded social editions and their carousels (those use the brand's own look), and job application files that follow a listing's format.
- **When unsure,** use the snoozey look and say so in one line.
- **Chat pictures** (an HTML string passed to a preview tool, not a file) can't load local files. Inline the colour tokens below and the wordmark markup in a `<style>` block, set `font-family: 'Inter Tight', system-ui, sans-serif`, and keep the standing rules. Everything else uses the template and the check.

## The workflow

1. **Start from the template.** Don't hand-write a new stylesheet.
   ```sh
   python3 <skill>/scripts/docs.py new doc  --out "<folder>" --title "Title" --client "Client"
   python3 <skill>/scripts/docs.py new deck --out "<folder>" --title "Title" --client "Client"
   ```
   It copies `brand.css` and the fonts next to the HTML, so the folder works offline and prints the same everywhere. To restyle an existing HTML file, link `brand.css`, set `<body class="doc">` or `class="deck"`, run `docs.py assets "<folder>"`, and rebuild the markup with the parts below.
2. **Write the content** (rules below), then run the check:
   ```sh
   python3 <skill>/scripts/docs.py check "<file>.html"
   ```
   Fix every FIX line. Read the NOTE lines and act on the ones that apply. The check writes a preview PNG to the temp folder and prints its path. Look at that one image, not page-by-page screenshots.
   For a deck, the check also refreshes `<deck>-interactive.html` beside it: the version you present from, one slide at a time with Next and Back, arrow keys or swipe, F for full screen, with headings, cards, flow steps and list items animating in. `docs.py present "<deck>.html"` refreshes it on its own. Always edit the deck itself, never the interactive file, and rerun the check after every edit so the two match.
3. **Show the HTML.** Open `<file>.html` in the browser (`open` on macOS, `xdg-open` on Linux). For a deck, open the interactive version too. Review and ask for edits in chat. Edit the HTML and refresh the page.
4. **Stay in HTML until you say to convert.** Words like "convert", "make the PDF", "export" or "send-ready" count. Then:
   ```sh
   python3 <skill>/scripts/docs.py pdf "<file>.html"
   ```
   For a deck, print from the deck itself, not the interactive file.
   Open the PDF and give the page count. Never print a PDF earlier "just in case", and never send or upload one without your say-so.

**Where files go:** wherever you keep deliverables, in a folder named for the project and date (for example `outputs/<project>/<YYYY-MM-DD what>/`). A copy of the HTML goes in the engagement's own folder when one exists.

## Make it easy to understand

The reader opens this alone, often on a phone or between meetings.

- Use short sentences, one idea per sentence and common words. The check flags sentences over 25 words.
- Start with the answer. The first lines say what this is and what the reader gets or has to decide.
- Put a "what this means" line (`.means`) under a heading when the section isn't obvious.
- Explain any technical term the reader may not know the first time you use it, in five words or fewer. Leave out terms nobody asked about.
- Use a table only to compare things. Use a list for steps and short points.
- Put the reader's own words in. If the client named their stages or products, use those names.
- Size: a client reading document aims for one page (two at most), with the detail moved into a talk track for you. A reference spec the client will use on calls (field lists, checklists) can run longer, but it opens with a one-page summary and a flowchart. A deck you present live is 6 to 8 slides, 3 to 5 minutes, one idea per slide.

## Use flowcharts

Draw a flowchart whenever something is a process, a handoff, or a choice with outcomes. That covers how a lead moves, what happens after signing, how two systems talk, and the timeline of a project. Use the `.flow` part, which is HTML, prints cleanly and is easy to edit:

```html
<div class="flow">                                  <!-- add class "down" for top to bottom -->
  <div class="step"><b>Lead comes in</b><span>Website or referral</span></div>
  <div class="step key"><b>Qualifying call</b><span>The step that matters most</span></div>
  <div class="fork">
    <p class="fork-label">Qualified</p><div class="step"><b>Send to proposal</b></div>
    <p class="fork-label">Not yet</p><div class="step"><b>Follow up in 72 hours</b></div>
  </div>
  <div class="step end"><b>Job booked</b><span>Details back to the CRM</span></div>
</div>
```

- Keep it to 3 to 6 steps per row. Split a longer process into two flows, or use `.flow.down`.
- Use one `.key` step at most, and one `.end` step for the outcome.
- Step titles are 2 to 5 words, verb first where possible.
- No numbers on the steps. The arrows show the order.
- For a two-way link between systems, draw two flows ("what goes in" and "what comes back") rather than one tangled picture.

## The snoozey look

The tokens come from the brand folder (`brand.json`) and live in `assets/brand.css`:

- **Colours:**
  - cream `#f5f2f6` (2 `#ece7f0`, 3 `#e1dbe8`)
  - ink `#1b1830`
  - mist `#615c75` for muted text
  - dawn violet `#7d6bea`, lilac `#bcaef7`, butter `#ffd27d`, rose `#f76b8a`
  - the dawn gradient: `#ab9ef3` to `#f0a8cf` to `#ffbf86`
- **Fonts:** Inter Tight (400, 500, 600, 800), served locally under the SIL Open Font License. Headings use 600 with tight tracking. Geist Mono is only for real code and field names, inside `<code>`.
- **Wordmark:** `<span class="wordmark">snoo<span class="z">z</span>ey</span>`. Use it on the cover and in the footer.
- **Parts:**
  - `.cover`: the gradient band at the top of a doc
  - `.cover-slide`: the gradient band on a deck's first slide
  - `.card`: paper panel
  - `.grid-2` and `.grid-3`: card grids
  - `.panel-ink`: dark panel with a highlighted heading, for the one thing the reader must not miss
  - `.callout`: accent edge
  - `.table`
  - `.flow`
  - `.foot`
  - `.slide.dark`: an ink slide for the closing ask
- **Footer:** the wordmark plus "snoozey · snoozeyai.com".
- **Deck sizes and spacing** live in one shared block in `brand.css` (between `deck tokens: start` and `end`): titles 40px, body 20px, cover 68px. Narrower than a slide, decks stack as cards; the interactive version always shows the full slide. `snoozey-seo`'s client deck uses this same deck.

## Standing rules (the check enforces most of them)

- No chip, pill, tag, kicker or badge elements. No small mono labels. Put the label in the heading.
- No decorative 01/02/03 numbering on cards, rows or steps.
- No shades, scrims, glows or blurs behind text. Text sits straight on the gradient or the panel.
- No em dashes in the copy.
- Nothing loads from the internet. Fonts and images stay local.
- Real facts only. Never invent figures, clients or results. Name clients only as far as you are allowed to.
- Run client copy through a plain-language pass (a humanizer or polish step) before it goes out.
