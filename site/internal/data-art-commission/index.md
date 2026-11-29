---
layout: page
title: Data-art commission brief
permalink: /internal/data-art-commission/
description: "Brief for a rotating artwork made from mishmash.no data."
sitemap: false
noindex: true
---

This brief prepares the first commission described in issue 63. It is a starting document, not a call for proposals. [Recommendation: approve the constraints below, then decide the fee and schedule marked in brackets.]

## Purpose

Commission one artist in the MishMash network to make a data-driven artwork for mishmash.no. The piece should make a site dataset perceptible through an artistic method and remain usable when JavaScript or advanced visualisation is unavailable.

The centre will archive each commissioned piece when the next piece takes its place. The intended programme is one piece per season.

## Source data

The artist may propose work using one or more of these sources:

- the NVA results stream;
- people and projects in the directory;
- the event calendar;
- website or repository activity;
- a consented creative or research data collection.

Personal data, sensitive participant data and unlicensed external material are out of scope unless an agreed data steward supplies written terms and consent evidence.

## Technical constraints

- The output must be static-site compatible and deploy without a server-side process.
- The work must not set tracking cookies or send visitor data to a third-party service.
- Dependencies should be vendored or otherwise self-hosted where practical.
- The piece needs a readable text alternative and a fallback that does not rely on JavaScript.
- The piece must work with keyboard input and respect `prefers-reduced-motion`.
- The piece must pass the site's dash, Liquid, HTML, accessibility and build checks.
- Sound, motion and interaction must remain secondary to a clear, disclosed information source.
- The artist may use JavaScript, SVG, Canvas, WebGL or CSS. External runtimes need approval.

## Outputs

The commission should deliver:

1. the source files and build instructions;
2. a short description of the artwork and the data used;
3. source and licence statements for every included asset;
4. a text alternative and a non-JavaScript fallback;
5. a short account of artistic decisions and technical limitations;
6. a licence for the delivered artwork and code.

The artist should identify any generated or AI-assisted content. AI involvement remains a matter of artistic and technical method, not a hidden process.

## Page and archive

A commissioned piece may appear on a `/lab/` page. If it is stable enough, it may be used as the front-page illustration for its season. The archive should retain the source, licence, description and a working or clearly documented snapshot of the piece.

## Decisions to prepare

- [ARJ] Fee: [Recommendation: an amount within the communication budget, to be set before a call is published.]
- [ARJ] Schedule: [Recommendation: a brief for one season, with delivery 8 weeks after appointment.]
- [ARJ] Licence: [Recommendation: CC BY 4.0 for the text and documentation, MIT for reusable code, and a separate licence record for artwork assets.]
- [ARJ] Eligibility: [Recommendation: one artist or small team in the MishMash network.]
- [ARJ] Format: [Recommendation: one fixed piece plus one short public talk or workshop documenting the process.]

## Evaluation

A proposed piece should be considered against four checks:

- it makes a defined source visible rather than using data as decoration;
- it remains accessible with reduced motion and without JavaScript;
- it gives every data and asset source a clear licence;
- it can be maintained or archived by the site maintainer without special hosting.

## How this brief was prepared

This brief was prepared on 29 November 2026 from issue 63 and the site's lab, privacy and licence conventions. The editorial, fee and licensing decisions remain open for the centre.
