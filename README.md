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

To add a talk, put the PDF in `talks/`, add an entry to `data/talks.json`, and rebuild.
A thumbnail of the first slide goes in `assets/img/talks/` (WebP, 960 pixels wide).

## Credits

Fonts: STIX Two Text and Hanken Grotesk, both under the SIL Open Font License.
