# DESIGN.md — how the page is built

## Canvas and grid

1024 by 1024, cream paper (#F7F2E7). The page is eleven horizontal
bands, top to bottom:

| Band | Height | Contents |
| --- | --- | --- |
| Masthead | 78 | Black band, title, date, story count |
| Markets | 38 | 8 tickers with price and change |
| Regions | 26 | 8 coloured regions with counts |
| Features | 200 | Stories 1-3, drawn scenes |
| Numbers | 60 | 7 big numbers |
| UTC | 26 | 7 time stamps |
| Grid | 190 | Stories 4-13, 5 columns x 2 rows |
| Map | 150 | Real Earth map, 13 pins, legend |
| Briefs | 190 | Stories 14-36, 2 columns |
| How sure | 18 | Certainty legend |
| Date check | 48 | Red-framed exclusions |

## Type

- Masthead title: DejaVu Serif Bold 34, white on black.
- Edition date: DejaVu Serif Bold 19, gold.
- Feature headlines: DejaVu Serif Bold 17.
- Grid headlines: DejaVu Serif Bold 12.
- Body and briefs: DejaVu Sans 10-11.
- Numbers: DejaVu Sans Bold 24, each in its own colour.
- Labels: DejaVu Sans Bold 10-13, uppercase.

No font is shrunk to fit more stories. The 300px test (the page
scaled to 300 by 300) keeps the masthead, the big numbers, the
feature headlines and the section structure readable.

## Scenes

The thirteen pinned stories each get a drawn scene, and every scene
carries data inside the picture:

- Airstrike: jet silhouette, explosion, smoke, callout "21 dead,
  5 children".
- Election (Taiwan): bar chart KMT 11 / DPP 10 / IND 1, ballot box,
  "22 seats".
- Election (Spain): bar chart PP 31 / VOX 18, ballot box,
  "350 seats".
- Blast: starburst, debris, "10 dead, 110 hurt".
- Tanker: ship, flame, "2 tankers hit mines".
- Drone: quadcopter, flight path, target, "10 killed, 7 in Nizhyn".
- Quake: seismograph trace, cracked ground, "5.0, 15.8m felt it".
- Missile: rocket, dotted arc, intercept burst.
- Tennis: court, ball, scoreboard "ESP 2-0".
- Politics: podium, flags, rotation arrows.
- Parade: balloon, confetti, crowd, "100th parade, 2 days late".
- Cyber: warning triangle, lock, "DWP portals offline".
- Football: pitch, ball, goal, scoreboard "BRE 4-0".

Scenes are drawn programmatically with Pillow vectors. No photos.

## The map

A real Earth map, not a decorative shape. `render.py` embeds a
landmass dataset: thirteen polygons of (lon, lat) points covering
North America, Greenland, South America, Africa, Eurasia, the UK,
Japan, Australia, New Zealand, Madagascar, Sumatra, Borneo and New
Guinea, projected equirectangularly onto the map box. Thirteen red
pins mark stories 1-13; where pins would collide (London and
Manchester, Madrid and London, Nizhyn, Khasab) the pin is nudged with
a thin leader line to its true position. The legend sits beside the
map, near the middle of the section: red number, country in its own
colour, then the city in black.

## Colour rules (locked)

- Pin numbers 1-13 and brief numbers 14-36 are red.
- All thirteen pins are red.
- In the legend, the country comes first, in its country colour;
  the city is black.
- In the briefs, each line starts with a mini flag (stripes of the
  country's flag colours) after the red number, then the country
  name in its country colour.
- Certainty badges: CONFIRMED green, OFFICIAL blue, REPORTED amber,
  CLAIM red.

## Markets

Eight tickers in one row: name on the first line, price and change
on the second, with a green up-triangle or a red down-triangle.
Weekend rule: stocks, gold and oil carry the Friday 27 November
close and are labelled "27 Nov"; crypto carries the end of Sunday
29 November. The regions strip repeats the note in short form.

## What changed since 28 November

- The election scene now reads its bars from the story data, so
  Spain's chart shows PP and Vox instead of reusing Taiwan's bars.
- Feature summaries are capped so they cannot run into the numbers
  strip; grid summaries are capped at three lines.
- The regions strip shortens long region names on display so the
  markets date note fits beside them.
- The UTC strip cuts event labels at word boundaries instead of
  mid-word.
- Grid footers use short country names (UK, USA, Saudi) so the
  certainty badge never overlaps the text.
