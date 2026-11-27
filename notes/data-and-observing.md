# How much data is there, and could we observe ourselves?

Written 13 November 2026, after the question: "Why is there so little data? A few thousand stars is nothing."
This note is about idea 1 (flare reflex). It is an assessment, not a test.

## Short answer

There is far more data than we used, and it is public. The few thousand stars are our choice of starting
list. The real bottleneck is different: to test one star it has to be watched without a break, precise to
about a thousandth, for months, until it has thrown a dozen big flares. Only space telescopes built for
planet hunting do that.

## 1. What exists

| Data | Stars | How they are watched | Used by us |
|---|---|---|---|
| TESS, 2-minute data | 232,705 in the first two years alone (*Known*); 65,760 nearby small stars over four years (*Known*) | 27 days at a time; up to a year at a time near the two poles of its sky | 13,510 stars: the flare catalogue built from the first 30 sectors |
| TESS, full-frame images | millions: one pipeline made light curves for 9.1 million stars in a single year, another makes about 3 million per sector (*Known*) | every 30 minutes at first, every 10 minutes from sector 27, every 200 seconds since sector 56 (*Known*) | no; the tool cannot read these files yet |
| Kepler | over 200,000; 3,420 flare stars with 162,262 flares (*Known*) | one patch of sky for 4 years without a break, every 30 minutes, with about 80 times more light per star than TESS (*Worked out* from the mirror sizes) | one star, GJ 1243 |
| PLATO | over 200,000 planned (*Known*) | years without a break | launch planned for April 2027 (*Known*) |
| Hubble, JWST | a few dozen flare stars | hours at a time, Hubble interrupted every orbit | no use for this test |
| Surveys from the ground | many | nights only, weather permitting | no use for a step that lasts hours |

Nobody is withholding anything. The archives are open and need no account.

## 2. Why so few stars are testable all the same

- A star needs at least 12 big flares, each with clean hours before and after it. In our run 1,723 of 3,169
  stars got there.
- Most TESS stars are watched for one 27-day stretch. About 65% of the stars of the first two years were seen
  in a single sector (*Known*). One stretch rarely holds a dozen big flares.
- Only the two zones near the poles of TESS's sky (about 2% of the sky, *Worked out*) and the Kepler patch get
  months to years.

*Guess:* with everything that exists today, on the order of 10,000 stars could be tested, against the 1,723
done and perhaps 600 more from the batch now running. Still a tiny sample of the sky.

## 3. More from data that already exist

In order of value for the effort:

1. **Kepler flare stars.** 3,420 stars with 47 flares each on average, four unbroken years, far better
   precision. The sampling of 30 minutes is too coarse to time a short flare, but the step lasts hours. The
   tool already reads Kepler files; the flare finder needs a version for 30-minute data. *Guess:* about 17 GB
   and a day of work. This could push the smallest step that can be found well below 0.1%.
2. **TESS full-frame light curves for the three flagged stars.** 2, 6 and 8 unused sectors; see
   [test 03](idea-1-flare-reflex/test-03-three-flagged-stars.md), section 5.9.
3. **TESS full-frame light curves for flare stars near the poles of its sky**, where stars are watched for up
   to a year. Needs a reader for those files and a list of stars.
4. **Newer flare catalogues.** Ours stops at sector 30; TESS is near sector 100. Started on 14 November as
   [test 07](idea-1-flare-reflex/test-07-tess-second-catalogue.md): 6,896 stars of the Seli and others 2025
   catalogue (sectors 1 to 69) are not in our list.

Hubble cannot help: it looks at one target for a short time and the Earth blocks its view every orbit.

## 4. Our own telescope, under 100,000 zł

### What it cannot do

Find new stars. From the ground the daytime and the cloudy nights are lost. From Poland about one hour in ten
is usable (*Worked out*: about 2,800 dark hours a year, about 30% of them clear). TIC 270491761 throws 31 big
flares a year; we would catch about 3, and about 2 with three clear hours after the flare. TESS already has 12.

### What it can do that TESS cannot: colour

TESS sees one broad red band. The test that would settle a flagged star is the colour of the extra light:

- an afterglow is hotter than the star, so in blue light it stands out far more;
- starlight that is merely no longer blocked has the star's own colour, so it is +0.2% in every colour.

*Worked out*, star and glow treated as ideal glowing bodies: an extra +0.2% in TESS's red band becomes +2.1% in
blue (470 nm) for a 10,000 K glow, +1.3% for 7,000 K, +0.8% for 5,500 K. Real red dwarfs are even fainter in
blue than an ideal body, so the true numbers are larger.

So the question becomes: in the hours after a big flare, is the star about 1% to 2% or more brighter in blue,
or not at all? That is a far easier measurement than 0.2%.

### The targets

| | From central Poland |
|---|---|
| TIC 270491761 | never sets; 30° to 74° above the horizon |
| TIC 159510452 | never sets; 44° to 61° |
| TIC 176980970 | never rises |

The two northern stars are 14° apart, so one telescope cannot watch both at once.

### What is needed (*Worked out*, rough)

- A 25 to 35 cm telescope on a tracking mount, a cooled black-and-white camera, a blue and a red filter taken
  in turn.
- In red the stars are magnitude 12.5 to 12.9: about 0.3% noise per one-minute picture.
- In blue they are about magnitude 15.6 to 16: about 1% per two-minute picture under a suburban sky, about
  0.4% per half hour. A blue excess of 1% lasting two hours would show at about 5 times the noise; 2% would be
  obvious.
- Flares themselves are easy in blue: a flare of 6.5% in TESS's band more than doubles the star in blue.

### Cost sketch

| Item | Price | Source |
|---|---|---|
| Mount, Sky-Watcher EQ8-R PRO head | 18,359 zł | shop price found |
| Telescope tube, 25 to 30 cm mirror | 5,000 to 15,000 zł | a 30 cm Dobson costs 5,599 zł; tubes for photography cost more (*Guess*) |
| Cooled black-and-white camera | up to about 13,000 zł (3,072 euro for a large-sensor model); a smaller one would do | shop price found; the smaller model is a *Guess* |
| Filter wheel and two filters | 4,000 to 6,000 zł | *Guess* |
| Guiding, focuser, small computer, cables | 5,000 to 8,000 zł | *Guess* |
| Shelter that opens by itself, pier, weather sensor | 10,000 to 25,000 zł | *Guess* |
| **Together** | **about 50,000 to 85,000 zł** | |

Two smaller sets, one per star, fit the same budget if a lighter mount is used (*Guess*).

Instead of a shelter in Poland: a rented pier under a clear sky in Spain, about 200 to 400 euro a month
(one unverified figure). About twice as many usable hours.

### What it would yield (*Worked out*, rough)

| Site | Usable share of the year | Big flares caught per star per year | With three clear hours after |
|---|---|---|---|
| Poland | about 10% | 3 to 4 | about 2 |
| Spain | about 22% | 7 to 9 | 4 to 6 |

Four or five well-covered big flares per star should be enough for the colour test, so one to two seasons.

### Before buying anything

1. Rent a remote telescope for a few nights, or ask a university observatory or the amateur network, to check
   that the blue precision is really reached on these faint stars.
2. Do steps 1 and 2 of section 3 first. They are free, and they may settle the stars without a telescope.

## 5. Sources

- [Variability catalogue of TESS's first two years](https://arxiv.org/pdf/2208.11721): 232,705 stars at
  2-minute sampling.
- [Bouma and others 2024](https://arxiv.org/abs/2309.06471): 65,760 nearby small stars with TESS 2-minute data.
- [Quick-Look Pipeline at MAST](https://archive.stsci.edu/hlsp/qlp): full-frame light curves for stars brighter
  than TESS magnitude 13.5; 9.1 million stars in one year; 200-second images since sector 56.
- [TESS-Gaia Light Curves](https://ar5iv.labs.arxiv.org/html/2301.03704): about 3 million stars per sector down
  to magnitude 16; image sampling of 30 and 10 minutes and 200 seconds.
- [Yang and Liu 2019](https://export.arxiv.org/abs/1903.01056v1): 3,420 flare stars and 162,262 flares in
  Kepler's 30-minute data.
- [ESA's PLATO page](https://www.esa.int/Science_Exploration/Space_Science/PLATO): launch planned for April
  2027, over 200,000 stars.
- [ExoClock](https://arxiv.org/pdf/2012.07478): 180 mostly amateur telescopes of 15 cm to 1 m that time planet
  transits, as evidence that small telescopes do useful brightness measurements. The search found no
  precision figure for them, so the noise numbers above are our own estimates.
- [teleskopy.pl](https://teleskopy.pl/): Sky-Watcher EQ8-R PRO head, 18,359 zł.
- [Shelyak](https://shelyak.com/produit/camera-zwo-asi-2600-mm-pro/?lang=en): ZWO ASI 2600 MM Pro camera,
  3,072 euro.
- [kb.pl price list](https://kb.pl/ceny/hobby/ceny-teleskopow-zobacz-ile-kosztuja-profesjonalne-i-amatorskie-teleskopy/):
  Sky-Watcher 12-inch Dobson, 5,599 zł.
- [A cost overview of hosted telescopes](https://openastrodocs.pages.dev/NewOpenAstro/Tech/Hardware%20Cost%20Analysis/Telescope%20Tiers%20and%20Costs):
  about 200 to 400 euro a month for a pier in Spain. Secondary source, not checked with a provider.
- Not looked up: the number of clear nights in Poland and Spain, the stars' blue magnitudes (estimated from
  their catalogue brightness in yellow light, 14.8 and 15.2), and the telescopes run by Polish universities.
