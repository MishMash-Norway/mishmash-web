---
layout: page
title: Multilingual content inventory
permalink: /internal/multilingual-content/
description: "Where the site assumes one of English, Bokmål or Nynorsk, and the data and display rules proposed for other languages."
sitemap: false
---

This inventory is the first step for [issue #83](https://github.com/MishMash-Norway/mishmash-web/issues/83). It records where source and UI code assume English, Bokmål or Nynorsk, and proposes a small common language contract.

## Current assumptions

- `site/_data/languages.yml` defines the three site locales. Its `code`, `prefix`, `generated_from` and UI translation fields control the switcher and layout rendering.
- `site/_layouts/default.html` chooses a translation bundle from `page.lang`, with English labels as fallback. The layout also computes equivalent page paths for en, nb and generated nn pages.
- `site/_includes/partner_news_front_page.html` shows English items on English pages and every partner-news item on Bokmål and Nynorsk pages. It already puts `lang` on the item content and resolves display names through `site.data.languages`.
- `site/_includes/partner_events_front_page.html` records `ev.lang`, but its language label and page-content attributes are not applied consistently to the event card yet.
- `site/_data/partner_news.yml`, `site/_data/partner_events.yml` and `site/_data/mishmash_results.yml` already carry a `lang` field. Existing values include `en`, `nb`, `nn`, `und` and `fr`.
- `scripts/build_open_data.py` exports result and event language values, defaulting missing result and event values to `und` and `en` respectively.
- `scripts/sync_results_from_nva.py` converts NVA language tags through a short alias map for English, Bokmål, Nynorsk and French. It may need explicit support for additional code values rather than adding one-off mappings.
- `scripts/build_nynorsk.py` is the only generated-language pipeline. It assumes a Bokmål source and writes `site/nn-auto/`; `site/nn/` is reserved for a person-reviewed mirror.
- The Nynorsk and Sami/Kven surveys in `site/internal/nynorsk/` and `site/internal/sami-kven/` establish that Nynorsk is the only language with a mature build-time route. Sami and Kven need human-reviewed pages or source content, not an automatic public mirror.
- CI, Nynorsk glossary and term checks assume `en`, `nb` and `nn` for the three site mirrors. Data-language checks should use a language registry instead.

## Proposed data contract

Use `lang` on every externally sourced record, page or open-data row. Use BCP 47 language tags: `en`, `nb`, `nn`, `se-NO`, `sma-NO`, `smj-NO`, and `fkv-NO`. The existing shorter `se` and `fkv` forms can remain accepted aliases in scripts, but stored data should use the stable BCP 47 form.

Required fields and defaults:

- `lang`: the language actually written in the record. Do not infer it from the partner or the website.
- `title_lang` and `description_lang`: optional when they differ from `lang`, although one record may usually use one language.
- Missing `lang` is an error in maintained data, except for a source such as NVA that does not supply reliable metadata. Open data can retain `und` only as an explicit unknown value.
- `lang_name`: a generated display label, resolved from `site/_data/languages.yml` or a language-name registry. It must not be inferred by the content script.

The first implementation should preserve the existing `lang` field rather than introduce a second source-language field.

## Proposed display rules

1. English pages show English items. They can show one link or summary for a carefully selected item in another language when that item has no English equivalent.
2. Bokmål and Nynorsk pages show partner items in any Norwegian written form, in source-language order within the date or event sorting. A language label appears when the item differs from the page language.
3. Sami and Kven items appear on their source-language page or in the full Norwegian listing only if an explicit locale page exists. There should be no automatic or silent translation.
4. Every card, citation or open-data row carries `lang` for assistive technology and search engines. The HTML attribute belongs on the nearest element containing the foreign-language text.
5. A generated Nynorsk page may carry `nn` while still showing or linking to its `nb` source record. A person-reviewed `site/nn/` page has no generated counterpart.

## Proposed implementation stages

1. Add the language registry and validation for partner news, partner events and results.
2. Apply a shared card-language rule to partner news and partner events, including `lang` on the rendered text.
3. Correct open-data exports for missing and unknown source languages.
4. Add Nynorsk route handling for direct pages and leave Sami and Kven on human-reviewed source pages.
5. Add one selected North Sami or Kven item as a test only after the language and translation review process has been chosen.

## Decision needed

The first implementation can settle the BCP 47 codes and the card rule without creating a full third-language mirror. The review workflow for Sami or Kven text remains a separate decision marked for the centre and a qualified translator.
