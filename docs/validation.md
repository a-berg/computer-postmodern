# Development build and verification

Run on a clean Linux export. Builders regenerate intermediate UFOs. Use an empty directory on a volume with several GB free. The checkout needs the tracked upstream sources, including the original archives. The workflow never installs into the user's font directories.

```sh
set -eu
dest=$(mktemp -d)
git archive HEAD > "$dest/source.tar"
tar -xf "$dest/source.tar" -C "$dest"
cd "$dest"
unset PYTHONPATH PYTHONOPTIMIZE
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-validation.txt
sh scripts/validate.sh > validation.log 2>&1
```

Use Python 3.14.7 and the [pinned packages](../requirements-validation.txt). For a machine with pycairo 1.28.0 packaged by the OS, create the environment with `--system-site-packages` and check its version with `python -c 'import cairo; print(cairo.version)'`. Otherwise install the Cairo development files, pkg-config and a C compiler before compiling pycairo. The preflight rejects unexpected package versions and optimized Python.

The reference build needs TeX Live 2026 with METAFONT, MetaPost, LuaTeX, pdfLaTeX, LuaLaTeX and unicode-math, Potrace 1.16, Cairo 1.18.4, Fontconfig, Poppler command-line utilities, qpdf 12.3.2, Ghostscript 10.06.0, Typst 0.15.0 and Firefox 157.0. Use a standard 1× display scale for the headless screenshot. The bundled ttfautohint binary is platform-specific. See the [rendering trial](../experiments/hint/README.md).

## Long builds and interruptions

For a runner with a short execution window, run individual phases from the same directory in this order.

```sh
set -eu
for phase in roman editorial italic family latin pairs math rendering pilots
do
    sh scripts/validate.sh --only "$phase" > "$phase.log" 2>&1
done
```

Each phase verifies the pinned environment and upstream inputs. Resume at the first phase without a successful exit. Repeat downstream phases after changing inputs. Only the complete sequence qualifies as a clean validation. The rendering phase needs both Latin and math outputs. The pilot phase generates research files separately from the 15 delivery binaries and checks the [multilingual math samples](../experiments/multilingual/README.md) with both engines.

## Pipeline

1. Verify Python requirements, notices and upstream checksums. Rebuild Roman with extended bold, then check its text corpus. To resume after this stage alone, use `sh scripts/validate.sh --after-roman` with that exact build present.
2. Build small caps, figures, true italic, style linking and the Latin extension. Check intermediate and final fonts for interpolation, feature behavior, kerning, contacts, accents and grade invariance. The Latin pair audit is intentionally exhaustive and can take several minutes.
3. Build the math core and run the [engine corpus](../experiments/math-core/README.md) and [mixed review](../experiments/mixed/README.md). Compare embedded names and positions in PDFs.
4. Fit text to the screen grid. Test FreeType grayscale, WOFF2 decompression and 600 dpi PDF rendering. Test browser layout and installation. Check 15 binaries for metadata, license entries, checksums, tables, axes and style selection. Compare normalized text runs in every delivery format with the approved Latin masters. Exercise Greek and Cyrillic separately as pilot builds.

Outputs under build include candidate.json with filenames and hashes, delivery.json with missing codepoints per language, hint/audit.json with ink measurements and hint/firefox.png with the six weight and style combinations. Run scripts/check_candidate.py and scripts/check_delivery.py independently on a populated build for quick checks. Generated hashes identify a build. They do not guarantee identical bytes across toolchains.

## Application checklist

Install **one text set at a time**. The two variable TTFs under hint, the four static faces under hint/G0 and the four under hint/G140 share family and style names. WOFF2 files are for web use. The three math fonts have separate names. The files are for private development tests.

| Environment | Procedure | Evidence required |
| --- | --- | --- |
| Linux | Use scripts/check_install.py with isolated Fontconfig directories. Match Regular, Italic, Bold and Bold Italic and all math names. | Each match resolves to its intended file in the temporary directory. |
| Firefox | Open [the web fixture](../specimens/validation.html) from the built tree. Run scripts/check_browser.py. | Red markers align within every three-row group. Ink rises with grade and width rises with weight. |
| Typst and LuaLaTeX | Follow the mixed review instructions with local fonts. Check the equation, script sizes, accents and style changes. | Preserve line breaks and positions. Record engine versions, warnings and embedded fonts. |
| Windows | Install a single set for the current user, restart Word and use the four styles. Repeat the web fixture in Edge. Remove before replacing the set. | Record OS, app versions, display scale, style selection, clipping and PDF embedding. |
| macOS | Validate one set in Font Book, install for the current user and restart Pages. Repeat the fixture in Safari. Disable that set before changing it. | Record OS and app versions, style selection, clipping, grade controls and PDF embedding. |
| Paper | Print the mixed proofs at 100% in both grades on the same stock. | Record printer, resolution, filled counters, lost hairlines, radicals and delimiter joins. |

## Release gates

Missing agreed letters, unreviewed scripts, changed layout across grades, fallback, clipping, failed regressions, missing notices and unresolved native-platform tests block a release recommendation. Native reader feedback remains outstanding. The current Linux tests cannot certify Windows, macOS or physical print.

The test family names and separate pilot fonts are temporary. Static grades cover applications without axis controls. Numeric math grade selection is experimental. Use the static math files for repeatable proofs. PDF extraction of unencoded math pieces requires separate accessibility review. No test result authorizes tagging or publication.

## Linux development run

The [15 binary hashes](../experiments/validation/candidate.json) matched across a fresh rebuild and the working build after propagating the source modification date through ttfautohint. Both passed [2,304 shaping comparisons](../experiments/validation/delivery.json) across NFC and NFD, four small-cap modes and the available static, variable and web formats. The report lists each missing Greek and Cyrillic character in the combined text fonts. Separate pilots remain outside this set.

[Firefox 157 screenshot](../experiments/validation/firefox.png) shows Regular through Bold above Italic through Bold Italic. At 28 CSS pixels the six right-edge positions were 704, 757, 809, 702, 758 and 814 pixels. Within each group the three grade settings 0, 140 and 175 had identical positions and increasing ink. Fontconfig selected the expected files for all 21 queries. See [the print trial](../experiments/hint/README.md) for the corresponding PDF checks.

## Local packaging rehearsal

After validation, compare build/candidate.json with [the pinned review manifest](../experiments/validation/candidate.json). Investigate differences before updating any reference. From a committed checkout with matching fonts, run these commands to create and test a private archive. The test extracts to a temporary directory, verifies each checksum and runs the web and document examples. The archive is local. No tag or release is created.

```sh
python3 scripts/package_review.py
python3 scripts/check_review.py "dist/ComputerPostmodern-development-$(git rev-parse --short=12 HEAD).zip"
```

See [the reviewer guide](../REVIEW.md) for examples and outstanding decisions.

## WebKitGTK on Linux

With a working GTK display, PyGObject 3.56.3 and the GTK 3 WebKit2 4.1 introspection bindings, run `python3 scripts/check_webkit.py` after the rendering phase. This optional test uses an ephemeral offscreen view, waits for both WOFF2 faces and checks the same 18 rows as Firefox. It requires the system bindings in the active Python environment. The raster check infers integer device scale from the snapshot dimensions.

[WebKitGTK 2.54.0 at 2×](../experiments/validation/webkit.png) placed the markers at 704.5, 756.5, 809, 701.5, 758 and 814 CSS pixels. Positions differed from [Firefox at 1×](../experiments/validation/firefox.png) by at most half a CSS pixel. All three grades in each group ended at the same coordinate, and ink increased at every step. Safari and Edge still require their own platform runs.

## Chromium via Qt WebEngine on Linux

With PySide6 and Qt WebEngine 6.11.2 installed, run the following optional checks after the rendering phase. The script creates an offscreen widget and an ephemeral browser profile. It loads only the repository fixture. Set an integer scale and inspect the generated build/hint/qt.png after each run.

```sh
QT_SCALE_FACTOR=1 python3 scripts/check_qt.py
QT_SCALE_FACTOR=2 python3 scripts/check_qt.py
```

Chromium 140.0.7339.225 matched the marker coordinates from Firefox at [1×](../experiments/validation/qt-1x.png) and WebKitGTK at [2×](../experiments/validation/qt-2x.png). Within each weight and style the line held its width and gained ink at grades 140 and 175. Compare ink only within a renderer and scale. The observed grayscale coverage differs across engines. This embedded Chromium test leaves the native Windows and macOS application checks open.

## Paragraph layout at grade boundaries

Open the extracted [web proof](../specimens/validation.html) and read the status below the 18 visible rows. A green square in the lower right marks a complete run. The raster checks require it and sample ink only before each red line marker. A layout failure displays the language, style, weight, optical size, column width, grade and first affected word.

The fixture also typesets nine passages, each followed by its decomposed Unicode form. It measures each word inside the original text node to keep ligatures and kerning intact. Both column widths (9.5 and 17.25 em) must produce multiple lines. At each width it samples two styles, weights 400, 550 and 700, and five optical coordinates including the 5 to 5.01 ligature transition. For each of the 540 settings, grades 70, 140 and 175 must preserve the exact CSS left edge, vertical position and width of every word relative to grade 0.

All 1,620 comparisons passed in Firefox at 1×, WebKitGTK at 2× and Qt WebEngine at 1× and 2× on Linux. These tests use WOFF2, local fonts and automatic hyphenation disabled. Repeat in Edge and Safari with the actual platform and zoom recorded.
