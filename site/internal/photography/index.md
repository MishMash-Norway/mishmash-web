---
layout: page
title: Photograph licence and consent brief
permalink: /internal/photography/
description: "What must be recorded before MishMash event photographs or portraits enter the site or Wikimedia Commons."
sitemap: false
---

This brief starts the licence and consent record for [issue #46](https://github.com/MishMash-Norway/mishmash-web/issues/46). It applies to photographs delivered for the website, events, news and the directory.

## Required at delivery

Send every batch with:

- the photographer's name and preferred attribution;
- the event, date and place, or the person portrayed;
- the licence agreed for reuse;
- written consent for a portrait, when the photograph shows a named person;
- written consent from the photographer to publish and redistribute the photograph;
- the original or master file and the exact file names used for selected images.

Do not send sensitive personal information with an image file or place consent details in a public image description.

## Licence choices

The centre prefers a Commons-compatible Creative Commons licence. The default recommendation is CC BY 4.0, which permits reuse with attribution. CC BY-SA 4.0 is appropriate when the recipient requires share-alike reuse. An institution or partner may nominate a more restrictive licence, but that licence must be stated before the image is added to the site.

These licences do not replace consent. A licence from the photographer cannot make identifiable publication lawful when a person has not consented to its use.

## Commons record

A future upload should record:

- creator;
- date and location;
- event or person;
- licence and source URL;
- consent status for portraits;
- the selected Commons category;
- structured `depicts` statements where reliably known.

Do not upload without a licence and photographer consent recorded. Do not upload a portrait without the subject's consent recorded. Keep private consent records outside the public repository.

## Until Commons upload exists

Images may remain in the repository while the photo is awaiting licence review. Every image in `site/assets/images/events/` and `site/assets/images/portraits/` must still have a local provenance record before it is published. The existing public image terms apply only to material for which the centre holds the relevant rights; they must not be used to infer a licence for an unknown photograph.

## File and sidecar format

The Commons upload script should read a machine-readable sidecar beside the image. Its first fields should be:

- `photographer`;
- `license`;
- `event` or `subject`;
- `date`;
- `consent`;
- `source`.

The values in the sidecar should be kept with the master file. Publishing a photograph before those fields are complete is not allowed.
