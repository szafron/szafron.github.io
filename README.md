# robertszafron.com

Personal website of Robert Szafron, served by GitHub Pages from the `main` branch.

## Layout

| Path | Contents |
|---|---|
| `index.html`, `research.html`, `publications.html`, `talks.html`, `cv.html` | The pages. They are generated; edit the sources below instead. |
| `tools/build.py` | Generates the pages. The research and CV text lives in this file. |
| `data/publications.json` | Publication list, taken from INSPIRE. |
| `tools/update_publications.py` | Refreshes that list from INSPIRE. |
| `data/talks.json` | Talk list. A talk with a `file` entry has its slides in `talks/`. |
| `talks/` | Slides (PDF). |
| `assets/` | Style sheet, scripts, fonts, slide thumbnails. |

## Updating

Run `python3 tools/build.py` after any change to the data or to the text in `tools/build.py`.
It needs only the Python standard library.

To pick up new papers, run `python3 tools/update_publications.py` and then the build.

To add a talk, put the PDF in `talks/` and add an entry to `data/talks.json`. Then choose the slide
that represents it, for example `python3 tools/thumbnail.py talks/2025-higgs-2025.pdf 5` for page 5,
and rebuild. The same command changes the slide shown for an existing talk.

Talks given at a blackboard have a chalk drawing instead of a slide; `tools/blackboard/make.py` draws them.

## Credits

Fonts: STIX Two Text and Hanken Grotesk, both under the SIL Open Font License.
