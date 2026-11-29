---
layout: page
lang: nb
title: Tilgjengelighet
permalink: /no/accessibility/
translation_url: /accessibility/
---

mishmash.no skal kunne brukes av så mange som mulig, uansett hva de leser det med. Nettstedet er bygget for å være tilgjengelig etter den standarden norsk lov setter: forskriften om universell utforming av IKT, som krever at offentlige nettsteder oppfyller de 48 suksesskriteriene i [Web Content Accessibility Guidelines (WCAG) 2.1](https://www.w3.org/TR/WCAG21/) på nivå A og AA som [Tilsynet for universell utforming av IKT](https://www.uutilsynet.no/wcag-standarden/wcag-standarden/86) lister opp.

Tilgjengelighetserklæringen for senteret, [publisert på uustatus.no](https://uustatus.no/nb/erklaringer/publisert/2858c960-8d5e-41ab-9fab-cf0ed3944ed3), ligger i registeret Tilsynet for universell utforming av IKT fører. Den er den formelle erklæringen om hvor langt nettstedet oppfyller kravene, og Universitetet i Oslo står ansvarlig for den. Denne siden sier det samme med vanlige ord og beskriver hvordan nettstedet blir kontrollert.

## Hva nettstedet gjør

- En hopp-til-innhold-lenke øverst på hver side fører rett til innholdet.
- Menyer, språkvalg, søk og utvidbare avsnitt kan brukes med tastatur, og elementet som har fokus er alltid synlig.
- Sidens språk er oppgitt, og språkvalget merker det andre språket slik at skjermlesere uttaler det riktig.
- Tekst og bakgrunn har en kontrast på minst 7:1, og stor tekst minst 4,5:1, som er nivå AAA i WCAG 2.1. Teksten kan forstørres til 200 % uten at innhold går tapt.
- Sidene tilpasser seg en bredde på 320 piksler uten vannrett rulling, og en linje med løpende tekst er ikke bredere enn 80 tegn.
- Lenker, knapper og kontroller utenfor løpende tekst er minst 24 ganger 24 piksler, slik WCAG 2.2 krever; mange er mindre enn de 44 ganger 44 som nivå AAA ber om.
- Bilder har tekstalternativer, lenker beskriver målet sitt, og overskriftene følger en logisk rekkefølge.
- Diagrammene på resultatsiden har et tabellalternativ.

## Hvordan nettstedet sjekkes

Hver endring sjekkes i GitHub Actions før den publiseres. Arbeidsflyten [Web Quality Checks](https://github.com/MishMash-Norway/mishmash-web/actions/workflows/web-tests.yml) omfatter:

- Tilgjengelighetsskanning: [Pa11y CI](https://github.com/pa11y/pa11y-ci) kjører både axe-core og HTML CodeSniffer mot WCAG 2.1 nivå AAA på et utvalg representative sider på engelsk, bokmål og nynorsk, listet i [`.pa11yci.json`](https://github.com/MishMash-Norway/mishmash-web/blob/main/.pa11yci.json). En enkelt feil stopper sjekken.
- HTML-validering: Nu HTML Checker validerer hver genererte side som HTML5.
- Lenkesjekk: htmlproofer kontrollerer interne lenker i det bygde nettstedet.

Automatiske verktøy finner bare en del av barrierene en person kan møte. Resten avhenger av hvordan innholdet skrives, så bidragsytere bes om å gi bilder tekstalternativer, holde overskriftene i rekkefølge, skrive lenketekst som gir mening alene, og tekste video. De nyeste resultatene finnes på [siden for kjøringer av arbeidsflyten](https://github.com/MishMash-Norway/mishmash-web/actions/workflows/web-tests.yml).

## Kjente begrensninger

- Innebygde videoer fra YouTube har ikke alltid teksting. Åpningsseremonien har nå teksting, og et tospråklig tekstalternativ er utarbeidet. Det forblir upublisert til noen har lest det mot opptaket. Videoen har ikke godkjent synstolking.
- Chat-siden er avhengig av JavaScript og av en ekstern språkmodelltjeneste.
- Grensesnittene under `/ui/` er eksperimentelle og ligger utenfor de automatiske sjekkene.
- Bidragene i [laben](/lab/) er også eksperimenter; hvert av dem sjekkes som alle andre sider, men kan kreve JavaScript, lyd eller pekeredskap, og sier fra om det.
- [Kiosken](/kiosk/), en visning av arrangementer og nyheter som ruller av seg selv på skjermer hos partnerne, er et eksperiment for informasjonsskjermer og ligger utenfor de automatiske sjekkene.

## Fortell oss om en barriere

Hvis du har problemer med å bruke noe på dette nettstedet, skriv til [contact@mishmash.no](mailto:contact@mishmash.no) og fortell hvilken side du var på og hva som skjedde. Vi tar sikte på å svare innen en uke og rette det vi kan.
