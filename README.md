# IEEE CASE 2026 Explorer

The 22nd IEEE International Conference on Automation Science and Engineering took place in Shenyang, China, on 17–21 August 2026. The [public PaperCept programme](https://ras.papercept.net/conferences/conferences/CASE26/program/CASE26_ProgramAtAGlanceWeb.html) lists 524 technical papers in 92 sessions on 18–20 August. PaperCept labels its 9 October 2026 edition tentative.

| Programme category | Scheduled papers |
| --- | ---: |
| Regular sessions | 318 |
| Special sessions | 190 |
| Best Paper Award sessions | 16 |
| Total | 524 |

The index covers every numbered paper in the daily schedules for [Tuesday](https://ras.papercept.net/conferences/conferences/CASE26/program/CASE26_ContentListWeb_2.html), [Wednesday](https://ras.papercept.net/conferences/conferences/CASE26/program/CASE26_ContentListWeb_3.html) and [Thursday](https://ras.papercept.net/conferences/conferences/CASE26/program/CASE26_ContentListWeb_4.html). It excludes workshops, plenaries and social events. All three Best Paper Award sessions are grouped together, including TuCT13, which PaperCept also labels a regular session. A presentation in one of these sessions does not establish an award win.

## Metadata

PaperCept supplies paper and session identifiers, titles, author order, affiliations, keywords, local times and rooms. Author names use given-name-first order. The builder removes the schedule marker `(I)` from titles, a trailing asterisk from a surname and invisible spacing marks from affiliations. Affiliation labels are deduplicated within each paper without regard to capitalization. Institutional abbreviations and departmental labels remain as listed.

IEEE records in [Crossref](https://api.crossref.org/works?query.container-title=2026%20IEEE%2022nd%20International%20Conference%20on%20Automation%20Science%20and%20Engineering%20CASE&filter=from-pub-date:2026-08-01,type:proceedings-article,prefix:10.1109&rows=1) supply 424 proceedings DOIs under `10.1109/CASE69030.2026`. Normalized titles match 413 papers directly. The builder records 11 reviewed title variants, with first-author checks where available. It preserves the programme title and byline. The other 100 scheduled papers have no matched CASE proceedings DOI. This index counts presentations and cannot establish an acceptance rate.

The published data contains only public bibliographic and schedule metadata. Each programme link points to the paper's HTML schedule entry. Abstracts, contact details, full papers and PDF links are excluded.

## Rebuild

Run from this directory with Python 3.10 or later.

```sh
python -m pip install requests beautifulsoup4
python build.py
python build.py --check
```

The first command after installation fetches the three daily schedules and the Crossref metadata. The offline check verifies the JSON schema, date and category counts, paper links, unique identifiers, session count and DOI coverage. A source change that affects these checks requires review before publication.

## Using the explorer

[Open the explorer](https://gisbi-kim.github.io/case2026-explorer/) · [All conferences](https://gisbi-kim.github.io/conference-explorers/) · [Trends](https://gisbi-kim.github.io/case2026-explorer/#trends)

Use the search box to match every entered word across the public metadata. Choose a filter or select a name, session or chart bar to narrow the list. Copy link preserves the view and filters. Bookmarks are kept in this browser only. CSV exports all matching rows across pages.

The charts count distinct records per exact label. Names can have variants or refer to different people. Title terms are lowercased words with a common-word exclusion list. Counts reflect the indexed snapshot. They do not estimate acceptance rates.

The static frontend uses `index.html`, `style.css`, `app.js`, the APRL theme and mascot, and `data.json`. GitHub Pages serves the root of `main`. To verify a refresh, compare the total and session filters with the source, test search and bookmarks, and check that the row count of a filtered CSV matches the displayed total.
