# Test 01: a pilot on 45 stars with SPHEREx

| | |
|---|---|
| Idea | 3, colour cutoff |
| Status | done |
| Dates | 16 November 2026 |
| Data | SPHEREx spectral images of detectors 1 and 2 (0.75 to 1.65 micrometres), collections `spherex_dr1` and `spherex_qr3` at IRSA, read from IRSA's public mirror. 44 ordinary stars picked from Gaia DR3 in three parts of the sky, and Boyajian's star |
| Cost | expected: about 1.2 GB read, about 20 minutes; no money. Real: 2.46 GB and about 50 minutes, because half of the first pick turned out too bright and a second pick was added; no money |
| Tool | `cutoff/spectra.py` version 1, `cutoff/step.py`, `cutoff/visits.py`, `cutoff/extra/` (`crowding.py`, `fake_cliffs.py`, `compare_archive_tool.py`) |
| Result in one line | Not a search: a trial of the method. A star's spectrum can be pulled from the images to within 2% of the archive's own tool. A sharp cliff hiding 10% of the light is found again in about 9 stars of 10, one of 5% in about 1 of 5. About 17 million stars over the sky are bright enough, not too bright and uncrowded. |

## 1. Question

Can SPHEREx data show a cliff in a star's colours? How small a cliff, and for how many stars?

## 2. What each reading predicts

| Reading | What the spectrum does |
|---|---|
| A swarm of panels that are see-through beyond their cutoff, hiding a fixed share of the star all the time | The star is dimmer by that share at every wavelength bluer than the cutoff and untouched beyond it: a step in the spectrum. No dip is needed (*Worked out*) |
| An ordinary star | A smooth spectrum at this resolution, apart from broad features that every star of that temperature shares |
| Dust | Dimming that grows smoothly towards the blue |

In this pilot no star is expected to show anything. It measures what a search could see.

## 3. Data

- SPHEREx photographs every star a few hundred times through a filter whose colour changes across the detector, so
  each image gives the star's brightness at one wavelength. No catalogue of star spectra exists yet (*Known*).
- Per star, in detectors 1 and 2: 113 to 172 images (median 115 near the ecliptic, 136 at middle ecliptic
  latitude, 153 in the Kepler field), taken in three visits about half a year apart, from April 2025 to
  October 2026. 6,126 images listed for the 45 stars, 6,001 measured; in 125 the star sat too close to the edge.
- Stars: two picks from Gaia DR3 in three fields (around Boyajian's star; a field far from the Milky Way at RA 190,
  Dec +5; one at middle height at RA 240, Dec +15). Isolated stars only: no neighbour within 30 arcseconds brighter
  than 1% of the star. First pick: two bright stars per temperature class and field, plus a ladder of fainter ones.
  Second pick: eight per field with red magnitude 10.8 to 13. List with Gaia numbers: `cutoff/pilot.txt`.

## 4. Method

**Reading.** An image file is 62 MB. The tool reads only the rows around the star from the picture, its flags and
its variance by byte range (about 0.4 MB and seven requests per image), from the mirror
`nasa-irsa-spherex.s3.amazonaws.com`. The list of images comes from IRSA's image search.

**Measuring.** The sum of a 5 x 5 pixel box (31 arcseconds) around the star's Gaia position, moved by its proper
motion, minus the local background from the ring of pixels around it. 3 x 3 and 7 x 7 sums are kept. The wavelength
comes from the lookup table in each image.

**Searching** (`step.py`). For each trial cutoff from 0.82 to 1.56 micrometres:
brightness = smooth curve (a polynomial of order 4 in the logarithm of the wavelength) x (1 + join, for detector 2)
x (1 - cliff, bluer than the cutoff). The join between the detectors at 1.10 to 1.13 micrometres is left free, so
a sharp cliff between 1.07 and 1.15 cannot be told from it in one star. The uncertainty comes from the scatter of
the images around the fit.

**Fake cliffs.** A known share of the light bluer than a cutoff is taken away in every image of a real star and the
search is run again. The bar: the highest score an untouched star reached, plus half a point.

## 5. Results

### 5.1 The reader is right

- Pixels, flags and variance are identical to the archive's own cutouts of the same images (two images compared).
- Against the archive's Spectrophotometry Tool for Boyajian's star, image by image (150 images): my 5 x 5 sum is
  1.015 times the archive's flux in detector 1 and 1.019 times in detector 2, with a scatter of 0.9% and 1.3%.
  The wavelengths agree to 0.0003 micrometres.
- The archive's tool lists an error of 3.0% per image, of which 0.4% comes from its fit; the rest is a floor it
  adds. Its own spectrum of this star scatters by 2.1% around a smooth curve, mine by 1.8%. Fitting the shape of
  the star's image, as the archive does, gains nothing here over a plain sum.

### 5.2 Which stars can be measured

| Star | Brightness | Scatter of single images |
|---|---|---|
| Brighter than about 100 to 130 mJy (Gaia red magnitude about 10.7) | | not usable: the core of the image overflows the detector. 12 of the 45 |
| Red magnitude 10.6 to 12 | 60 to 130 mJy | 1.4 to 2.0% |
| 13.1 | 15 mJy | 2.3% |
| 14.0 | 6 mJy | 2.8% far from the Milky Way, 5.9% in the crowded Kepler field |
| 14.9 | 3 mJy | 5.0% |

33 stars were usable.

### 5.3 The join, and cliffs that are not cliffs

- Join between detectors 1 and 2: median -2.5% (detector 2 lower), 1.0% from star to star, range -6.1 to +0.8%.
  The archive's own photometry of Boyajian's star shows it too (-2.5 ± 1.0%).
- Strongest apparent cliff in each untouched star, away from the join: score 2.8 at the median, 5.3 at most.
  Depths of 2 to 5% are common. They come from the stars: hydrogen lines near 0.88 micrometres in the hotter
  stars, the brightness bump beyond 1.5 micrometres in cooler ones (5 to 7.5% in K stars), and 14% at 1.51
  micrometres in one red dwarf. A search has to compare each star with stars of its own kind.

### 5.4 What a search would find

27 stars brighter than 15 mJy, bar 5.8. Share of stars in which a sharp fake cliff is found:

| Light hidden | Cutoff 0.87 | 0.95 | 1.00 | 1.05 | 1.20 | 1.30 | 1.40 micrometres |
|---|---|---|---|---|---|---|---|
| 3% | 7% | 0 | 0 | 0 | 0 | 0 | 0 |
| 5% | 37% | 22% | 15% | 7% | 15% | 22% | 19% |
| 8% | 74% | 78% | 78% | 70% | 78% | 85% | 74% |
| 10% | 89% | 89% | 89% | 89% | 96% | 89% | 85% |
| 15% | 89% | 89% | 100% | 100% | 96% | 96% | 96% |
| 20% | 93% | 96% | 100% | 100% | 100% | 100% | 100% |

The depth comes back at 0.97 to 1.01 of what was put in.

### 5.5 Silicon does not make a sharp cliff

Share of the light a sheet of silicon absorbs in one pass (*Worked out* from the measured absorption coefficient
at 300 K):

| Sheet | 0.80 | 0.85 | 0.90 | 0.95 | 1.00 | 1.05 | 1.10 | 1.15 micrometres |
|---|---|---|---|---|---|---|---|---|
| 0.002 mm | 16% | 10% | 6% | 3% | 1% | 0 | 0 | 0 |
| 0.02 mm | 82% | 66% | 46% | 27% | 12% | 3% | 1% | 0 |
| 0.2 mm (an ordinary wafer) | 100% | 100% | 100% | 96% | 72% | 28% | 7% | 1% |

An edge shaped like the 0.2 mm sheet is found in 15% of the stars when it hides 10% of the light, in 78% at 15%,
in 93% at 20%. An edge shaped like the 0.02 mm sheet is so gradual that the smooth curve swallows it
(uncertainty 9% in a typical star).

### 5.6 Between visits

For stars brighter than 10 mJy (48 pairs of visits), the level of a star relative to its smooth curve repeats to
0.8% in detector 1 and 0.9% in detector 2; the difference between the two to 1.2%. A change with a cliff near 1.1
micrometres (detector 1 moves, detector 2 does not) could be seen from a few percent.

### 5.7 Boyajian's star

150 images, three visits (April to June 2025, October to November 2025, May to June 2026). No cliff beyond what
ordinary stars show (strongest 2.4 ± 1.1% at 1.44 micrometres, score 2.2). Between visits: -0.9 ± 0.4% and
+0.3 ± 0.8% in detector 1, 0.0 ± 0.9% and -0.8 ± 1.0% in detector 2. Whether it was dipping at those times we do
not know.

### 5.8 How many stars

- A random draw of 34,569 Gaia DR3 stars brighter than G 16, scaled to the sky: 78 million brighter than G 16,
  37 million than 15, 17 million than 14, 7.5 million than 13.
- Crowding, from every Gaia star in 72 small patches spread over the sky (`extra/crowding.py`). The patches give a
  total 11% below the direct count, so the figures are good to about that.

| Red magnitude | All | Neighbour light within 15 arcseconds under 10% | under 2% |
|---|---|---|---|
| 10.7 to 13 | 10.6 million | 8.0 million | 5.5 million |
| 10.7 to 14 | 26.2 million | 16.6 million | 10.8 million |

- Per square degree, red magnitude 10.7 to 14 and under 10% neighbour light: 131 far from the Milky Way, 212 at
  40 degrees from its plane, 390 at 25, 663 at 15, 740 at 8, 788 at 3.

### 5.9 A dip we missed

ASASSN-24fw lost 98% of its light for eight months and recovered in late May 2025 (*Known*). SPHEREx first
photographed it on 30 September 2025. No star is known to us that was dim during a SPHEREx visit.

## 6. What it rules out, and what it cannot

Nothing about swarms: 45 stars, picked to be ordinary.

What the method cannot see: a cliff between about 1.07 and 1.15 micrometres in one star alone; an edge as gradual
as thin silicon's; stars brighter than red magnitude 10.7, fainter than about 14, or crowded.

## 7. Open points

- The bar rests on 33 stars. A search over many stars will meet rarer kinds of star and needs look-alikes.
- Plain sums match the archive's tool for one star. Not compared for faint or crowded ones.
- Cutoffs redder than 1.65 micrometres need detectors 3 to 6, not read here.

## 8. How to reproduce

    cd cutoff
    ../flarestack/.venv/bin/python spectra.py batch --list pilot.txt --out out_pilot      # 2.5 GB read, about 45 minutes
    ../flarestack/.venv/bin/python spectra.py star --name boyajian --ra 301.5644 --dec 44.4568 --out out_pilot --pm=-10.4,-10.3
    ../flarestack/.venv/bin/python step.py out_pilot --plot
    ../flarestack/.venv/bin/python visits.py out_pilot
    ../flarestack/.venv/bin/python extra/fake_cliffs.py out_pilot
    ../flarestack/.venv/bin/python extra/compare_archive_tool.py out_pilot boyajian
    ../flarestack/.venv/bin/python extra/crowding.py fetch && ../flarestack/.venv/bin/python extra/crowding.py report

The archive tool's table for Boyajian's star is kept in `cutoff/out_pilot/archive_tool/`. It was made through the
tool's job interface, `https://irsa.ipac.caltech.edu/api/spherex/spectrophotometry/async` (parameters
`POINT=ra,dec` and `DETECTOR=D1`, `D2`), which the web form uses; 5 minutes for 153 images.

## 9. Corrections and changes

- The overview had "for silicon the cliff sits at 1.11 micrometres". True for the cutoff itself; the absorption
  fades out over 0.95 to 1.1 micrometres (5.5).
- The overview spoke only of dips. A swarm that is always there needs none (section 2).
- Before the pilot I expected to need the archive's tool, about 4 hours for 20 stars. The reader does a star a minute.

## 10. Sources

- [IRSA, SPHEREx](https://irsa.ipac.caltech.edu/Missions/spherex.html): the images, the data releases, the tools.
- [SPHEREx Spectrophotometry Tool, help page](https://irsa.ipac.caltech.edu/onlinehelp/spherex/spherex/sp.html).
- [SPHEREx data products](https://spherex.caltech.edu/page/data-products): a catalogue of calibrated spectra of
  bright stars is listed for August 2027.
- [Gaia archive](https://gea.esac.esa.int/archive/): star lists and counts (Gaia DR3).
- [PVEducation, optical properties of silicon](https://www.pveducation.org/pvcdrom/materials/optical-properties-of-silicon):
  absorption coefficient at 300 K, after Green and Keevers 1995.
- [Forés-Toribio and others 2025](https://arxiv.org/abs/2507.03080): ASASSN-24fw.
