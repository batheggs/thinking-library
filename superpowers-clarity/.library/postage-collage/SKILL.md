---
name: postage-collage
description: Design original postage-stamp series and editorial collage pages in HTML/CSS. Uses ten stamp families, CSS perforations, paper grain, treated, user-authorized imagery, postmarks, typography and click-to-inspect zoom. Includes a shared CSS/JS kit, family templates, image processing and screenshot checks. Use for postage stamps, stamp sheets, vintage or philatelic posters, perforated cards, stamp moodboards, or 邮票拼贴. On Windows read references/windows-local.md and use scripts/new_windows.py for scaffolding.
---

# Postage collage

[Open the offline layout study](examples/the-long-post/index.html) · [Windows / 中文](references/windows-local.md) · [Upstream MIT license](LICENSE)

**Shared edition.** The original ten layouts, print effects, image recipes and zoom controls remain. Photos, preview JPGs and remote font loading are omitted. Diagonal hatching marks empty slots. This proof needs cleared photographs, updated credits and a final review before delivery.

| path | what |
|---|---|
| `assets/stamp.css` | The system: tokens, colour-field board, stamp/paper/face, perforation mask, grain, speckle, icon sizing, collage extras (tape, postmarks), zoom view, entrance. Plus the ten `.f-<family>` blocks |
| `assets/stamp.js` | Icon sprite + postmark (text from `window.POSTMARK`), seeded barcodes and QR blocks, pixel-fragment grids, entrance, zoom view with ←/→/esc. URL: `?z=N` opens stamp N, `?still` skips the entrance |
| `template/shell.html` | Page: fonts, masthead (title, A–J index, PAR AVION, postmark), colophon. Stamps go at `<!-- @STAMPS -->` |
| `template/families/<name>.html` | One tile + stamp per family, filled with working example content |
| `references/families.md` | **Read before designing.** Each family's parts, sizes, the image it needs, its treatment, and the copy rules |
| `scripts/new.sh <dest> [family …]` | Scaffold a page (default: all ten). Copies the runtime and `recipes.json` and initializes local image slots. Warns if the grid will have a gap |
| `scripts/images.py search\|fetch\|prep\|sheet` | Wikimedia Commons search, fetch the sources in `recipes.json`, crop + grain into `assets/`, contact sheet. `uv run` it |
| `scripts/ref-frames.sh <video> <out>` | Unique frames + a labelled contact sheet from a reference reel |
| `scripts/shot.sh <page> [out]` | `desktop.png` (and @2x), `phone.png`, `stamps.png` (every stamp in the zoom view) |
| `scripts/sync.sh` | After editing `assets/stamp.css`/`stamp.js`, copy them into every example |
| `examples/the-long-post/` | Offline study with ten stamp designs, placeholders and [crop recipes](examples/the-long-post/recipes.json) |

## Supply artwork locally

After scaffolding, work in an output folder outside the shared kit.

- **Finished JPGs** go into `<page>/assets/` using a slot key, e.g. `astronomer.jpg`. Run `python -B scripts/link_images.py "<page>"` after adding or removing photos, then refresh. Only local names referenced by `data-photo` are indexed in `stamp-images.js`.
- **Source JPGs** go into `<page>/assets/raw/` using the recipe's `src` key. Run `python -B scripts/images.py prep "<page>" astronomer` for one recipe or omit the key when all source files exist. This applies the original crop and grain treatment and updates the local index. Requires Pillow and NumPy.
- **Online sources** are optional. First confirm permission to access the network and verify the chosen files' terms and attribution. The list in `recipes.json` records upstream references only. Review its entries before running `images.py fetch`, which requests all missing sources. No fetch is needed for local photos.

The proof message clears when all slots are supplied. Check title, credits, `data-alt` descriptions and typefaces before delivery.

## Workflow

1. **References.** If the user hands over a reel: `scripts/ref-frames.sh reel.mp4 /tmp/ref`, then read `sheet.png`.
   Reels loop, so keep the first run of unique frames. Then Read 2–3 frames at full size before designing. Map each reference to a family in `references/families.md`.
   A reference that fits no family: build it as a new `.f-<name>` block in the same grammar and add it to the table.
2. **Concept.** Pick one fictional issuer and series (name, tagline, year) and a theme that links the stamps. Choose 6–12 families and give each
   one subject and one line of copy. **Design originals, don't clone**: borrow the grammar, never the copy, and never a real institution's name.
3. **Plan the imagery.** Use the “image wants” column in `references/families.md` to select cleared artwork. Check the subject and crop for each stamp.
4. **Scaffold**: `scripts/new.sh <dest> museum pixel … `. Order matters. Tiles flow into a 4-column grid (`.wide` = 2 cells),
   and `grid-auto-flow:dense` backfills. Aim for a multiple of 4 cells, counting the masthead (2) and colophon (1).
5. **Write each stamp**: supply the local artwork as above. Review the inline `object-position`, the headline, the denomination, the micro-copy and the facts. Then `window.POSTMARK`, the masthead index and the
   colophon credits. Look up every fact you print (painting date, size, museum coordinates, event date).
6. **QA loop**: `scripts/shot.sh <dest>/index.html`, Read `desktop.png`, then `stamps.png`, then crops of `desktop@2x.png` for anything
   suspicious. Fix and repeat. Nearly every real fix came from the per-stamp view, not from reading code.

## The grammar (what makes these read as stamps)

- **Perforated edge + paper margin**: the face never touches the perforation.
- **Denomination** top corner: a big numeral, a superscript ¢, and a tracked caps line (`U.S. POSTAGE`, `WORLD POST`, `POSTES`).
- **Stacked micro-copy** in 2–4 corners: 3–6 one-word mono caps lines closed with a `—`. This does most of the "designed" work.
- **One human line**: an italic serif aphorism or a bold grotesk slogan.
- **Icon kit**: globe, crosshair, ✦ sparkle, barcode, serial number, coordinates, postmark. Use 2–4 per stamp, never all of them.
- **Treated imagery**: grain, crushed contrast, or a duotone. Never an untouched photo.
- **Flat saturated fields** (red `#cf1020`, green `#0b8043`, black, warm cream). The stamp carries the shadow, the field stays flat.

## System rules

- **Scale-free stamps.** Tiles are `container-type:size`; each `.stamp` is `container-type:inline-size`. `--w` is in the tile's cqw, and
  *everything inside* is in the stamp's cqw. The same DOM renders identically in the collage, on a phone and full-screen. Never use px inside a stamp.
- **DOM**: `figure.stamp(--w,--ar,--rot) > .paper(--r hole radius, --m margin, --pc paper colour) > .face(--fc) > absolute parts`.
  Joined strips = several `.paper`s touching; separate stamps = a 3% gap.
- **Perforation mask** = tiled holes ∪ solid rect inset by **exactly `--r`**. Insetting by `r + margin` (e.g. `content-box`) lets the
  second row of holes show through as a faint dashed line once the margin is over ~1.1 r. `--T ≈ 3.1 r` is the hole pitch.
- A mask kills `box-shadow`, so the shadow is `filter: drop-shadow()` ×2 on the parent `.stamp`.
- **Duotones are CSS, not files**: bw + `multiply` over red = red duotone; bw + `luminosity` over dark green = green duotone; an engraving or
  fresco + `multiply` onto blue = cyanotype (the ground vanishes); a woodcut + `multiply` over a red disc = a sun showing through the sky. So one bw
  file serves every palette, and `images.py` only crops and grains.
- **Speckle mask** (`--speckle`) on big display words for worn print. It clips to the element box, so use `line-height ≥ 1` or descenders vanish.
- Barcodes and QRs come from a seeded RNG (`data-seed`), so they're stable across reloads. `data-vertical` rotates a barcode.

## Image lessons

- Dark oil paintings vanish at stamp size. Add `brightness(1.3+)` inline, and crop to keep the *object* (the globe, the letter), not just the figure.
- Photos that are mostly black sky make dead black rectangles in the condensed and circle families. Those need **high-key** photos (fog, beach, sky).
  Inverting doesn't rescue them, because the panel edge disappears.
- Planet photos have black surrounds, so use `clip-path:circle()`, not `border-radius`.
- Commons: space requests (the script waits 4 s and backs off on 429), store known-good `File:` titles, and use the API's thumbnail at 1800 px.
- Check permissions and attribution per image before publication. Do not infer clearance from a sample name.

## Delivering

Open the page (`open <dest>/index.html`). It runs from `file://` using locally available fonts. Inspect the fallback typography. Tell the user which stamps are weakest,
and mention `?z=N` for linking or screenshotting a single stamp. The layout is a colour-field grid. If they want a loose overlapping pile, drop the tile
backgrounds, give tiles negative margins and larger `--dx/--dy/--rot`, and re-check `desktop.png` for stamps hidden under other stamps.


## Windows local installation note

On Windows, read `references/windows-local.md` before scaffolding or screenshot checks. The adapter uses the same offline slots and local recipes as the shell script.
