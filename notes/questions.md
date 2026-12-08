# Questions from the project owner that are not tests

Answers worked out in a session, kept here so that they do not live only in a chat or an email. Labels as
everywhere: *Known* (a source that was opened), *Worked out* (our own rough number), *Guess*.

## 1. Does the panels' own orbital speed make dodging a flare pointless? (20 November 2026)

**The question.** The panels circle their star so fast that they would catch the flare's damaging particles
anyway. So why would anyone bother to turn them? The analysis below was also emailed to the owner in the night
of 19 to 20 November.

**Short answer.** The orbital speed is not what makes the particles dangerous, and a panel can be edge-on to
the star and to its own motion at once. But turning protects against two of the three things a flare throws,
not against the third. The best reason to bother may be a different one: keeping the swarm's orbits in order.

**The speeds.**

| What | Speed | |
|---|---|---|
| Panels around a small red star (0.2 Suns), from room temperature (0.086 of Earth's distance) to 330 °C (0.0215) | 45 to 91 km/s | *Worked out* |
| Panels around a Sun-like star at 0.3 of Earth's distance | 54 km/s | *Worked out* |
| Parker Solar Probe at its closest to the Sun | about 190 km/s | secondary sources, not checked at NASA |
| The gas cloud a flare throws out | under 250 to nearly 3,000 km/s | *Known*, NOAA |
| The fast protons of a flare, 1 to 100 MeV | 14,000 to 128,000 km/s | *Worked out* |

**1. The orbital speed adds little** (*Worked out*). Seen from the panel, the cloud comes from a direction
turned by the angle whose tangent is orbital speed over cloud speed: 1 to 17 degrees. A sheet that lies in
the plane of its orbit is edge-on to the star and to its own motion, so it does not sweep the cloud up. A
sheet turned edge-on to the star but facing forward along its orbit still catches a share of the cloud equal
to orbital speed over cloud speed: 3 to 30%, at grazing angles and with the cloud's full energy (0.5 to 47 keV
per proton for 300 to 3,000 km/s). So the owner's point holds for the wrong orientation.

**2. What turning achieves, hazard by hazard** (*Worked out*, rough).

- *The flash.* It comes straight from the star. A sheet through the line to the star's centre still sees half
  of the star's disc at grazing angles on each face: 0.21 times the star's angular radius of the full light.
  That is a cut of 30 times at 7 star radii and of about 300 times at 0.3 of Earth's distance from a Sun-like
  star.
- *The gas cloud.* Cut to a few percent: the cloud is hot, so its particles also move sideways (40 to 130
  km/s for 100,000 to a million kelvin, against 500 to 2,000 km/s of flow), and the flow is not exactly radial.
- *The fast protons.* Not cut. Within minutes they come from all sides, and they pass through a thin sheet
  whichever way it faces. On the SOHO spacecraft, proton storms caused about 40% of all the wear on the solar
  panels in 17 years (*Known*, Curdt and Fleck 2015).

**3. So why bother?**

- Against: the worst damage cannot be dodged; a panel faces the star's ordinary wind all year anyway;
  builders could harden or replace panels. This is why the page gave "would builders really do it" 20% at
  most (35% since 20 November 2026, the upper end of my range of 15 to 35%; the weighing is in [idea 1's README](idea-1-flare-reflex/README.md)).
- For: turning is cheap, and people already do versions of it. In February 2022 SpaceX put 49 freshly
  launched Starlink satellites into a safe mode in which they flew "like a sheet of paper", edge-on, to cut
  drag after a storm had thickened the upper air; up to 40 were lost anyway (*Known*, Space.com quoting
  SpaceX). Parker Solar Probe pulls almost all of its solar panels into the shadow of its heat shield near
  the Sun (*Known*, NASA).
- One more reason, from question 2 below (*Worked out*, rough; not found in a paper, not searched for). A
  flare's cloud shoves a thin panel: about 1 m/s for 1 kg per square metre, about 1 km/s for a sail of 1 g
  per square metre ([test 03 of idea 1](idea-1-flare-reflex/test-03-three-flagged-stars.md), 5.8). A swarm
  that avoids collisions keeps its panels in rings, one ring per orbit. For a swarm that blocks 0.15% of a
  small red star with panels 1 km wide that is about 39,000 rings, 33 km apart if they are spread over a tenth
  of the orbit's radius. A shove of 1 m/s makes a panel swing in and out by about 280 km on every orbit. If
  the cloud hits only part of the swarm, rings are pushed into each other. Turning edge-on cuts the shove as
  much as it cuts the cloud. So the reflex may be less about saving a panel's surface than about keeping the
  swarm from grinding itself up. Lacki 2025 names the star's variability, starspots among it, as a source of
  disorder in a swarm's orbits (*Known*); flares are our addition.

**4. What it changes for the search.** Nothing in what we look for. A swarm that dodges the shove rather than
the flash would turn when the cloud arrives, 1 to 9 hours after the flare for panels at room temperature
around a small red star. The search looks at the hours after the flare has faded, which covers both.

## 2. Would a swarm destroy itself in a chain of collisions, what design avoids that, and does the design change how to look for it? (20 November 2026)

**The question.** A damaged satellite on a shared orbit could start a chain reaction. So a swarm would more
likely use many different orbits. What is the best design against mass destruction, and does it open new ways
to detect a swarm or change what our four ideas should look for?

**Short answer.** The problem is real and published, and the answer is the reverse of "many different
orbits". Orbits that cross are what starts the chain. The design that lasts is many orbits that never cross:
circular rings, one per distance from the star, each tilted a little more than the one inside it. It opens no
new way of detecting a swarm that we can see, and it changes little in what our four ideas look for. It does
strengthen two of our assumptions.

**What is known** ([Lacki 2025](https://arxiv.org/abs/2504.21151), read on 20 November):

- A swarm on random orbits grinds itself down in about one orbital period divided by the share of the star it
  covers. With our numbers (*Worked out*): a swarm covering 1% at 0.3 of Earth's distance from a Sun-like star
  lasts 16 years, one covering 0.15% lasts 110 years; around a small red star 6 and 38 years.
- A swarm built to last has circular orbits in belts, with the tilt of the belts changing gradually with
  distance from the star, so that neighbours move almost side by side. Most of the space must stay empty.
- The belts still need all tilts, because the swarm is to catch light going in all directions. So if order is
  lost, the collisions are fast, and the grinding then runs away quickly.
- Planets and companion stars disturb the order within some millions of years or less; a planet like Jupiter
  would destroy a swarm at Earth's place in a few hundred thousand years. Light pressure and the star's own
  variability disturb it too. Without upkeep a swarm does not last; with upkeep, the push of starlight alone
  is enough to correct the orbits.
- The longest-lived swarms sit around single stars with nothing else in the system, very close in or very far
  out. The zone where planets are habitable may be among the least likely places.
- What is left of an abandoned swarm is dust.

**What it means for looking** (*Worked out* or *Guess*; none of it checked for novelty):

- *How much light we see blocked.* For rings tilted about one common axis, an observer at angle θ from that
  axis sees 0.64 / sin θ times the share of the star the swarm covers: 0.64 to 1.3 times for most directions,
  more close to the axis (*Worked out*). So "the share we see blocked is about the share covered" still holds.
- *Steadier light.* Evenly filled rings dim the star by a fixed amount. There is no flicker to look for. None
  of our four ideas relies on flicker.
- *Idea 1, the flare reflex.* The motive gets stronger: see question 1, the shove. And a swarm that needs
  upkeep to exist is a controlled swarm, which is what the reflex assumes.
- *Idea 2, the sunlit corridor.* A swarm inside the orbit of an inhabited planet is in one of the least stable
  places, so it must be maintained; builders who live next to it can do that. The lane keeps its shape: it is
  the cone between the star and the planet whatever the orbits inside it are. The odds that builders would
  have such a swarm at all go down a little (*Guess*).
- *Ideas 3 and 4.* Unchanged. Close-in swarms, which idea 4 needs, are among the stable ones.
- *A new way?* Each ring has its own orbital period, so a gap or a dense stretch in a ring would repeat
  strictly, and the periods of neighbouring rings would follow from their distances. That is a faint,
  planet-like signal many times over. We do not see how to tell it from many small planets or from noise, and
  did not pursue it (*Guess*).

Since 20 November 2026 (page version 45) the first animation of the page shows three shapes side by side: the
loose cloud of crossing orbits, rings that never cross, and one flat belt, each seen at a slant or edge-on.

## 3. Does the step have to be the same after every flare, and would only part of the swarm react? (30 November 2026)

**The question.** The owner: "Should we assume that the step would be each time the same? I wonder if flares
or what follows can have different shape and would it make sense to reflex a subset of the swarm?" With it a
request to confirm an earlier statement, remembered as: the particles come from all directions and reach the
whole swarm, perhaps because stars are so large.

**Short answer.** No. "The same step every time" is the simplest version of the idea and the one the search
tested. It is not the only sensible one, and a reflex of only the panels in danger makes good sense against
the gas cloud. Such versions would look different from here, and the search is weak for one and blind for the
other. For the star that came closest, the record fits a step after most or all of its flares. A high-level
answer: one rough check was run, nothing was searched again.

**The earlier statement, set right.** These notes say that fast protons "come from all sides" (idea 1
[README](idea-1-flare-reflex/README.md); [test 03](idea-1-flare-reflex/test-03-three-flagged-stars.md), 5.8).
That is meant at each panel: the protons follow the star's magnetic field and are scattered on the way, so
they reach a panel from every direction, and turning it does not help. It has nothing to do with the size of
the star, and it does not say that the whole swarm gets the same dose.

**What a flare sends, and who gets it.**

| | Who is hit | When | Does turning help? |
|---|---|---|---|
| The flash: light, heat, X-rays | every panel that can see the flare's place on the star, about half the swarm; the star itself hides it from the rest (*Worked out*: the flare is a spot on a ball, and the swarm is many star-widths out) | at once | yes, but the flash is harmless (test 03) |
| Fast protons | on the Sun a wide part of the space around it, unevenly (*not looked up*, from memory); from all sides at each panel | minutes later, for hours to days (*Known*, NOAA) | no |
| The gas cloud | only the panels inside its cone; on the Sun some tens of degrees wide, the biggest far wider (*not looked up*, from memory) | hours later. Not after every flare: in a simulation a strong magnetic field holds the cloud of a weaker flare back (*Known*, [Alvarado-Gómez and others 2018](https://arxiv.org/abs/1806.02828), cited in the paper) | yes |

The flares we see on these stars differ more than 100-fold in size (test 03, 5.8) and sit at different places
on the star.

**Would a reflex of part of the swarm make sense?** Yes, against the cloud (*Guess*, as everything about
builders). The cloud is the one hazard a turn dodges, and it meets only the panels in its cone. A turn of the
whole swarm gives up the whole harvest for the hours of the hold; turning only the panels in the cloud's path
keeps most of it.

**What the versions would look like from here.** We see only the panels in front of the star.

| Version | What the light does | How the search stands |
|---|---|---|
| All or nothing (the paper's) | the same step after every big flare | tested: no star passes all checks |
| By sector: only the panels in the cloud's cone turn | a full step after the flares whose cloud is aimed at us, none after the others. For cones 60° to 120° wide that is 13% to 50% of the flares on the side we see, 25% to 75% if flares are counted by how bright they look from here (*Worked out*, `flarestack/extra/subset_check.py`) | weaker: the stack shows the step times that share, and the checks on the two halves of the flares can fail by chance |
| Graded: a bigger flare turns more panels, or holds them longer | a step that grows with the flare, or that ends at a different time after each flare | blind. Growing with the flare is how nature's afterglow behaves, and "the same height after smaller and larger flares" is the search's one handle to tell a step from afterglow; four stars of the final search were dropped on it. Both readings predict the same, so this is **not settled**, and one colour of light cannot settle it. Two colours at once, or the drop in infrared, could (signatures 3 and 4 of the paper) |

**The star that came closest** (*Worked out*, rough). The 14 big flares of TIC 176980970 scatter no more than
noise alone gives (paper, Table 5: chi-square 13.4 for 13 degrees of freedom). A simple simulation (Monte
Carlo, the standard way to ask how often chance gives a result; the same noise taken for every flare, trials
kept when their average matches the observed one): with a step after every flare, so small a scatter turns up
in 59% of trials; after three flares in four, 29%; after half, 4%; after a third or fewer, under 0.2%. So a
step after only a few of its flares does not fit this star; a step after most or all of them does. Its extra
light also does not grow with the size of the flare over a tenfold range, though the data prefer that only by
about two standard errors (paper, section 6).

**Not done.** The paper's limitations say that a step with a varying delay or length is found less often. The
sector and graded versions are not named there or on the page.

## 4. Would a swarm give up part of itself after a flare? (30 November 2026)

**The question.** The owner: "other reflex configurations, for example scarification of swarm subset, in order
to avoid chain reaction. The ones that are assured of destruction could deorbit and be destroyed in a safe
orbit to the rest of the swarm".

**Short answer.** It makes engineering sense, and operators of our own satellites do it. In the star's light
it would leave a far weaker mark than the reflex: a lasting change, not a step that ends. The search could not
have seen it, and on stars that flare often it would have to be much too small to see. A high-level answer;
nothing was tested.

- **It fits the published problem** (*Known*, question 2 above). A chain of collisions starts where orbits
  cross, and a panel that can no longer steer is what crosses them. A panel that has taken a killing dose
  should leave while it still can.
- **We do it ourselves** (*Known*). In the storm of February 2022 up to 40 of 49 new Starlink satellites could
  not climb out of their low first orbit. They fell back and burned up, which by SpaceX's statement made no
  debris and no risk to other satellites
  ([Space.com](https://www.space.com/spacex-starlink-satellites-lost-geomagnetic-storm), opened again on 30
  November). Satellites much higher up are moved to a parking orbit at the end of their life (*not looked up*,
  from memory).
- **What it would look like** (*Worked out*, then *Guess*). One-way: the star gets brighter by the share of
  panels lost and stays so until they are replaced. With the push of starlight alone, leaving an orbit takes
  days to months, so a slow drift is more likely than a step (*Guess*).
- **Too small or too rare to see** (*Worked out*). TIC 176980970 has 14 big flares in its TESS record. If each
  cost for good the panels behind its step (0.13 to 0.16% of the star's light), the 14 would use up panels
  that block 1.8 to 2.2% of the star, more than the 0.15 to 1% these notes take for a whole swarm. On a star
  that flares this often the loss per flare has to be far below what we can see. Such stars also deliver
  thousands of worst-solar-storm doses of protons a year (test 03, 5.8), so panels there must be built to take
  them. Giving up panels suits calm stars with rare giant flares better, and there it is a single event:
  nothing to stack, and no way to work out the luck.
- **A weak fingerprint.** A lasting change of brightness after a flare is also what a changing group of
  starspots gives (*Guess*, not looked up). And the search removes lasting changes by its design: the level of
  each flare is fixed from stretches before and after it, and the search asks for light that comes back.
- **Neither of the two stars looks like this.** Their extra light is gone after 7.5 and 5 hours.
- **A layer that takes the hit for the rest does not work** (*Worked out*). A thin swarm covers 1% of the sky
  or less, so no layer shades the next one from the cloud, and protons come from all sides.

**Not done.** No test. One could compare the star's level in the days before and after big flares on slowly
turning stars, with flare-free times as the control; the brightness records would have to be read again.

## 5. Is the step there after the small flares too, only hidden in the noise? (30 November 2026)

The owner's reading of section 3: the step "would be there for all the flares, likely, but in the smaller
ones, it would be hidden in the noise while it is only visible in the bigger ones", and "that sentence would
be fair to add to the paper". Also asked: is anything worth running again for the paper, and should the paper
be extended. (The owner's reading of section 4, "could be possible, but if that happens, then we have no way
of detecting it", is right for this search and for any search of this kind.)

**Short answer.** Not as a step of the same size: after the small flares the record is quieter, not noisier,
and a step of that size is missing there. As a step that grows with the flare: yes, that fits what is seen,
and the paper does not say it yet. A search that lets such a step through flags no star either.

### The same step, hidden in the noise? No

*Known*, test 03 section 5.2, for TIC 176980970. The measure is the light in the hours of the step minus the
light in the three hours after it.

| | |
|---|---|
| The 14 big flares | +2,014 ± 416 ppm |
| The 42 smaller flares | −72 ± 240 ppm |
| A step of the flagged size would show in the smaller flares as | +1,118 ppm |
| They fall short of that by | 4.9 sigma |

There are three times as many small flares, so their average is the quieter of the two. A step of the same
size would stand out in it clearly.

In the search itself (*Worked out*, from the code): the two halves of a star's flares hold the same number of
flares, so the noise is about the same in both. And a planted step has to pass the same check ("both halves
score at least 2"), so real steps that noise would hide in one half are already counted in the paper's limits.

One of the four stars dropped on this check does look like the owner's sentence: KIC 11666309. Its fitted
height is about the same after the smaller and the larger half of its flares (765 and 607 ppm), but the
smaller half scores 0.4 and the larger 5.1. It fails the date check as well (nothing after the earlier half
of its flares, 1,394 ppm after the later half), so it is not a case. Why the smaller half scores so low at the
same height was not looked into.

### A step that grows with the flare, too small to see after small ones? It fits

- In proportion to flare energy the step after the small flares would be about +296 ppm. Measured: −72 ± 240.
  The two are 1.5 sigma apart (*Known*, test 03).
- Against steady growth (*Known*, test 14): among the 14 big flares, which differ tenfold in energy, the extra
  light does not grow. One height for all fits better than growth in proportion, by about 2 sigma. So a switch
  ("nothing below some flare size, the full step above it") fits a little better than steady growth. Growth
  that levels off once every panel in front of the star has turned would fit as well (*Guess*).
- The idea's side has a reason for a switch: on this star only the largest flares may send a gas cloud outward
  at all (Alvarado-Gómez et al. 2018, cited in the paper).
- The price: growing with the flare is what nature's afterglow does. A reflex that grows with the flare cannot
  be told from it in one colour of light. **Not settled.**

### New check: the final search without the "same height" check

*Worked out*, `flarestack/extra/graded_check.py`, from saved tables only (seconds; nothing fitted again,
nothing downloaded). The 400 simulated searches of test 13 kept, for every simulated star, which checks it
passed. The pass mark is set the way the paper sets it (the score that a star passing the remaining checks
reaches in 5% of the simulated searches; simulated searches are a Monte Carlo calculation, the standard way to
ask how often chance alone gives a result).

| | TESS | Kepler |
|---|---|---|
| Pass mark with all five checks (the paper's own, reproduced) | 9.2 | 8.3 |
| Pass mark without the energy check | 10.7 | 8.8 |
| Real stars above that | 0 | 0 |
| Real stars scoring 7 or more without the energy check | 2 | 0 |
| Simulated afterglows give, per search | 1.1 | 0.6 |

The closest is TIC 150188736: score 9.36, 33 flares, 355 ppm until 8.0 hours; 160 ppm after the smaller half
of its flares and 419 ppm after the larger. It passes the four other checks. Simulated afterglows alone give
a star scoring as high or higher, and passing those four checks, in 11% of searches. The second is TIC
201792346 (score 7.83; 1,283 and 3,724 ppm). The other three stars that the final search dropped on the energy
check fail the date check too.

What each reading predicts. A reflex that grows with the flare: stars above the pass mark that are level,
repeat by date and are higher after larger flares. Afterglows alone: the same kind of star, about as many as
simulated. Seen: none above the pass mark, two above 7 where 1.1 are expected. **No star is flagged, and this
is neither for nor against a growing reflex.** The search has little power for it: without the energy check it
leans only on the level shape and the abrupt end.

Limits of the check: as in the paper, the simulated afterglows are fitted to the same flares they are compared
with; the halves were worked out only for simulated scores of 4.5 or more.

### What is worth running again for the paper

| | What it could change | Cost | State |
|---|---|---|---|
| The search without the energy check | whether a growing reflex was thrown out with the afterglows | seconds | done: no star |
| Planted steps that differ from flare to flare (after half of the flares; lengths that vary) | what the limits cover: today, the same step after every big flare | machine: about 1.5 hours. AI: one sitting | not run; the owner's word |
| TIC 404012623 looked at again (above the pass mark, 10 flares, step-like, not vetted) | one line of the results | a download of about 10 MB (4 files; my estimate). AI: about 8 points | the owner's word |
| TIC 176980970 in raw brightness with positions | the case of that star | a download of about 80 MB | the owner's word (asked before) |
| The search without the half-turn rule | nothing: the rule decides no star | 1.5 hours | not needed |

### Should the paper grow?

By about 150 words in five places, no new section (*my view*): the prediction says that all-or-nothing is the
simplest form and names the two others; the results get two sentences with the check above; the star's small
flares get the third reading; the limitations say that a step after only some flares is diluted and a growing
one is rejected by design; one sentence says that giving up panels is a lasting change, which this search
removes.

**Done the same evening** (20:05 to 20:08): about 200 words, not 150; the paper is still 18 pages. The list of
places is the last section of `paper/review-notes.md`. The reruns in the table above are not started.

## 6. What would settle it, how large a swarm could hide, and does this bear on the Fermi paradox? (1 December 2026)

The owner asked (23:40): could the paper on idea 1 explain what would be needed for the question to be solved,
and put its result in perspective: today's telescopes and data could hide very large structures, "millions or
billions of satellites circling their own star"; perhaps telescopes now planned close that gap in part; and, on
the Fermi paradox, if our measurements can miss such structures, "then perhaps the equation should be altered
with an extra parameter". "Not sure if such speculation even belongs to such a paper."

**Short answer.** The paper had half of it: how the one open star could be tested, and one sentence that its
limits concern only very large structures. It did not say how large a swarm passes unseen in everyday terms,
which planned telescopes help, or what the result means for the Fermi paradox. That is now in the paper, as
numbers and one cited sentence, not as speculation. A new factor for the equation is not proposed there: the
factor exists already under another name, and the paper measures it for its own search.

### How large a swarm could hide

All *Worked out* from numbers the paper already had (star of 0.42 times the Sun's radius, face 268 billion km²).

| | Panels in front of the star | Share of the star's face |
|---|---|---|
| The smallest step the search was tested with (0.05%); found in a third of the Kepler stars at best, in 4% of the TESS stars | 134 million km², the Earth's own disc (1.05 times); 1.3 trillion panels of 100 m² | 500 parts per million |
| The whole belt behind that step, at 2.2 to 24 million km | 30 to 330 times as much: 8 to 86 times the Earth's whole surface | |
| A billion panels of 100 m² | 100,000 km² | 0.37 parts per million, 1,340 times below the smallest step tested (0.07 in front of the Sun) |
| A million panels of 100 m² | 100 km² | 0.0004 parts per million |

- So "millions or billions of satellites" is, if anything, too small a picture of what could hide: a billion
  panels, a thousand times the million satellites of SpaceX's filing of January 2026 (on the page), change the
  star's light by less than half a millionth when they turn. The fade after a large flare is 400 to 800 parts
  per million for hours (the paper's section 5.1), so nothing of that size can be seen this way.
- The second reason is the chain of conditions. A swarm is flagged only if its belt crosses the star's face as
  seen from here, if it reacts to flares by turning, and if the step is then found. For a belt at 24 million km
  with a step of 0.2% lasting 3 hours: 1.2% times 39% is 0.48%, one star in 200. Up to a third of the testable
  TESS flare stars (32%) could have such a belt with none flagged; at 2.2 million km the figures are 5.2% and 3%.

### What would settle it

- **The open star, TIC 176980970.** 16 new big flares separate a step from a fade at two sigma, 36 at three
  (test 14). With TESS at its past share of time on the star: 8 and 19 years. Under a telescope that stares:
  2.8 and 6.4 years (*Worked out*; 14 flares in 903 days of data).
- **PLATO** (ESA). *Known*: 26 cameras of 12 cm, 24 of them in white light; one field watched for at least two
  years without a break, four years of observing planned; launch "at the beginning of 2027" on an Ariane 6
  (ESA, 25 March 2026; the mission paper of 2024 still said the end of 2026). Its first field is centred at
  right ascension 06:21:14.5, declination -47:53:13 and covers about 49 by 49 degrees; it may be kept for
  three or four years. Read through the fetch tool's summary only, not seen word for word: pictures every 25
  seconds, a list of at least 5,000 cool dwarfs down to magnitude 16.
- *Worked out*: the star lies 22.9 degrees from the centre of that field, so near its edge. With the camera
  layout as I remember it (four groups pointing 9.2 degrees off the centre, each seeing out to about 18.9
  degrees; *not looked up*, from memory) the field reaches at least 24 degrees from its centre in every
  direction, which would put the star inside by about one degree. That is a *Guess* until it is checked against
  the published outline or the mission's list of stars: PLATO sends data only for listed stars. If the star is
  followed: 11 flares in two years, 17 in three, 23 in four, at the past rate.
- **Earth 2.0 (ET)**, a Chinese mission. *Known* (abstract only): six 30 cm telescopes stare at the field of
  Kepler for four years from the same distant point as PLATO; the abstract gives no launch year (2028, *not
  looked up*, from memory). It would bring new flares of the Kepler stars.
- **Smaller swarms: nothing planned.** Both missions add stars, flares per star and finer sampling. Neither
  measures a step of a part per million against a fade several hundred times larger.

### The Fermi paradox and "an extra parameter"

- The paradox asks why nobody is seen if civilisations are common. The equation the owner means is Drake's
  (*not looked up*, from memory): a product of factors that counts civilisations whose signs could be detected.
  One factor, usually written f_c, is the share that release detectable signs. It holds no factor for whether
  our searches would have noticed.
- That missing factor exists under another name, the completeness of a search. *Known*: Wright, Kanodia and
  Lubar (2018) worked it out for radio searches: what has been searched is to what could be searched as a
  large hot tub or small swimming pool is to the Earth's oceans; many forms of the paradox assume that we
  looked and found nothing, and with so little searched, bright beacons could be common and still unknown.
  *Not looked up*, from memory: Seager's equation for signs of life has explicit factors for "can be observed"
  and "can be detected", the closest thing to the owner's proposal.
- Our paper measures that factor for one sign: 0.48% to 5.2% for a large swarm that reacts, nothing for a swarm
  below about 0.05% of the star's face or one that does not react.
- *My view*: the paper gets one sentence that ties its empty result to the paradox, with the citation, and no
  new factor of its own. A reader in the field knows the factor as completeness, and proposing it as new would
  claim what is not ours. The numbers are what the paper adds.

### What was changed in the paper

Done the same night (23:40 to 23:51): about 385 words in three places; still 18 pages, the abstract unchanged.

- New last part of the discussion, "What the search does not reach" (section 7.5, about 320 words): the chain of
  conditions, the sizes above, the sentence on the Fermi paradox, PLATO and ET.
- "How the open case could be tested" (7.3): 2.8 and 6.4 years under continuous watch; PLATO's first field is
  centred 23 degrees from the star, and whether the star is in it is not established.
- Conclusions: a billion panels of 100 m² cover a thousand times less than the limits reach, so the result
  says little about megastructures in general.
- Three references added: Wright and others 2018, the PLATO mission paper, the ET white paper.

Open: whether TIC 176980970 is on PLATO's detectors and on its list of stars (a lookup in the mission's
published star list; size of the download not yet known, so not started).

### Follow-up (2 December, 00:02): are the new telescopes more sensitive, or is distance the problem?

The owner asked whether the telescopes about to be launched are sensitive enough to give a better picture
whatever star they watch, or whether the distance puts a more detailed view beyond our technology.

**Short answer.** Neither is the main wall. The new telescopes are not more sensitive per star than Kepler
was. For a small swarm the wall is the star's own flicker, which no telescope removes. Distance is the wall
only for a detailed view, a picture of the star, and there it is out of reach by a wide margin.

- **What they are.** Sets of small cameras that record one number per star, its brightness, for very many stars
  at once. They take no picture of a star. Light-gathering area (*Worked out* from mirror sizes; PLATO's and
  ET's are *Known*, Kepler's 0.95 m and TESS's 10.5 cm are *not looked up*, from memory): Kepler 0.71 m², ET
  0.42 m² (60% of Kepler), PLATO 0.27 m² with all 24 cameras on a star (38%), TESS 0.009 m² (1%). What they
  add is more and brighter stars, years without a break, and faster sampling. For the open star, if PLATO
  follows it: 8 to 31 times TESS's light, so 2.8 to 5.6 times less noise from counting light.
- **Counting light.** The share of light a swarm blocks is the same from any distance; distance only makes the
  star fainter. To see a billion panels (0.37 parts per million) on a typical Kepler star the noise would have
  to fall about 240 times, which needs 59,000 times the light: a mirror 230 m wide in place of 0.95 m
  (*Worked out*; Kepler's 30 parts per million in 6.5 hours on a star of magnitude 12 is *not looked up*, from
  memory). The largest telescope in space gathers about 36 times Kepler's light (*from memory*).
- **The star itself.** After a large flare the star fades by 400 to 800 parts per million over hours (our own
  data, the paper's section 5.1); a quiet Sun flickers by 10 to 20 parts per million from hour to hour (*not
  looked up*, from memory). A better telescope measures that flicker more exactly and does not remove it.
  Averaging many flares helps with the square root of their number, and the fades differ from flare to flare.
- **A detailed view.** The open star is 81.6 parsecs away (266 light-years; the paper). Its face is 48
  millionths of an arcsecond wide; a telescope would have to be 4 km wide to see it as a disc at all and 400
  km wide to put 100 points across it (*Worked out*, light of 800 nm). The widest arrays of optical telescopes
  today span about 330 m and need bright stars (*not looked up*, from memory).

*My view*: a billion panels are beyond what is built or planned by a factor of about 1,000, and the reason is
the star more than the telescope. A swarm the size of the Earth's disc is within reach today; that is what the
paper tested. Nearer and brighter flare stars, many more flares and two colours at once help most.

### Follow-up (2 December, 00:05): a telescope that fills SpaceX's Starship, against Kepler

The owner asked for a rough estimate: how powerful a telescope could be launched if it took the whole space
inside Starship, compared with Kepler.

All sizes here are *not looked up*, from memory: Starship's cargo bay is 9 m wide outside and about 8 m wide
inside, and carries about 100 tonnes to low orbit; Kepler's opening is 0.95 m and it weighed about 1 tonne;
JWST's mirror is 6.5 m (25.4 m²) and was folded into a rocket 4.57 m wide inside; LUVOIR-A, a design study
of NASA that was never built, planned to fold 15 m into a rocket 8.4 m wide inside. The rest is *Worked out*.

| Telescope in the bay | Mirror | Light against Kepler | Noise from counting light | Sharpness against Kepler |
|---|---|---|---|---|
| Kepler | 0.95 m, 0.71 m² | 1 | 30 parts per million (star of magnitude 12, 6.5 hours) | 1 |
| One rigid mirror as wide as the bay | 8 m, 50 m² | 71 times | 8.4 times lower: 3.6 | 8.4 times |
| Folded as JWST was | 11 m, 102 m² | 143 times | 12 times lower: 2.5 | 12 times |
| Folded as in the LUVOIR-A study | 14 m, 160 m² | 226 times | 15 times lower: 2.0 | 15 times |

- For comparison, JWST gathers 36 times Kepler's light.
- Against our question: a billion panels need 59,000 times Kepler's light on such a star, so even the largest
  of these is short by a factor of 260 in light (16 in noise). On a star 100 times brighter the counting of
  light would be fine enough, and the star's own flicker would be what is left.
- For a picture of the open star's face a mirror 4.2 km wide is needed: 300 to 530 times wider than these.
- By weight the bay could instead carry about 95 telescopes of Kepler's size: the same gain in light on one
  star as the largest single mirror would not be reached (95 against 226), but 95 times the sky at once.

*My view*: the rocket is not what holds this back. A mirror of 8 m in one piece exists on the ground; the
cost and the years of building decide, and for our signal the star's flicker stays the wall.

### Follow-up (2 December, 00:10): so larger telescopes exist already? And why not a larger mirror in Starship?

The last answer read as if a 15 m telescope had flown. It has not. Corrected above and here.

- **In space now:** JWST, 6.5 m, 36 times Kepler's light; Hubble, 2.4 m (*not looked up*, from memory). They
  are built for another job: one target at a time, a very small patch of sky, and their hours are shared
  among many astronomers. Kepler stared at one large field for four years. Our signal needs that staring: a
  large flare of the open star comes about once in 45 to 65 days of watching and cannot be booked ahead (the
  paper's section 7.3).
- **Not built:** LUVOIR-A, 15 m, a design study of 2018 and 2019 for a rocket 8.4 m wide inside; its smaller
  twin, LUVOIR-B, 8 m for a rocket 5 m wide (confirmed in a web search's summary of NASA's study on 2
  December; the pages themselves not opened). That neither was built is *from memory*.
- **Starship:** 9 m wide outside, 8 m for the cargo (confirmed the same way from SpaceX's guide). The 8 m of
  the last answer was for a mirror in one piece. Folded, a wider mirror fits: Starship's bay is far wider than
  JWST's rocket (8 against 4.57 m) and about as wide as the rocket the 15 m design assumed (8 against 8.4 m),
  which is why the folded figure comes out at 11 to 14 m. Wider still needs a mirror put together in space
  from several launches (*from memory*, studied, not built).

## 7. Three statements in the paper on idea 1 (2 December 2026)

The owner read the paper (23:54) and marked three statements: "Not so sure about these statements".

**7.1 The abstract: "and be equally high after every large flare". The owner: "for the last time are we
confident?"**

**Short answer.** Yes, for a swarm that reacts as a whole; that condition was missing from the abstract and is
in it now. No, as a statement about every kind of reflex.

- *Worked out* (geometry). The extra light is the share of the star's disk that the collectors in front of it
  had covered. If the same collectors turn after every large flare, the share is the same each time: it
  belongs to the swarm, not to the flare. Two things could move it a little: dark spots passing under the
  strip of collectors as the star turns (*Guess*: a few percent of the step on a star whose light varies by a
  few percent; not computed), and a swarm that is uneven along its orbit, which would also make the star's
  light change between flares.
- Not known, and not knowable from here: that builders would turn the whole swarm every time. Section 3 above
  names the other sensible versions. By sector: a full step after some flares, none after the others. Graded:
  a step that grows with the flare, which is how nature's afterglow behaves. The paper says so where the
  prediction is laid out (its section 2.2: "the simplest reaction, all or nothing") and in the limitations.
  The abstract said "equally high" with no condition.
- What rests on it. The average of unscaled flares shows the mean step in any version. The check "the same
  height after smaller and larger flares" is the search's one handle against afterglow, and it is the part
  that assumes all or nothing. The search without it flags no star either (section 5 above;
  `paper/graded_check.txt`).

**Done.** The abstract now reads: "The excess would be level, end abruptly and, if the whole swarm reacted, be
equally high after every large flare". The first sentence of the conclusions got the same condition ("if the
whole of it reacted to stellar flares").

**7.2 The abstract: "No star is flagged." The owner: "remove".**

Removed. What the abstract still says of the outcome: the limits ("Fewer than 0.4 to 0.7% of TESS stars ...
show a plateau ...", 95% confidence); that the first version's four stars are about as many as chance gives;
that three behave as fading afterglows do and that the fourth is "within the reach of chance". What it no
longer says in words: that the final search flagged nothing. The introduction and the conclusions say it
("flags no star"; "We find no evidence for the signature"). Whether the abstract should say it in other words
is the owner's call.

**7.3 The introduction: "it shows that our own spacecraft already react in this way". The owner: "shouldn't
be plural? spacecrafts?"**

No change. "Spacecraft" is the plural as well as the singular, like "aircraft" (*not looked up*, from memory).
Here it is plural, as the verb "react" shows. "Spacecrafts" would read as a mistake.

**Also corrected.** The acknowledgments said the work was produced "in November 2026". A part was added on 1
December and the abstract changed on 2 December: "in November and December 2026".

The paper has 18 pages as before; the abstract 220 words.

## 8. Better hardware, visible and infrared light together, and a chart for it (3 December 2026)

The owner asked three things about the paper on idea 1, at 16:46 and 16:52. Answered at once; the changes
were made the same evening (20:01 to 20:18).

**8.1 "do we mention anywhere that a more advanced hardware is needed, or maybe a far more advanced hardware
is needed on the orbit to disprove or pretty much find stars using this method that might have megastructures
around them?"**

**Short answer.** In part. The paper said what is out of reach and why; it did not say that the decisive
measurement needs a telescope that does not exist.

- What it said already (section 7.5 and the conclusions, written on 1 December, section 6 above): the search
  sees only swarms that cover more than about 100 million square kilometres of the star's face; a billion
  panels of 100 square metres would cover 0.4 millionths of it and "remain unseen however they reacted"; PLATO
  and ET "widen the search more than deepen it".
- The reason it gives is the star, not the telescope: after a flare the star's own afterglow is several hundred
  times larger than such a step, and the step has to be told apart from it (the follow-ups of 2 December above
  have the numbers).
- What was missing: for the infrared test (8.2) the wall is the telescope. Section 7.5 now ends: "We know of no
  instrument that follows flare stars in the mid-infrared for weeks at a time; JWST observes one star for hours
  to days." "We know of none" is meant literally: the mission plans were not gone through in full.

**8.2 "do we say in the paper that actually the best way to go about this idea is to measure flare together
with the radiation, was it? Because then when you have a step up in light, you shall have step down in
radiation coming from the same star at the same time."**

**Short answer.** It was in the paper in three places and understated. The notes (test 10, 5.7 and 5.11) and
the page already called infrared through a flare the measurement that decides; the paper's conclusions and
abstract did not mention it.

- Where it stood: the fourth sign in section 2.2 (turned panels cool within about a minute, so the swarm's
  heat glow falls for as long as the extra visible light lasts); section 7.2 ("separates the hypotheses with
  opposite signs", with the sizes at 12 micrometres); section 7.3 (it cannot be tested with the records that
  exist; JWST is fine enough but this star's big flares come once in 45 to 65 days).
- Added, word for word:
  - Section 2.2: "The fourth is the most direct, because a swarm and a flare move the infrared flux in
    opposite directions, but existing data cannot test it (Section 7.3)."
  - Section 7.3: "On a star that flares several times a day a time series of one or two days would contain
    many flares. None of the stars flagged here is such a star, but the infrared signature does not need an
    optical plateau to start from (Section 7.5)."
  - Conclusions, on the open star: "The most direct test would be the fourth signature, a drop in the
    mid-infrared flux for as long as the plateau lasts, where a flare or heated dust adds light; with one large
    flare of this star in 45--65 days, we know of no telescope that could wait for one."
  - Conclusions, last paragraph (new): "The signature we could not test is the infrared one. It has the
    opposite sign to a flare, and it comes from the whole swarm, so it would be seen from most directions and
    not only from the plane of a belt. On a star that flares several times a day, a mid-infrared time series of
    a day or two, with the flares recorded in visible light, would contain many flares."
- The abstract was left as the owner worded it on 2 December. It has room for about 30 more words.
  (Extended the same evening on the owner's yes; see the follow-up below.)
- *My view*: "most direct" is right, "best" depends on a telescope. Infrared through a flare is the one
  measurement where a swarm and nature point in opposite directions, and one flare could show it. In practice
  only JWST is fine enough today, and only for a star that flares several times a day.

**8.3 "we should put there a chart about it somewhere ... to show an example of how that would look like in
case of a star that would have the megastructure detected this method"**

Done. Figure 1 has a third panel, (c), directly under the panel for visible light and on the same time axis:
in visible light the star is brighter by the covered share until the panels turn back; in the mid-infrared it
is fainter for the same hours and returns at the same moment. An ordinary flare is drawn in both for
comparison: more light in both, fading. It is a schematic like the rest of Figure 1; the caption gives the
sizes for the paper's example (2.7 to 15% of the star's light at 12 micrometres for a swarm all around the
star, 0.2 to 0.5% for a belt seen from its plane, each less the height of the visible step).

**Found while writing it** (both *Worked out*; `flarestack/extra/infrared_directions.py`, printout
`paper/infrared_directions.txt`; details in test 10 of idea 1, section 5.13):

- **The infrared drop shows from most directions.** The visible step needs panels between us and the star,
  which holds for 1.2 to 13% of all observers of a belt. The heat glow comes from every panel of the swarm.
  For flat panels that face the star, a thin belt sends toward an observer at latitude b above its plane
  (4/pi) cos b times its average: 1.27 in the plane, 0.64 at 60 degrees, nothing toward the poles. So the drop
  is at least half as deep as in the plane from 87% of all directions, 7 to 72 times as many as see the step.
  This was my expectation before the count; the computed curve agrees, and the average over all directions
  comes out at 1.0000, as it must. It is in section 7.5 of the paper now.
- **The uncovered star counts in the infrared too.** When the panels turn, the star's own light rises by the
  height of the step at every wavelength. The paper had left that out. For a swarm all around the star it is
  small against the drop (0.13% against 2.7 to 15% at 12 micrometres). For a belt it is not: a belt as tall
  as the star's face gives a net drop of 0.10 to 0.34% at 12 micrometres and 0.44 to 0.61% at 21, about as
  large as the visible step and opposite in sign; at 4.6 micrometres the net change can go either way. Section
  7.2 now says so, and its "about one thirtieth" for a belt of 3.5% of the sky is gone (seen from its plane
  it is one part in 22, and for panels at 1000 K the star's own extra light cancels it).
- **The page** still says, of the belt in its first animation, that the infrared would "drop about 30 times
  less". By this count: 22 times less for an observer in its plane, and the star's own extra light of 0.13%
  comes off the drop. The page changes only on the owner's word. (Changed the same evening on the owner's
  yes: page version 66; see the follow-up below.)

**Looked up: is there a record of a flare star in visible and infrared light at the same time?** (web, four
papers read through the fetch tool, nothing downloaded)

- In the afternoon I said from memory that Kepler and the Spitzer telescope had watched the star TRAPPIST-1 at
  the same time for two weeks in 2017. **Not confirmed.** Spitzer stared at the star for 20 days from 19
  September 2016 (480 hours); Kepler's 79 days on it came about two and a half months later. From 18 February
  to 27 March 2017 Spitzer came back, but only in visits of up to four hours around the planets' transits.
  Kepler's run ended on 4 March 2017 (*not looked up*, from memory), so up to two weeks overlap in pieces;
  whether any flare falls inside a visit, no paper I read says.
- What exists: more than 1,000 hours of Spitzer on this star from February 2016 to October 2019, public in the
  Spitzer Heritage Archive. Five flares were seen at 4.5 micrometres: the star brightened by 0.15 to 1.3% for
  11 to 65 minutes. They were modelled as a sudden rise and a fade; no paper reports the light going below its
  level before the flare, and the planet studies threw the flare measurements away. Nobody says they looked at
  the hours after.
- Not opened, seen only in search summaries: JWST spectra through four flares of the same star, from 0.6 to
  3.5 micrometres (Howard and others 2023); three flare stars watched from the ground for 47 hours in visible
  and near-infrared light at once (arXiv 1111.1793).
- A possible test, not started (it is in the plan of idea 1's README): the infrared sign needs no visible
  step, so the 20-day stare can be asked directly whether the light sits lower in the hours after its three
  flares. Cost: the download is not sized (about 4 GB if the raw frames are needed, a *Guess* from the frame
  format as I remember it; a ready-made light curve may exist with the papers, not checked); AI work one to
  three hours with a ready-made light curve, far more if the frames have to be reduced. It would be one star
  that is not ours, three to five flares, and at 4.5 micrometres only panels hotter than about 600 K would
  show. It needs the owner's yes.

The paper has 19 pages now (was 18); the abstract is unchanged at 220 words.

### Follow-up (3 December, 21:13): are the two measurements symmetric, and could the infrared be searched alone?

The owner: "aren't these two measurements symmetric? ... I wonder if there are any telescopes that are just
checking the infrared. I wonder if we could find a step in the infrared, regardless of whether we have
recorded a flare or not. It would also be worth checking if anyone has tried that before or written a paper
about it."

**Short answer.** Yes, they are mirror images, and the infrared side is the wider net: it shows from most
directions (8.3 above). It can be searched alone. What stands in the way is the telescopes: those that watch
the whole sky in the infrared are coarse, and those that are fine watch few stars. I found no paper that has
searched for such dips.

- **What the flare was for.** In visible light the flare told us which hours to look at and let us add up 14
  flares; that is how a step of 0.13% became visible. Infrared alone has to find each dip by itself, so the
  dip has to be several times deeper than the noise of one measurement. The clock is not lost entirely: an
  infrared record shows the bigger flares itself (five on TRAPPIST-1, 8.3 above).
- **Telescopes that watch in the infrared** (*Known* unless marked):
  - WISE and NEOWISE, 2010 to 2024, the whole sky at 3.4 and 4.6 micrometres (12 and 22 as well in 2010):
    each star about a dozen exposures 1.6 hours apart, twice a year; about 200 billion single measurements
    in the archive. One exposure is good to 1.5 to 4% for a star like ours (test 10). So a dip has to be
    about 5% deep to show in one visit (*Guess*): swarms several times thicker than the step of our open star.
  - Spitzer, to 2020: fine (0.11% in two minutes on TRAPPIST-1), but it stared at few stars.
  - JWST: the finest, hours to days on one star, and almost none of its stars were chosen as flare stars.
  - Coming, *not looked up*, from memory: Roman (millions of stars, but at 1 to 2 micrometres, too short for
    panels cooler than about 1500 K), NEO Surveyor (a survey of the sky at 4 to 10 micrometres), Ariel
    (visible and infrared light at once on about a thousand stars with planets).
- **Has anyone tried?** (five searches, summaries; two papers read through the fetch tool)
  - A search for hours-long infrared dips as the sign of a swarm: none found. That is not proof that none
    exists.
  - Nearest neighbours: searches for a steady infrared excess (Project Hephaistos and others); a workshop
    paper of 2026 that proposes variability across wavelength bands as a way to tell engineered from natural
    (seen in a search summary only); a search for dips in visible light among 63 million stars (81 found;
    summary only); a classifier for variable stars in the NEOWISE archive (summary only).
  - **A natural look-alike of the same sign exists in the literature.** Infrared dips during flares
    ("negative flares") were reported in 1988 for the K band and had been predicted from the physics of a
    star's atmosphere. Tofflemire and others (2012) call those analyses doubtful: with visible and
    near-infrared light measured at once on three flare stars for 47 hours, four large flares left the
    infrared unchanged to within 0.5 to 1.1%. Such a dip would belong to the flash itself, not to the hours
    after. The paper names this now (section 7.2).
  - **Visible and infrared light together through flares does exist**, for young stars: in December 2011 the
    cluster NGC 2264 was watched by CoRoT (visible), Spitzer (3.6 and 4.5 micrometres) and Chandra (X-rays) at
    once; 68 flares on 65 stars (Flaccomio and others 2018). No case of the infrared falling during or after
    a flare is reported. These stars have dust discs, which glow more after a flare, so they are a poor
    place to look for a drop.
- **What could be done with what exists** (not started; needs the owner's yes): the NEOWISE exposures of our
  own 4,914 flare stars. Two questions in one download. (a) Infrared alone: does any visit of any star hold a
  run of low measurements over three hours or more, deeper at 4.6 than at 3.4 micrometres? (b) With the flare
  as the clock: all exposures that happen to fall in the hours after a flare recorded by TESS or Kepler,
  added up over all stars. For the eight flagged stars 2 of 280 big flares had one (test 10), so over all
  stars a few hundred (*Guess*), which would measure the average flare star to roughly 0.1 to 0.2% (*Guess*).
  That would be the first test of the infrared sign. Cost: about 0.4 GB of table rows (*Guess*; the eight
  stars took 0.9 MB), three to five hours of machine time for the archive queries (*Guess*, to be measured
  on the first hundred stars), two to three hours of AI work.

**The owner's answers to what was waiting (21:16):**

1. "Yes, update the information from 30 times to 22 times." Done: page version 66. The sentence in the block
   of TIC 176980970 now reads that a belt like the one in the first animation "would drop about 22 times
   less, and the star's own uncovered light (the height of the step) comes off that drop."
   The owner's follow-up: "does it change anything around what we have assessed and calculated so far, like
   perhaps the chance levels in that case?" **No.** The chance figures (27 and 78 in 100), the limits and the
   status of the two stars rest on visible light and on simulated afterglows. The number concerns only how
   deep the infrared drop of a belt would be, and the infrared sign has never been tested. The one infrared
   result we hold, the steady heat glow of TIC 176980970, said nothing about a belt before and says nothing
   now: a belt's glow toward its plane is 0.2 to 0.65% at 12 micrometres against a spread of 4.5% among
   comparable stars.
2. "Yes, extend the abstract with the infrared test." Done: "The swarm's thermal emission would fall for the
   same hours, so in the mid-infrared the star would dim where a flare brightens it; existing data cannot
   test this." The next sentence now says "for the optical plateau" where it said "for it". 248 words of the
   250 allowed. "No star is flagged." stays out.
3. On the TRAPPIST-1 test the owner saw nothing to test, "because you mentioned that there was a difference
   in months between them". The gap matters only for comparing visible with infrared light. The test I
   meant uses the infrared record alone: Spitzer saw the flares itself, and one can ask whether the light sits
   lower in the hours after them. That is the owner's own idea above, on one star that is not ours, with
   three to five flares. *My view*: not worth its cost; the NEOWISE check on our own stars asks the same
   question of 4,914 stars.

### The owner's go, and what the test found (go: 3 December, 22:09; done: 4 December)

"go for infrared test". Done on our own stars as
[test 15](idea-1-flare-reflex/test-15-infrared-after-flares.md): 3.1 million infrared exposures of 4,889 of the
4,914 flare stars, from WISE (2010 to 2011) and NEOWISE (2013 to 2024).

- **With the flare as the clock.** In the hours after the largest flares of about 250 TESS stars the infrared
  does not drop. It is brighter by 1.3% (3.4 micrometres) and 0.9% (4.6) in the first hour, still by 0.5% at
  4.6 in hours 1 to 4, and back at its earlier level from hour 4 on (hours 4 to 8 at 4.6 micrometres:
  +0.02 ± 0.11%). For the Kepler stars the errors are 0.2 to 0.3% and nothing clear shows.
- **Without a flare.** Runs of three or more low exposures that are deeper at 4.6 than at 3.4 micrometres: 31,
  against 25 that chance gives and 41 for the mirror image (runs of high exposures). Nothing stands out. One
  thing was found on the way: in the months when the telescope had run out of coolant (October 2010 to January
  2011) it makes false dips at 4.6 micrometres.
- **What that means.** A warm swarm all around a star, of the size in the paper's example, would have lowered
  the 4.6-micrometre light by 0.84 to 0.92%: at most 24% of these stars can have one. For the swarm the idea
  mostly has in mind, a belt seen from its plane, a swarm and no swarm predict the same thing at these
  wavelengths (a change of about a tenth of a percent, of either sign): not settled. The drop the idea
  predicts lies at 12 micrometres and beyond, where this telescope worked for eight months only and was too
  shallow for these stars.
- **So, to the question of 21:13**: yes, the infrared can be searched, with and without a recorded flare, and
  now it has been. The step is not there at the size a warm, sky-filling swarm would give; a belt's would be
  too small to see with these records.
- Not changed: the paper and the page. The paper says that existing data cannot test the infrared sign; that
  now holds for belts and cool swarms only. Whether the paper should say so waits for the owner's word.

### Follow-up (4 December, 10:05): could the dip have eaten the flare's infrared rise?

The owner: "There should be an increase in infrared, but there's no increase in infrared because the dip
pretty much ate it. ... Would that make sense, and would it be testable?"

- **Does it make sense?** As a possibility, yes: a flare adds infrared light and a dip takes some away, and in
  the same hours they can cancel. One correction: there is an increase (about 1% in the first hour). So the
  question becomes whether that increase is smaller than it should be.
- **Is it testable?** Yes, with what we have, and it was run (test 15, section 5.8;
  `flarestack/extra/infrared_vs_visible.py`):
  1. **Against the visible light at the same moment.** The infrared rise follows the visible rise step by
     step and is about twice what the usual flare model gives, at every level of visible light. Nothing is
     missing.
  2. **Where the flare's light is weakest.** Within four hours of the peak, at moments when the visible flare
     light was already below 0.5%, the infrared is not low: +0.15 ± 0.12% at 3.4 and +0.35 ± 0.13% at 4.6
     micrometres.
  3. **The two colours.** A dip eats two to seven times more at 4.6 than at 3.4 micrometres. In hours 1 to 4
     the 4.6-micrometre band has more extra light, not less.
  4. **By flare size.** After the smallest third of the flares, whose own glow is least, the infrared is not
     low either.
- **What stays open** (corrected at 10:25 the same day, see the next follow-up): a flare's infrared light
  follows from its visible light only to a factor of about three, because the flare's temperature in the
  infrared is not known for these stars. Point 1 therefore does not hold as first written: the rise is about
  twice the value for a 10,000 K flare, but a little below the value for the 5,300 K that JWST measured. In
  the first hour a dip of up to about 0.9% on every star could hide; that hour cannot decide. Points 2 to 4
  stand: from hour 1 on there is no sign of a hidden dip.

### Follow-up (4 December, 10:20): why is the infrared rise bigger than expected?

The owner: "how come it is bigger than expected? Could there be something blocking the visible light? ...
maybe it is happening because of the long distance ... Or is your model incorrect, or is your model actually
correct, and there's something interesting hidden by the missing light?" Test 15, section 5.9.

- **The distance and dust: no.** Dust dims visible light more than infrared light, but the comparison is in
  percent of the same star's own light in each colour. The flare and the star are dimmed alike, so the
  percentages stay.
- **Something blocking the visible light: no**, for the same reason, unless it covered the flaring spot more
  than the rest of the disk on some 250 stars at once.
- **The model was wrong, in a known way.** I had put the flare in as a glow of 10,000 K, which is what flares
  show in visible light, from memory and without looking it up. Looked up now: JWST measured four flares of
  TRAPPIST-1 in the infrared and found them below 5,300 K (Howard and others 2023). Cooler light has a larger
  infrared share: 0.29 of the visible rise at 5,300 K against 0.11 at 10,000 K. The stars show 0.25 and 0.18,
  as for light of roughly 6,000 K, and the share grows as the flare fades, as cooling light would do.
- **Something hidden: nothing is needed.** But the correction cuts the other way too: with the cooler
  temperature the rise seen in the first hour is a little below the expected one (−0.41 ± 0.25% at 4.6
  micrometres), so my statement that nothing is missing does not hold for that hour. It cannot show or exclude
  a dip there.

### Follow-up (4 December, 10:30): what does "a little below the expected rise, within the error" mean, and how many stars is it?

The owner asked for a simpler account: is the number an average over all stars, one star, or several stars out
of pattern; how many stars were tested; how many show a discrepancy; for how many data are lacking.

- **It is an average, not a star.** The infrared telescope took one snapshot of a star every 95 minutes during
  a visit of about a day, twice a year. A snapshot in the hour after a recorded flare is rare: 95 snapshots of
  78 TESS stars, and 64 of those stars have exactly one. One snapshot is uncertain by about 2%; the question is
  about less than 1%. So no single star can answer it, only all snapshots together.
- **The number**: together the stars were 0.88% brighter in that hour, give or take 0.25%. A flare alone should
  add between 0.45% and 1.29%, depending on how hot its glow is, which nobody has measured for these stars. Set
  against the top of that range the stars are 0.41 lower, against the bottom 0.43 higher. "Within the error":
  0.41 is 1.6 times the give-or-take; a difference counts from about 3 times on. No star is out of pattern.
- **Counts** (*Worked out*, from `flarestack/data_ir/all/test15_window_exposures.csv`):

| | TESS stars | Kepler stars | Together |
|---|---|---|---|
| In the search | 2,678 | 2,236 | 4,914 |
| With a good infrared snapshot within 12 hours of a recorded flare | 277 | 211 | 488 |
| of these, in the first hour after the flare | 78 | 56 | 134 |
| of these, in hours 4 to 8 | 227 | 155 | 382 |
| Enough snapshots to be checked one by one (3 or more in the 8 hours after) | 141 | 117 | 258 |
| Standing out beyond what chance gives | 0 | 0 | 0 |

- **Discrepancies**: of the 258 stars checked one by one, 9 were lower than 3 of their errors in one of the two
  infrared colours, where chance gives about 6. None is low in both colours. One is too bright for the
  telescope, and 7 fall in the months when the telescope ran warm and makes false dips. No star qualifies.
- **Lacking data**: for 4,426 of the 4,914 stars (90%) no infrared snapshot fell near any recorded flare, so
  the flare clock cannot test them; 25 stars have no infrared record at all. The flare's temperature in the
  infrared is measured for none of the stars. The minute-by-minute visible curve during the flares was not
  kept, so the visible light at the moment of 84 of the 95 first-hour snapshots is an estimate. The 12
  micrometre channel, where a swarm's dip would be large, covers 68 stars and is too noisy.

### Follow-up (4 December, about 16:50): the half turn again, and a builder who is still building

The owner: the average of 14 flares ending at 7.5 hours is odd; a natural patch would need every flare on one
edge of the star; "it's 14 and not 100 ... we need more data. I'm not married to this idea." And against my
objection that a builder who wanted to be found could be louder: "It could be that, up until the light that
arrives to us now, they were able only to build as much." How many panels was it?

- **The half turn, as the paper has it** (section on rotation; *Worked out* earlier): the 14 large flares are
  spread over six hours of the star's turn, so they are not all on one edge. A bright patch that turns out of
  sight imitates the plateau in at most 1.1% of noise trials, a swing locked to the flares in 1.7%. A false
  plateau made by chance ends at 7.0 or 7.5 hours in 1.5% of trials. So the end is odd at about the 1-in-100
  level, and it was noticed after the star had been picked. More flares decide.
- **The owner's point, made sharper a few minutes later**: for a patch on the surface to keep its light in
  view for 7 to 7.5 hours, each of the 14 flares would have to happen just as the patch comes round the edge
  of the star. Right. A patch is in view for half a turn (7.34 hours); the time left after a flare runs from
  0 to 7.34 hours with where the patch then is, 3.7 hours on average. At least 7 hours are left for about 5%
  of flares (0.34 / 7.34), and for all 14 with a chance of 0.046 to the 14th power, about 2 in 10 to the 19th
  (*Worked out*; a patch on the equator, the star seen from the side, flares at any moment of the patch's
  passage). The paper's 1.1% is so much larger because the 14 flares cannot be seen one by one: only their
  average is seen, and an average of patches that leave at different times slopes down, which noise lets pass
  for a level with an end in 1.1% of trials. The ways out for nature (a patch near the pole, loops high above
  the surface) keep the light in view, but then the turn does not end it at half a turn either.
- **How much swarm** (README of idea 1, 25 November): 349 million km² in front of the star at any moment,
  0.68 of the Earth's surface. That is 3.0 trillion satellites of a Starlink's size (116 m²), or 349 million
  panels of 1 km². All of Starlink today is 270 million times too little. The whole belt would be about 275
  times more (*Guess* for its shape). The star is 266 light-years away, so the light is 266 years old.
- **"Still building"**: a fair answer to my fourth objection, which loses most of its force. It makes a
  prediction: the step grows with time. The paper's table of checks already holds the two numbers: 800 ± 490
  ppm in the earlier half of the record (7 flares, November 2018 to October 2020) and 1,940 ± 490 ppm in the
  later half (7 flares, March 2021 to March 2025), 1.6 sigma apart. The flares of the two halves are equally
  large (total light: middle value 114 s in both, mean 206 and 202 s), so flare size does not explain the
  difference. It is the direction a growing swarm would give; a gap this large in that direction comes up by
  chance about once in 18 tries, and I looked for it after the owner raised the idea. It counts for nothing by
  itself. It gives the test on new flares a second thing to look at: whether the level stays at the later
  half's.
- Not put into the paper beyond what its table already says.
- **The owner, a little later**: "I guess we should explain that then, and perhaps, for the whole fairness, we
  should also present the 2 in 10 billion billion number. Having said that, I leave it to you. This is a paper
  that is supposed to be serious". *My decision*: both go in, the number as a forecast and not as a verdict.
  The edge argument is explained in the section on rotation. The number goes into the closing section on what
  would take the result deeper: with photometry that can time the end of the extra light flare by flare, each
  large flare is its own test (5% for one flare, 1 in 10,000 for three, 2 in 10 to the 19th for fourteen),
  under one stated model with its assumptions and its ways out named beside it. It must not be worded as the
  chance that the extra light is natural: it is the chance of one observation under one model of nature, and
  long before such small numbers the model's assumptions are what limits the conclusion. Not in the abstract.

## 9. The paper on idea 1: more on the infrared, shorter, a focused abstract, and why the measurement stops (4 December 2026)

Asked by the owner on 4 December at about 16:05 (answered with a plan at once, the work
done from 20:05). In the owner's words: "the paper should mention the infrared signals more so than it does
right now, perhaps having a section about it"; "the paper is still a bit longish ... places that have
duplications or ... overly explain"; "some visuals or a couple of equations"; "The one that is closest to a
signal does not have data about the other spectrum"; "the abstract is too long ... rank what we put there ...
super focused and aligned with the title"; and near the end "why is the chance so big? Why can't we detect this
more precisely? ... but also not to be a total whiner ... what it would take to improve these results,
especially deepen them and not widen them".

**What was done on the evening of 4 December** (`paper/review-notes.md`, last section, has the table of places):

- A section of its own, "The infrared signature" (Section 7): the prediction in three equations, the test of
  3 and 4 December (test 15), a figure of three panels, what the test does not reach, and the fact that
  TIC 176980970 has no infrared measurement during a plateau (1,366 exposures in 14 years; the only two within
  12 hours after a flare come 7.9 and 11.0 hours after the peak, after the plateau's end at 7.5 hours).
- One closing section, "Limits and next steps" (Section 9), in place of three parts: where the measurement
  stops, what would take it deeper on the same stars, the limitations of the method.
- The history of the first version of the search cut to one paragraph; the summary of the star's section cut
  from 234 to 136 words; new conclusions.
- The abstract, last: 192 words where it had 248. The owner liked the draft and asked for the sentence on the
  star to signal, in very few words, that the end at half a turn is odd and could still be coincidence. It now
  reads: "One star, TIC 176980970, shows a level excess after its 14 largest flares that is within the reach
  of chance. It ends at half the star's rotation period: perhaps a coincidence, but one we cannot explain."
- The reading pass, done the same night on the owner's word ("Do the sentence by sentence final check and
  corrections and we submit tonight"): what was said twice is out (345 words in eight places), two errors of
  fact are corrected (the gap in the WISE record from 2011 to 2013; a promised archive of the per-star stacks
  that does not exist), and the sentence on PLATO is checked in the mission paper itself. The paper stays at
  21 pages: the target of 19 told to the owner is not met, because what is left is content
  (`paper/review-notes.md`, last section, says what reaching 20 or 19 pages would take).

**The owner's bold idea (about 16:40)**: a civilization that wants to be found, and knows what young observers
can and cannot measure, sets the hold of its collectors to half the star's rotation on purpose; after every
big flare the step ends at the same mark, and once every natural cause has been tried and has failed, what is
left is that it is not natural. "Do you find any fundamental errors in this logic?"

- As a hypothesis there is no error: it is coherent and no physics forbids it. As an argument it has four weak
  links. (1) Ruling out the natural causes one can think of does not prove an artificial one; only a
  prediction made in advance that could fail carries weight. (2) The idea came after the match was seen. (3)
  Half a rotation is the one length that a rotating star makes by itself, so it is the easiest to mistake for
  nature: the final search rejects such ends, and 38 of 251 TESS stars end within half an hour of half a
  rotation where 30 ± 5 are expected. (4) A builder who wanted to be found could be far louder than 0.13%
  within the reach of chance; the owner's answer, that the builders may only have built this much so far, is
  recorded in section 8.
- In the paper: two sentences in the section on rotation, beside the artificial schedule that was there
  already, called speculative, with the note that it was thought of after the match and predicts the same
  thing. Not in the abstract or the conclusions.
- The edge argument and its number (the owner, about 17:00: "I leave it to you"): the argument is spelled out
  in the section on rotation; the number is in Section 9.2 as a forecast under one stated model (0.046 for
  one flare, 1 in 10,000 for three, 2 in 10 to the 19th for fourteen), not as the chance that the light is
  natural.
- **What the check for the forecast found** (*Worked out*, `flarestack/extra/one_flare_noise.py`): the notes
  of 24 November said that a 30-cm telescope would show the step in every hour of every flare. They counted
  photon noise only. One hour of one flare scatters by 0.19 to 0.24%; 0.17% of that is noise of the
  measurement, which a larger telescope removes, and 0.08 to 0.17% is correlated over the hour: the star's
  own variability, or the instrument and the detrending. If it is the star's, single flares stay hard to read
  with any telescope. What is certain: without the measurement noise the test on new flares needs 8 and 17
  flares where it needs 16 and 36.

## 10. Does Davenport's limb idea explain TIC 176980970? (7 December 2026, 14:43)

The owner: "Does that explain anything about the star we have in question? Does it help explain it, or have
we already included his findings or his thinking in our conclusions so far? It does not explain this one."

**Answer: it does not explain it, and the paper already tests the same mechanism, without crediting him.**

- **His idea** (Davenport and others 2014, section 6, *read on arXiv on 7 December*): one large flare on GJ 1243
  decayed slowly, almost linearly, for over an hour, which his template could not fit; he suggested,
  as speculation, that the flare began near the limb and rotated partly out of view. It is about the shape
  of one flare.
- **Our star**: the average of 14 large flares shows a level excess from 3 to 7.5 hr that stops at about half
  the rotation period (7.34 hr). A site that rotates out of view stays in view for anywhere between zero and
  half a rotation after a flare, depending on where it is when the flare goes off; so each flare's excess
  should end at a different time and the average should decline steadily, not stay level and stop. Paper,
  section 6.3 and Table 5 (*worked out* there): the large flares are spread over six hours of rotational
  phase; a bright region rotating out of view passes for the plateau in at most 1.1% of noise realizations;
  eight flares whose site would have set by 5.25 hr still show 0.17 +- 0.06% at 5.25 to 7.5 hr; all
  flares starting exactly as the site comes round the limb has a chance of about 2 x 10^-19 under the simple
  model.
- **What stays open**: a site at high latitude or a loop high above the surface stays in view longer and is
  not covered by the simple model (said in the paper). So "does not explain it" holds for the simple form.
- **Missing**: the paper credits Davenport 2014 for the template and for complex decays, not for the limb
  idea. Recommended: one sentence and the citation in section 6.3 (needs the owner's word, a rebuild, the
  arXiv-style compile and a new public PDF).

## Sources

- [NOAA Space Weather Prediction Center](https://www.spaceweather.gov/phenomena/coronal-mass-ejections): the
  speeds of the gas clouds.
- [Space.com, February 2022](https://www.space.com/spacex-starlink-satellites-lost-geomagnetic-storm): the
  Starlink satellites and the storm, quoting SpaceX's statement of 8 February 2022.
- [NASA Scientific Visualization Studio](https://svs.gsfc.nasa.gov/12946): Parker Solar Probe's solar arrays.
- [Curdt and Fleck 2015](https://arxiv.org/abs/1505.07952): wear on SOHO's solar panels.
- [Lacki 2025](https://arxiv.org/abs/2504.21151), "Ground to Dust: Collisional Cascades and the Fate of
  Kardashev II Megaswarms"; see also [Lacki 2026](https://arxiv.org/abs/2606.08373) on what outlasts its
  builders (abstract only read).
- [Alvarado-Gómez and others 2018](https://arxiv.org/abs/1806.02828): a strong large-scale magnetic field holds
  back the gas clouds of weaker flares (a simulation; cited in the paper on idea 1).
- [Wright, Kanodia and Lubar 2018](https://arxiv.org/abs/1809.07252), "How Much SETI Has Been Done? Finding
  Needles in the n-Dimensional Cosmic Haystack", The Astronomical Journal 156, 260 (abstract only read): how
  little of the possible radio signals has been searched.
- [Rauer and others 2024](https://arxiv.org/abs/2406.05447), "The PLATO Mission" (abstract and sections 1 to
  3 read word for word; the rest through the fetch tool's summary).
- [ESA, PLATO's first field](https://www.cosmos.esa.int/web/plato/first-observation-field): its centre and
  size. [ESA, 25 March 2026](https://www.esa.int/ESA_Multimedia/Videos/2026/03/Plato_s_launch_on_Ariane_6):
  launch at the beginning of 2027.
- [Ge and others 2022](https://arxiv.org/abs/2206.06693), "ET White Paper: To Find the First Earth 2.0"
  (abstract only read).
- [Ducrot and others 2020](https://arxiv.org/abs/2006.13826), "TRAPPIST-1: Global results of the Spitzer
  Exploration Science Program Red Worlds", Astronomy and Astrophysics 640, A112 (abstract, sections 2.1, 3.3
  and 4 and table 10 read word for word through the fetch tool; the middle of the paper only as its summary):
  the Spitzer campaigns and the five flares at 4.5 micrometres.
- [Delrez and others 2018](https://arxiv.org/abs/1801.02554), "Early 2017 observations of TRAPPIST-1 with
  Spitzer" (the first half read word for word through the fetch tool): the dates of 2017 and the visits around
  transits.
- [Davenport 2017](https://arxiv.org/abs/1710.09468), "Infrared Flares from M Dwarfs: a Hinderance to Future
  Transiting Exoplanet Studies", and [Morris and others 2018](https://arxiv.org/abs/1803.04543), "Possible
  Bright Starspots on TRAPPIST-1" (both through the fetch tool): the Spitzer and Kepler records of the star
  were not taken at the same time.
- [Tofflemire and others 2012](https://arxiv.org/abs/1111.1793), "The Implications of M Dwarf Flares on the
  Detection and Characterization of Exoplanets at Infrared Wavelengths", The Astronomical Journal 143, 12
  (the first third read word for word through the fetch tool): visible and near-infrared light at once on
  three flare stars; earlier reports of infrared dips during flares.
- [Flaccomio and others 2018](https://arxiv.org/abs/1807.08525), "A multi-wavelength view of magnetic flaring
  from PMS stars", Astronomy and Astrophysics 620, A55 (the first third read word for word through the fetch
  tool): flares of young stars in visible, infrared and X-ray light at once.
- [NEOWISE explanatory supplement](https://irsa.ipac.caltech.edu/data/WISE/docs/release/NEOWISE/expsup/sec2_1.html)
  (search summary only): the size of the archive of single exposures.
- [Arnold 2005](https://arxiv.org/abs/astro-ph/0503580), "Transit Lightcurve Signatures of Artificial
  Objects", The Astrophysical Journal 627, 534 (the abstract, through the fetch tool, 4 December): transits of
  artificial objects as attention-getting signals.
- [AAS journals, manuscript preparation](https://journals.aas.org/manuscript-preparation/) (through the fetch
  tool, 4 December): the abstract is one paragraph of not more than 250 words that sums up content and
  conclusions.
- [Howard and others 2023](https://arxiv.org/abs/2310.03792), "Characterizing the Near-infrared Spectra of
  Flares from TRAPPIST-1 During JWST Transit Spectroscopy Observations", and
  [Shapiro and others 2026](https://arxiv.org/abs/2601.00386), "Molecular hydrogen controls the temperatures of
  flares on TRAPPIST-1" (the abstracts, through the fetch tool, 4 December): how cool flares are in the
  infrared.
- [WISE Post-Cryo Release Explanatory Supplement, introduction (2013 release)](https://irsa.ipac.caltech.edu/data/WISE/docs/release/All-Sky/expsup/sec8_1di.html)
  and [the same for the preliminary release of 2012](https://irsa.ipac.caltech.edu/data/WISE/docs/release/All-Sky/expsup/sec8_1d.html)
  (both read through the fetch tool on 4 December): the months without coolant, 29 September 2010 to
  1 February 2011, and their poorer photometry.
