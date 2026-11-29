MishMash scripts
================

Python helpers for the site under `site/`. Install dependencies in a venv:

```bash
python3 -m venv venv && source venv/bin/activate
pip install -r scripts/requirements.txt
```

Paths default to `site/` (see `scripts/repo_paths.py`). The wiki page
[Scripts and Automation](https://github.com/MishMash-Norway/mishmash-web/wiki/Scripts-and-Automation)
lists every script in one line each; this file holds the detail of the ones that need it. Tests live
next to the scripts as `test_*.py` and run in the Web Quality Checks workflow.

Update directory people from NVA and ORCID
------------------------------------------

This script refreshes `site/_directory/people/*/index.md` from [NVA](https://nva.sikt.no/) and [ORCID](https://orcid.org/). When a person has `urls.nva`, **NVA overwrites** synced fields: affiliation (`institution`, `institutions` from **active** affiliations only, `department` for the primary unit), tags, bio, publications, institutional website, and portrait. ORCID fills `personal_website` when NVA is missing. Inactive NVA affiliations are ignored. `name` and `title` are never changed.

Updated fields:

- Affiliation (`position`, `institution`, `institutions`)
- Tags (`tags` and `search_keywords`, from research topics)
- Bio (`summary`)
- Portrait (`image`, downloaded from NVA when available)
- Recent publications (`selected_works`, up to 10 — newest eligible works after filtering lectures, media, and supervisor-only entries)

Two safety rules, both covered by `test_nva_enrich_person.py`: a failed NVA
fetch **skips the person** rather than falling back to ORCID (which would
overwrite NVA fields and flip back the next day), and an expired access
token (they live 15 minutes; a full run takes longer) is refreshed and the
request retried instead of failing.

A GitHub Actions workflow runs this once per day (`.github/workflows/enrich-directory-people.yml`), followed by the results sync to `site/_data/mishmash_results.yml` for `/results/` (`sync_results_from_nva.py`; the results page reads NVA only, project 2744839), the open-access lookup, the Research Catalogue and member-feed fetches, Wikidata, reciprocity, tag merging, the daily bubbles, provenance markers and the thumbnails, in that order.

### NVA API access (UiO / MishMash)

Request credentials from Sikt using the [NVA API access form](https://sikt.no/tjenester/nasjonalt-vitenarkiv-nva/hjelpeside-nva/teknisk-dokumentasjon-nva) (customer institution, contact person, purpose, Test/Prod). Sikt returns a **client ID** and **client secret** for OAuth2 client credentials ([authentication docs](https://github.com/BIBSYSDEV/nva-api-documentation/blob/main/scenarios/authenticating/index.md)).

Suggested form values for MishMash:

| Field | Value |
| --- | --- |
| Kundeinstitusjon | UiO |
| Kontaktperson | Alexander Refsum Jensenius |
| E-post | a.r.jensenius@imv.uio.no |
| Bruksområde | MishMash-nettsider (directory people profiles) |
| Tilgang | **Prod** for the live site; **Test** optional for local experiments |

After you receive credentials from Sikt (JSON files with `clientId` and `clientSecret`):

1. **Local config folder** (recommended, gitignored):

```bash
cp /path/to/uio-web-credentials\ 1.json config/nva-credentials.prod.json
cp /path/to/uio-web-credentials.json config/nva-credentials.test.json
```

See `config/README.md`. The SMS password is not the OAuth client secret.

2. **Or environment variables** (never commit):

```bash
export NVA_API_ENV=prod
export NVA_CLIENT_ID='…'
export NVA_CLIENT_SECRET='…'
```

3. **Verify**:

```bash
pip install -r scripts/requirements.txt
python3 scripts/test_nva_api_auth.py
```

4. **GitHub Actions** — in the MishMash repo go to **Settings → Secrets and variables → Actions → New repository secret**:

| Secret | Value |
| --- | --- |
| `NVA_CLIENT_ID` | client ID from Sikt |
| `NVA_CLIENT_SECRET` | client secret from Sikt |

The workflow sets `NVA_API_ENV=prod` automatically. Tokens expire after 15 minutes; the script fetches a fresh token on each run.

API hosts ([nva-api-documentation](https://github.com/BIBSYSDEV/nva-api-documentation)): production `https://api.nva.unit.no`, test `https://api.test.nva.aws.unit.no`. Swagger UI: [swagger-ui.nva.unit.no](https://swagger-ui.nva.unit.no/#/).

```bash
pip install -r scripts/requirements.txt
python3 scripts/enrich_directory_from_nva.py --discover-nva --discover-nva-loose --max-works 10
python3 scripts/sync_results_from_nva.py
```

Useful flags:

- `--slug <slug>` process one person (repeatable)
- `--dry-run` report changes without writing files
- `--no-download-images` skip portrait downloads

Discover ORCID via public ORCID search
---------------------------------------

The nightly enrich run only finds an ORCID iD when it is already linked
from an NVA profile. This complementary script queries the public ORCID
registry directly (no credentials required) for people still missing
`urls.orcid`, and only fills it in when a candidate's ORCID employment
history overlaps with the person's known institution or department. Run it
by hand after a batch of new people has been imported.

```bash
python3 scripts/discover_orcid_public_search.py --dry-run
python3 scripts/discover_orcid_public_search.py
```

Ambiguous candidates (multiple institution-matched hits) and unverified
candidates (a single hit with no institution data to confirm) are printed for
manual review rather than applied automatically.

Useful flags:

- `--slug <slug>` process one person (repeatable)
- `--dry-run` report changes without writing files

Assign Work Packages from sympa mailing list dumps
---------------------------------------------------

MishMash's WP1-WP7 mailing lists are the closest thing to a source of truth
for who is affiliated with which work package. Export each list from sympa
as `wp{N}@mishmash.no.txt` (one `email<TAB>Name` per line) into a folder
(`temp/` is gitignored and the default), then run:

```bash
python3 scripts/assign_wps_from_mailing_lists.py --dumps-dir temp --dry-run
python3 scripts/assign_wps_from_mailing_lists.py --dumps-dir temp
```

This adds the matching `WPN` tag to each matched person's `wps` front matter
list (merged, no duplicates). Entries that cannot be matched by name, slug,
or email local-part are printed as unmatched so they can be followed up
manually (e.g. contacted to fill in the directory survey) or checked by hand
against the directory (misspellings, non-ASCII names, or nickname/legal-name
mismatches are common causes of missed matches).

Adding people: how the scripts fit together
--------------------------------------------

Several scripts write to `site/_directory/people/*/index.md`, and the nightly
workflow (`.github/workflows/enrich-directory-people.yml`) pushes to `main`
every morning. Before adding people, know who owns which field:

| Field(s) | Written by | Rule |
| --- | --- | --- |
| `name`, `title`, `slug`, `permalink` | you / the XLSX importer | Never changed by any sync. |
| `urls.*` | XLSX importer, nightly `--discover-nva`, `discover_orcid_public_search.py` | `orcid`/`nva` on an existing entry are never replaced by a different value. |
| `wps` | XLSX importer, `assign_wps_from_mailing_lists.py` | Always merged (union), never removed. |
| `roles` | you | Never touched by the importers or the sync. |
| `locked_fields` | you | A list of field names, such as `position` and `summary`, that the nightly sync leaves alone. For a person who asks for a change their NVA or ORCID record does not yet carry; ask them to update the record too, and remove the lock once it does. |
| `position`, `department`, `institution`, `institutions`, `tags`, `search_keywords`, `summary`, `selected_works`, `image` | `enrich_directory_from_nva.py` when `urls.nva` is set | **NVA wins nightly.** Hand edits to these fields survive only for people without `urls.nva`, or when NVA has no value for the field. The XLSX importer only fills them when empty. |
| `institutions` ↔ institution `people` | `sync_directory_reciprocity.py` | Set the link on one side; the sync mirrors it (nightly, or run it yourself). |
| tag spelling | `merge_tags.py` | Title-cases tags and folds variants from `config/tag_merge_map.yml` nightly. |

Practical consequences:

- **Commit and push promptly, and pull before you push.** The nightly bot
  commits to `main` at 05:00 UTC; a stale local branch conflicts on the very
  files you edited.
- **`institution` must be a slug** from `site/_directory/institutions/`
  (`validate_directory.py` fails otherwise). Create the institution entry
  first — copy `institutions/_template/` — and list the spellings people use
  for it in its `aliases`, so the importer can resolve them.
- **Do not fight NVA.** If a person has `urls.nva` and NVA reports a
  different affiliation or tag list, fix it in NVA (or ask the person to),
  not in the file.
- **Run `python3 scripts/validate_directory.py`** before committing;
  the Web Quality Checks workflow runs the same script.
- **Every institution needs a place in `site/_data/compute_access.yml`**, a
  Norwegian one under `institutions` with a category and a foreign one under
  `excluded`; `test_compute_access.py` fails the workflow otherwise.
- **The whole import, start to finish**, from the API download to the
  mailing-list files, is written out as `automation.people_import_from_the_form`
  in `CONTENT_HANDOVER.yml` and on the wiki's Directory page. It needs no new
  script; if a step fails, fix the data it names and run the step again.

Import people from XLSX
-----------------------

`import_people_from_xlsx.py` (shared logic in `import_people_xlsx_common.py`,
tests in `test_import_people_xlsx.py`) reads the exports of the two
MishMash forms and auto-detects which one it has:

- **Participation form** (columns `Do you want to be added to the MishMash
  directory?`, `Institution/Organisation`, `Unit`, `Current position`, the
  `Work Package(s) you are interested in joining.WP…` columns and two keyword
  columns). Only rows answering **Yes** to the directory question are
  imported; rows without an answer or answering No are skipped. The `Which WP(s) does it connect to?` columns
  describe project ideas and are ignored.
- **Directory update form** (columns `Work package(s).WP1`…`WP7`, `Tags`,
  URL columns). Every row is applied.

What it writes:

- New people are created from `people/_template/index.md` and published
  straight away (they consented on the form), with name, URLs, work packages,
  position, department, tags (at most 6, from the keyword columns) and, when the
  institution name resolves, `institution`/`institutions`. Run the NVA/ORCID
  enrichment for the new slugs afterwards.
- Existing people (matched by slug, or by `aliases` on the entry) get empty
  URLs filled in, `wps` merged, and empty `position`/`department`/`institution`/
  `tags` filled. The participation form never replaces a stored link, since
  its cumulative export holds what a person wrote when they joined and the
  nightly NVA and ORCID sync keeps links current after that; only the
  directory update form replaces links. Curated values, `roles`, the body text and fields the
  importer does not know about are left alone.
- Institution names are matched exactly (case- and accent-insensitive)
  against the `name`, `short_name`, `slug` and `aliases` of the institution
  entries. Unresolved names are printed as warnings and the field is left
  empty: create the institution or add an alias, then re-run — re-running is
  safe.
- A duplicated ORCID/NVA value submitted by two different people is applied
  to neither (copy-paste mistakes are common in cumulative exports).

```bash
python3 scripts/import_people_from_xlsx.py --xlsx temp/data-…xlsx --dry-run
python3 scripts/import_people_from_xlsx.py --xlsx temp/data-…xlsx

# or fetch the export straight from Nettskjema (needs an API client, see config/README.md)
python3 scripts/fetch_nettskjema_export.py --import            # participation form, dry run
python3 scripts/fetch_nettskjema_export.py --import --write    # ... and write the profiles
python3 scripts/fetch_nettskjema_export.py --form update       # directory update form

# who to add to the Sympa lists (wp1@…wp7@; all@ is built from them) after an import — paste-ready files in temp/
python3 scripts/sympa_additions_from_form.py --since 2026-09-08
python3 scripts/sympa_additions_from_form.py --since 2026-09-08 --open   # the route that works: one list at a time, block on the clipboard, add page in the browser, Enter for the next
# (temp/sympa-commands.txt is also written for UiO's sympaadmin, which cannot log in as a list owner under Feide; see the script's docstring)
# then export each list again from Sympa into temp/wpN@mishmash.no.txt, so the next run skips them
python3 scripts/sync_directory_reciprocity.py   # mirror people ↔ institutions
python3 scripts/validate_directory.py
```

Flags: `--xlsx` (defaults to the newest `.xlsx` in `temp/`), `--dry-run`,
`--template`, `--out-base`.

The people roles from the participation form (Full / Associate / Affiliate
member) are *not* imported; every new entry gets `roles: [Member]`, which is
the label the people network filters on. Adjust by hand if needed.

Import MeshUps from XLSX
------------------------

Preview MeshUp event changes from the schedule spreadsheet:

```bash
python3 scripts/import_meshups_from_xlsx.py --xlsx "temp/MishMash Meetups.xlsx"
```

Write the event updates only after reviewing the preview:

```bash
python3 scripts/import_meshups_from_xlsx.py --xlsx "temp/MishMash Meetups.xlsx" --write
```

By default, the importer only updates events dated today or later. Use
`--include-past` only when intentionally refreshing archived MeshUps.

To add a speaker portrait and assign it to an event, add a repeatable
`--portrait NUMBER=PATH` option:

```bash
python3 scripts/import_meshups_from_xlsx.py --write --portrait 23=temp/Vinoo_Alluri.jpeg
```

Combine image slices
--------------------

This script reads two images and creates one combined image where:

- the left side comes from the first image
- the right side comes from the second image

Quick start:

```bash
python3 scripts/combine_image_slices.py first.png second.png combined.png
```

Optional flags:

- `--left-ratio 0.5` keeps 50% of the first image width from the left edge.
- `--right-ratio 0.5` keeps 50% of the second image width from the right edge.

Example:

```bash
python3 scripts/combine_image_slices.py first.jpg second.jpg output.jpg --left-ratio 0.4 --right-ratio 0.6
```

Merge similar tags
------------------

Tags appear in directory profiles, events, and `search_keywords`, and roles appear in
directory profiles (`roles`). `merge_tags.py` normalizes both mapping and capitalization,
including role labels used by the site filters:

- Merge configured variants into canonical values from `config/tag_merge_map.yml`.
- Normalize capitalization to title case (for example `machine learning` -> `Machine Learning`,
  `work package leader` -> `Work Package Leader`) while keeping connector words such as
  `and`, `of`, and `to` lowercase when they are in the middle.
- Normalize role labels such as `Board member`, `Council member`, `Work package leader`, and `Member`.

Quick start:

```bash
python3 scripts/merge_tags.py --report
python3 scripts/merge_tags.py --dry-run
python3 scripts/merge_tags.py
```

Useful flags:

- `--suggest` with `--report` prints YAML for unmapped duplicate groups.
- `--map path/to/tag_merge_map.yml` uses a custom mapping file.
- `--tag-groups site/_data/tag_groups.yml` also updates people-network tag groups.

Tag clustering
--------------

The `/search/` and `/lab/people-network/` pages support two cluster sources:

- `source: runtime` in [site/_data/tag_clustering.yml](site/_data/tag_clustering.yml) uses the current in-browser clustering.
- `source: offline` loads precomputed groups from [site/assets/data/tag-clusters.json](site/assets/data/tag-clusters.json).

When offline mode is enabled, the UI still uses the same slider and tag-group controls, but only cluster counts that actually exist in `tag-clusters.json` are selectable.

Quick toggle example:

```yaml
# site/_data/tag_clustering.yml
source: offline
offline_clusters_path: /assets/data/tag-clusters.json
```

Use `source: runtime` to fall back to browser-side clustering without changing the page UI.

Wikidata identifiers and facts
------------------------------

`sync_wikidata.py` connects directory entries to Wikidata (first step of the
linked-data roadmap in the wiki's Web Philosophy page):

- People with an ORCID iD are matched exactly via Wikidata's ORCID property
  (P496); ORCIDs matching several Wikidata items (duplicates) are skipped
  with a warning for manual resolution.
- Institutions are matched exactly via their English Wikipedia article.
- Matches are written as `urls.wikidata` on the entries; existing values are
  never overwritten.
- Basic facts and GND (P227), NORAF (P1015), VIAF (P214) and ISNI (P213) links
  for institutions are written to `site/_data/wikidata_institutions.yml`.
- Library authority links for people with existing Wikidata QIDs are written to
  `site/_data/wikidata_people.yml`. Both files are generated reference data and
  feed the profile pages' JSON-LD `sameAs` lists; no Wikidata items are created.

```bash
python3 scripts/sync_wikidata.py --dry-run
python3 scripts/sync_wikidata.py
python3 scripts/sync_wikidata.py --skip-facts   # only resolve QIDs; skip facts and authority links
```

The directory validator warns about malformed `urls.wikidata` values.

Wikidata diff report and write-back opt-in
-------------------------------------------

`report_wikidata_diff.py --out temp/wikidata-diff.md` compares the directory
with Wikidata without writing anything. For people, `wikidata_writeback: true`
is an explicit opt-in to candidate public-professional facts; `false` records an
opt-out, and an unset field stays unknown. No person or item is changed by the
report or the pull sync.

The read-only Wikidata report has unit coverage in `scripts/test_report_wikidata_diff.py` for opt-in, opt-out and unknown consent values. It also lists people without a Wikidata item grouped by their directory role.

The directory validator warns about malformed `urls.wikidata` values.

Nynorsk, terminology and abbreviations
--------------------------------------

`build_nynorsk.py` generates the Nynorsk mirror of every Bokmål page into
`site/nn-auto/` (git-ignored) with Apertium, a local install if present and
otherwise the public service, with a cache. `site/_data/terms.yml` is the term
list in English, Bokmål and Nynorsk: a person adds the Bokmål term, and
`fetch_terms_termportalen.py` fills in the other two, the definition, source,
licence and link from Termportalen (UHR's termbase, CC BY 4.0, then the AI
termbase, CC0), reading one concept page a second; `source: centre` marks a
term decided by hand, which the script leaves alone. The build puts the listed
Nynorsk term in wherever Apertium renders the Bokmål term differently, and
`--check-terms` fails when a page that uses a listed term in Bokmål lacks it in
Nynorsk (whole words, link targets ignored). `build_term_atlas.py` writes `site/lab/term-atlas/terms.json` for the term atlas
lab page: every concept of Termportalen's AI termbase and the entries of
`terms.yml`, with the links between definitions, the Bokmål to Nynorsk
distance, what Apertium makes of each term and the Bokmål pages that use it.
Run it by hand when the termbase or the term list changes; the file is
committed.
`compare_nynorsk_reviews.py` compares agent reviews of a frozen set of
generated pages (`temp/nynorsk-review/`, issue #78) with each other and, once a
person has saved corrected copies as `nn-reviewed.md`, reports recall and
precision per agreement threshold, per agent and per category.
`site/_data/nynorsk_glossary.yml`
carries the word-level corrections; a rule that no page uses any more goes on
its `expected_unused` list, and `--check-glossary` fails on an idle rule that is
not listed there, as the build job in CI runs it. A reviewed page at
`site/nn/<path>` takes precedence over the generated one. `--status` writes
`site/_data/nynorsk_status.yml`.

`check_terminology.py` holds `site/_data/glossary.yml` to a term in English,
Bokmål and Nynorsk and a standard text in English and Bokmål; `build_open_data.py`
exports the record as `/data/terminology.json` and `.csv`. Abbreviations and
their expansions in the three languages are in `site/_data/abbreviations.yml`,
which the page-about panel and `site/assets/js/abbreviations.js` read.

Accessibility measurements
--------------------------

`check_event_alt.py` requires `image_alt` on every event whose picture shows a
person, and checks the name against the directory and the page text; a
collage names each person, as in `A (left) and B (right)`, and each must pass.
`check_event_offsets.py` requires each event's `date` and `end_date` to carry
Oslo's UTC offset for that day, +01:00 outside summer time; Jekyll shows a
November time written with +02:00 an hour early. `import_meshups_from_xlsx.py`
writes the offset for each date.
`check_event_jsonld.py` reads the built `_site/events` and requires each event
page to describe itself as a schema.org Event with a name, start date and
location, in place of the BlogPosting jekyll-seo-tag writes for a dated page.
`check_contrast.mjs` (Node, Playwright) opens the states a page scan cannot
reach, the focused skip link, an open menu, a search result, and measures the
colours painted (`--level AA` or `AAA`, `--base <url>`). `measure_aaa.mjs`
reports contrast at 7:1, targets under 44 pixels and lines over 80 characters
(`--prefix /ui/<theme>`, `--fail`); CI runs it as a report for the main site and
with `--fail` for a theme whose `_config.yml` declares `wcag_target: AAA`. All
of these run against a served `_site` at `http://127.0.0.1:4000`.

Social publishing
-----------------

`prepare_social_posts.py` reads news and event front matter and prepares Mastodon
and Bluesky drafts with the same public URLs, character limits and no network
requests. Use `--kind news`, `--kind events`, `--since YYYY-MM-DD`, `--limit` and
`--json` to review a small slice. Placeholder events are omitted. It is a dry-run
tool: publishing still requires explicit account credentials and a separate
opt-in workflow.

The centre's own facts
----------------------

`site/_data/centre.yml` holds the canonical facts about MishMash, each with its
source: the dates, the funder and project number, the host and the
identifiers. Who holds a role is read from the directory, not repeated there.
`fetch_centre_funding.py` fetches the amount granted, the programme and the
years from the Research Council's project database into
`site/_data/centre_funding.yml`; the nightly workflow runs it. The facts page
(`/about/facts/`, `/no/about/facts/`), the ResearchProject in the front pages'
structured data and `data/centre.json` from `build_open_data.py` are built from
these two files.

`wikidata_centre_statements.py` writes the QuickStatements batch that creates
the centre's Wikidata item from the same files: labels in English, Bokmål and
Nynorsk, research centre in Oslo, Norway, parent the University of Oslo, funder
the Research Council with the funding period, inception, the director when the
directory has his Wikidata item, and the NVA and Research Council pages. Each
statement cites its source. A person pastes it into QuickStatements; when the
item exists, its address goes in `identifiers.wikidata` in `centre.yml`.

Partner pictures
----------------

`build_partner_thumbnails.py` copies the picture named in `og_image` of every
record in `partner_events.yml` and `partner_news.yml` once, as a 240 px square
WebP in `site/assets/images/partner-thumbs/`, and records `thumb`,
`thumb_source` and `thumb_fetched` on the entry; `--force` fetches everything
again. Partners increasingly serve AVIF, which Pillow reads only with
`pillow-avif-plugin` from `requirements.txt`. The nightly workflow runs it after
`build_thumbnails.py` and commits the copies.

The opening ceremony transcript
-------------------------------

`build_opening_transcript.py` builds the text alternative to the opening
ceremony recording from the caption files in the archive folder of the
recording, one part per programme item in the language it was spoken in, into
`site/events/aulaen2026-transcript/` and the `site/no/` mirror, both with
`published: false`. Publishing is a decision for a person who has read the text
against the recording.

The NVA project record
----------------------

`nva_project_managers.py` compares the work package leaders with the
contributors of the MishMash project in NVA and writes the payload that would
make them local managers to `temp/`; `--write` sends it. The site's NVA client
holds only the publication-read scope, so the update is refused, and the change
is made in the NVA interface by the project manager. The dry run remains useful
to check the result.

Other scripts that run in CI
----------------------------

`build_open_data.py` (the JSON and CSV at `/data/`), `measure_languages.py` (the
language share), `build_knowledge_base.py` (the Ask MishMash passages),
`enrich_results_from_openalex.py`, `sync_research_catalogue.py`,
`fetch_member_feeds.py`, `generate_daily_bubbles.py`, `image_provenance.py`,
`build_thumbnails.py`, `build_avif.py` and `subset_fonts.py` each carry a
docstring that says what they write; the wiki page Scripts and Automation lists
them with the workflow step that runs each.

## How this document has developed

- June 2026: the directory consent question was added to the participation form; earlier rows have no answer.
- 26 September 2026: the sections below were added for the scripts of September 2026, and the nightly list caught up with the workflow.

Course candidates from DBH
--------------------------

`sync_courses_from_dbh.py` is phase 1 of the course directory (issue #77). It
fetches DBH table 208 (*Emner*, every course at Norwegian universities and
colleges, open API without a key) for one year, keeps the partner institutions
in `site/_data/partners.yml`, and writes the courses whose names match its
keywords to `temp/course-candidates-<year>.csv` for review. It changes nothing
on the site. A partner whose Norwegian name differs from DBH's goes in
`DBH_NAME` at the top of the script; partners that are not Norwegian
universities or colleges are listed as not in DBH, which is expected.

```bash
python3 scripts/sync_courses_from_dbh.py               # last complete year
python3 scripts/sync_courses_from_dbh.py --year 2025
```

The keywords only propose: many relevant courses do not name AI or the
creative field in their title, and many AI courses are about finance or
security. The education work package decides what goes in.

The WebXR lab prototype uses Three.js from `site/assets/js/lib/three/` and reads people and projects directly from Jekyll collection data. It supports a fullscreen kiosk mode through `?kiosk=1` and pauses slow rotation for reduced-motion preferences. `scripts/test_webxr.py` checks the fallback, data bindings, kiosk controls and vendored modules.
