# poe2-price-feed

PoE2 "Conquerors of Wraeclast" league prices, fetched from [poe.ninja](https://poe.ninja) once an hour by a GitHub Action
and published as one small file on the `data` branch:

https://raw.githubusercontent.com/tebiri-lab/poe2-price-feed/data/prices.json

Used by a personal Windows item checker, so desktop clients read this file instead of calling poe.ninja directly
(as poe.ninja's API guidelines ask). Values are in divine orbs; `exPerDiv` gives exalted orbs per divine.
Prices come from poe.ninja and may differ from the live trade site.
