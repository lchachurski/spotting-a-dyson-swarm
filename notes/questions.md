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
