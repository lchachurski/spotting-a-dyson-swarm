# Test 06: fresh sectors for the three flagged stars

| | |
|---|---|
| Idea | 1, flare reflex |
| Status | done; the pilot measures are superseded by the full search in 5.8 |
| Dates | 14 November 2026 |
| Data | TESS full-frame light curves at MAST for the three flagged stars, in two processings (TESS-SPOC and QLP), and their 2-minute light curves for comparison |
| Cost | expected: a few MB, about an hour of work. Real so far: 174 MB kept in `flarestack/data_ffi/` (the comparison needed the 2-minute files of every sector too), about a minute of download, seconds of computing; no money |
| Tool | pilot scripts in `flarestack/extra/ffi_pilot/`; they reuse stage 1 of `flarestack.py` unchanged |
| Result in one line | With its fresh sectors run through the full search, TIC 270491761 no longer passes every check and TIC 159510452 falls well below the threshold. TIC 176980970 has no fresh data that can be used and stays the one flagged TESS star. The extra light itself is real: it also shows in the full-frame processing of the same sectors. |

## 1. Question

Two questions about the stars from [test 03](test-03-three-flagged-stars.md):

1. Is the extra light after their big flares a property of the star, or of one set of files?
2. Does it repeat after big flares in sectors that played no part in picking the stars?

## 2. What each reading predicts

| Reading | Same flares, other processing | New big flares |
|---|---|---|
| Reflex | the same extra light | the same step again |
| Ordinary afterglow of a star picked as the oddest of 2,157 | the same extra light | extra light again, but less than in the flares that got the star picked |
| Fault of the 2-minute files | gone | nothing |

The measure used here (section 4) is positive for a step and for an afterglow alike. So a positive value in
new sectors settles nothing between those two. Only a clear zero would count against a step.

## 3. Data

Full-frame light curves exist for most sectors. TESS took its full images every 30 minutes up to sector 26,
every 10 minutes in sectors 27 to 55, and every 200 seconds from sector 56 on (*Known*).

| | 2-minute sectors (used by the search) | Full-frame only (new) |
|---|---|---|
| TIC 176980970 | 40 sectors, 1 to 98 | 32, 33 (10 minutes) |
| TIC 270491761 | 17 sectors, 14 to 84 | 74, 75, 76, 77, 80, 81 (200 seconds) |
| TIC 159510452 | 11 sectors, 19 to 59 | 14, 25, 26 (30 minutes); 73, 74, 75, 79, 86 (200 seconds) |

Two processings of the full images are at MAST:

- **TESS-SPOC.** Same file layout as the 2-minute files, so the tool reads them as they are.
- **QLP.** Three brightness columns: `SAP_FLUX` (raw), `SYS_RM_FLUX` (instrument effects removed) and
  `DET_FLUX` (slow changes filtered out by QLP itself).

## 4. Method

- **Measure.** As in `extra/skipped_flares.py`: the mean brightness from the end of the flare to the end of
  the flagged step (7.5 hours after the peak for TIC 176980970, 3 hours for the other two), minus the mean of
  the 3 hours after that. Taken from the detrended curve in 10-minute bins, with no model.
- **Big flare.** Energy at least that of the smallest flare the search averaged for that star (30 seconds of
  equivalent duration for TIC 270491761 and for TIC 159510452).
- **Usable.** At least half of the bins present in both windows, and no other big flare from 3 hours before
  the flare to the end of the comparison hours.
- **Noise.** The spread of the same measure at 20,000 random moments of the same curve.
- **Same flares, other processing.** The flare list of the 2-minute data is handed to the full-frame curve, so
  both are measured at exactly the same flares.

The slow start: list and read the files; run stage 1 on them as it is; measure the new sectors; cross-check on
sectors that have both kinds of data; measure the search's own flares in the other processing; repeat the new
sectors with the second processing.

## 5. Results

### 5.1 The reader works

| | Rotation from full-frame files | Rotation from 2-minute files | New sectors: points, days, flares found |
|---|---|---|---|
| TIC 176980970 | 0.613 to 0.615 d | 0.614 d | 6,950 points, 48 days, 1 flare |
| TIC 270491761 | 1.92 to 1.98 d | 1.97 d | 46,732 points, 110 days, 19 flares |
| TIC 159510452 | 1.80 to 1.83 d | 1.81 d | 39,770 points, 96 days, 17 flares (200 s); 3,513 points, 74 days, 7 flares (30 min) |

Too few flares in the new sectors for the full pipeline, which needs 20. Hence the direct measure.

### 5.2 Cross-check on sectors that have both kinds of data

TIC 270491761, sectors 57 and 84 (2-minute and 200-second data of the same weeks):

| Flare (day) | 2-minute: height, energy | Full-frame: height, energy | Measure, 2-minute | Measure, full-frame |
|---|---|---|---|---|
| 2856.80 | 10.1%, 63 s | 10.2%, 59 s | not usable | +2,273 ppm |
| 2867.11 | 1.9%, 36 s | not found | not usable | |
| 2872.85 | 6.5%, 101 s | 6.3%, 114 s | +507 ppm | +1,668 ppm |
| 2876.95 | 2.4%, 46 s | 2.5%, 61 s | +2,135 ppm | +13 ppm |
| 3603.93 | 2.9%, 57 s | 2.5%, 57 s | not usable | not usable |

The same flares are found with the same heights and energies; one small flare is missed in the coarser data.
The measure of a single flare differs between the two by 1,000 to 2,000 ppm. At 10-minute sampling the
heights are smeared lower (5.3), as expected.

### 5.3 Same flares, other processing

The flares the search averaged, measured in the 2-minute data and in the TESS-SPOC full-frame data of the
same sectors (only sectors sampled every 200 seconds or 10 minutes):

| | Flares the search averaged | Of these in such sectors, usable in both | 2-minute | Full-frame | Flare by flare |
|---|---|---|---|---|---|
| TIC 176980970 | 14 (all: +1,843 ± 417 ppm) | 6 | +2,972 ± 638 ppm | +2,298 ± 754 ppm | correlation 0.93, difference scatters by 1,088 ppm |
| TIC 270491761 | 12 (all: +2,246 ± 420 ppm) | 8 | +2,607 ± 515 ppm | +1,603 ± 550 ppm | correlation 0.74, 1,344 ppm |
| TIC 159510452 | 15 (all: +2,682 ± 539 ppm) | 13 | +2,666 ± 579 ppm | +2,281 ± 542 ppm | correlation 0.66, 2,153 ppm |

The extra light is there in the second processing, at 61% to 86% of the 2-minute value. Heights at 10-minute
sampling come out lower, typically about half of the 2-minute heights (for example 31.9% and 13.2%).

### 5.4 New big flares

| | The step predicts | TESS-SPOC | QLP `SAP_FLUX` | QLP `SYS_RM_FLUX` | QLP `DET_FLUX` |
|---|---|---|---|---|---|
| TIC 176980970 | +1,258 ppm | no big flare in sectors 32 and 33 | | | |
| TIC 270491761 | +2,007 ppm | 3 usable of 8: −1,141 ± 795 | 6 of 11: +1,151 ± 1,245 | 6 of 11: +1,076 ± 1,221 | 9 of 11: +1,200 ± 528 |
| TIC 159510452 (200-second sectors) | +1,360 ppm | 6 usable of 15: +626 ± 717 | 7 of 16: +2,460 ± 881 | 7 of 16: +2,245 ± 866 | 14 of 16: +1,220 ± 523 |

The same new flare of TIC 270491761 in the four versions (ppm):

| Flare (day) | TESS-SPOC | QLP `SAP_FLUX` | QLP `SYS_RM_FLUX` | QLP `DET_FLUX` |
|---|---|---|---|---|
| 3324.86 | −3,305 | −706 | −1,888 | −889 |
| 3363.21 | −1,135 | −3,079 | −2,019 | −262 |
| 3495.60 | +1,017 | −390 | −685 | +1,012 |
| 3502.59 | not usable | +8,048 | +8,071 | +8,485 |

- The two processings give different answers for the same sectors. For TIC 270491761 the TESS-SPOC mean is
  below zero and the QLP means are above; most of the QLP mean comes from the single flare of day 3502.59.
- Smaller flares of TIC 270491761 in the new sectors: +1,808 ± 616 ppm in TESS-SPOC (5 usable, all positive),
  +438 ± 1,525 in QLP `SAP_FLUX` (4 usable), +264 ± 599 in QLP `DET_FLUX` (7 usable).
- The three 30-minute sectors of TIC 159510452 give one usable big flare and no noise estimate: nothing.

**By eye** (`flarestack/extra/ffi_pilot/look_270491761.png`, the four flares of the table above, brightness
as delivered, no rotation removed): after three of them nothing stands out in the flagged hours beyond slow
drifts of about 0.3%, which differ between the versions. The fourth, day 3502.59, fades smoothly from +2% at
one hour to zero at about seven hours in all versions: a long ordinary afterglow, and the reason for its
+8,000 ppm. None shows a level step with a sudden end.

The other seven new big flares of TIC 270491761 (`look_270491761_rest.png`) and seven of TIC 159510452
(`look_159510452.png`) look the same: a decay within about an hour, then slow drifts of 0.3% and more that
differ between the versions. One has a second flare three hours after the first; two run into the end of the
data. Brightness in hours 1.5 to 3 minus hours 3 to 6, as delivered, scatters between −0.37% and +0.41% from
flare to flare, with a mean near zero once the long afterglow of day 3502.59 is set aside. No level step with a
sudden end in any of the 18.

### 5.5 A steadier measure: each flare against its own baseline

Tried at 08:24 because slow drifts made the first measure depend on the processing. A parabola is fitted to
the brightness as delivered from 5 hours to 24 minutes before the flare and from 6.5 to 10 hours after it;
the measure is the mean above that curve from the end of the flare to 3 hours after the peak. No rotation
removal is involved, so no flare is lost for lack of data one turn earlier or later
(`extra/ffi_pilot/local_baseline.py`).

| | TIC 270491761 | TIC 159510452 |
|---|---|---|
| 2-minute data, the search's flares | 12: +1,543 ± 442 ppm | 15: +2,695 ± 1,083 ppm |
| 2-minute data, smaller flares | 32: +1,011 ± 291 | 28: −214 ± 298 |
| New sectors, big flares, TESS-SPOC | 8 of 8: +1,336 ± 1,288 | 15 of 15: +1,073 ± 577 |
| New sectors, big flares, QLP raw | 9 of 11: +1,576 ± 1,265 | 15 of 16: +2,372 ± 643 |
| New sectors, smaller flares, TESS-SPOC | 10: +1,001 ± 384 | 1 |
| The 3 hours after the flagged hours, new big flares | +219 and +754 | +203 and +934 |
| The same measure at random moments (should be zero) | −8, −75, −27 | −116, −35, +44 |

Errors are from the scatter between the flares.

- **TIC 159510452:** the extra light repeats after new big flares, in both processings, and is absent after
  its smaller flares.
- **TIC 270491761:** not settled. The means are carried by two long afterglows (+5,884 and +7,942 ppm in
  TESS-SPOC, +11,221 in QLP); the median new big flare shows +375 and +285 ppm, against +1,867 for the flares
  the search averaged. Its smaller flares show about +1,000 ppm in old and new data alike.
- **TIC 176980970:** the measure does not work. The star turns in 14.7 hours, which a parabola over 15 hours
  cannot follow, and its 7.5-hour step overlaps the hours used for the baseline.
- The measure adds up afterglow and step. It says whether the light is there, not what it is.

### 5.6 Hour by hour, and how much the baseline matters

Brightness above each flare's own baseline, in ppm, mean with the error from the scatter between flares
(`extra/ffi_pilot/local_profile.py`):

| TIC 270491761 | Flares | 1 to 2 h | 2 to 3 h | 3 to 4 h | 4 to 5 h | 5 to 6 h |
|---|---|---|---|---|---|---|
| 2-minute data, the search's flares | 12 | +1,730 ± 461 | +1,345 ± 538 | +193 ± 371 | +17 ± 266 | +35 ± 296 |
| 2-minute data, smaller flares | 32 | +1,177 ± 289 | +846 ± 349 | +857 ± 378 | +462 ± 229 | +228 ± 189 |
| New sectors, big flares, TESS-SPOC | 8 | +1,495 ± 1,217 | +677 ± 1,381 | +466 ± 1,148 | −54 ± 823 | +590 ± 730 |
| New sectors, big flares, QLP raw | 9 | +2,761 ± 1,801 | +842 ± 1,223 | +702 ± 867 | +1,045 ± 497 | +880 ± 647 |
| New sectors, smaller flares, TESS-SPOC | 10 | +1,124 ± 404 | +877 ± 494 | +653 ± 687 | +364 ± 463 | +546 ± 675 |

| TIC 159510452 | Flares | 1 to 2 h | 2 to 3 h | 3 to 4 h | 4 to 5 h | 5 to 6 h |
|---|---|---|---|---|---|---|
| 2-minute data, the search's flares | 15 | +2,702 ± 615 | +1,900 ± 1,188 | +777 ± 747 | +390 ± 597 | +389 ± 424 |
| 2-minute data, smaller flares | 28 | −291 ± 352 | −141 ± 304 | −271 ± 415 | −192 ± 466 | −402 ± 408 |
| New sectors, big flares, TESS-SPOC | 15 | +1,768 ± 779 | +476 ± 543 | +591 ± 596 | −81 ± 464 | +368 ± 517 |
| New sectors, big flares, QLP raw | 15 | +3,464 ± 928 | +1,456 ± 682 | +1,781 ± 813 | +544 ± 612 | +553 ± 803 |

- **TIC 270491761, the flares that got it flagged:** two hours at about +0.15%, then nothing from hour 3 on.
  The flagged shape survives a completely different way of removing the star's own changes. The median flare
  shows it more sharply: +2,074, +1,975, +247, −24, +16 ppm.
- **TIC 270491761, its smaller flares:** a slow fade over five hours, in old and new data. That is the shape of
  an ordinary afterglow, and it is odd next to the big flares, whose light ends sooner.
- **TIC 270491761, new big flares:** too few and too scattered. The median new big flare shows extra light in
  the first hour only (+1,068, −231, −234, +193, −168 ppm in TESS-SPOC; +998, −504, −1, +984, +1,059 in QLP).
  That leans against a repeat of the level two hours, weakly.
- **TIC 159510452:** flagged flares and new big flares both fade steadily from hour 1; smaller flares show
  nothing. This reads as an ordinary afterglow after big flares, in old and new data.

The mean of hours 1 to 3 under five baselines (straight line, parabola, cubic, and the parabola with two other
choices of hours):

| | 2-minute, the search's flares | New big flares, TESS-SPOC | New big flares, QLP raw |
|---|---|---|---|
| TIC 270491761 | +1,401 to +1,994 ppm (errors 344 to 510) | +1,336 to +1,764 (about 1,200) | +1,481 to +2,025 (about 1,250) |
| TIC 159510452 | +2,255 to +2,738 (about 1,100) | +1,073 to +1,848 (556 to 825) | +1,279 to +2,611 (640 to 754) |

The answers do not hinge on the baseline.

### 5.7 How much unused full-frame data the other stars have

Asked of the archive's catalogue only, no light curves fetched (`extra/ffi_pilot/count_sectors.py`, 32
seconds, table in `extra/ffi_pilot/ffi_sector_counts.csv`). For the 2,987 catalogue stars with curves:

| | |
|---|---|
| 2-minute sectors the search used | 36,427 (median 6 per star) |
| Full-frame sectors it never used | 4,263 at 200 seconds, 1,080 at 10 minutes, 1,319 at 30 minutes |
| Stars with at least 1 unused 200-second sector | 976 (450 with 3 or more, 316 with 6 or more) |
| Their gain in data | median +33%; 320 stars gain 50% or more |
| Of the 976, not testable now | 236, of which 191 would reach 12 usable big flares at their present flare rate (*Worked out*) |
| Download for a run on the 976 | about 30 GB: 25 GB to stream their 2-minute files again, 5.1 GB of new files |
| Time | *Guess:* 30 to 45 minutes at last night's rates |

So the unused sectors add about 12% to the data and about 190 testable stars. Their better use is as a second
look at stars the search flags, as done here.

### 5.8 The fresh sectors through the full search

The tool can now read 2-minute and 200-second full-frame data of the same star together
(`flarestack.py ... --ffi`; each stretch of data is handled at its own sampling). So the fresh sectors can go
through the search itself, with its own score and its five checks, against the threshold of the cleaned TESS
search, 6.02 ([test 07](test-07-tess-second-catalogue.md), section 5.9). 11:42, repeated after the bin-width
fix.

| | Sectors added | Flares found | Usable big flares | Score, short window | Score, long window | Outcome |
|---|---|---|---|---|---|---|
| TIC 176980970 | none (its 2 unused sectors are 10-minute data) | 79 | 18 / 14 | −0.92 | 7.92 | unchanged: passes every check |
| TIC 270491761 | 6 | 81 (was 62) | 14 / 13 (was 12 / 12) | 5.53 (was 6.59) | 7.18 (was 6.20) | no longer passes: short window below the threshold, long window not repeatable |
| TIC 159510452 | 5 | 73 (was 56) | 17 / 17 (was 15 / 15) | 4.09 (was 5.80) | 0.41 (was 3.34) | well below the threshold |

TIC 270491761 in detail, short window. Before: earlier half of its flares 3.97 (1,593 ppm), later half 3.96
(1,637 ppm). With the fresh sectors: earlier half 4.69 (1,596 ppm), later half 1.66 (1,065 ppm). The fresh
flares fall into the later half, and there the step weakens. That is what the repeatability check is for. In
the long window the halves disagreed before and still do (1.80 against 4.15).

- **TIC 270491761 is no longer a flagged star.** It rests on two more usable big flares, so this is "does
  not hold up with more data", not "ruled out".
- **TIC 159510452** falls from the chance level to well below it.
- **TIC 176980970** is untouched: no fresh data of the kind the tool reads. Its two 10-minute sectors hold no
  big flare (5.4).
- Checks on the new reader: six stars without full-frame data come out identical to their stored results,
  curves and numbers; the flares found in the fresh sectors are the 19 and 17 of section 5.1; TIC 176980970,
  whose data did not change, gets exactly its old score.

Only the flagged stars have had their fresh sectors added so far. To treat every star alike, the same is being
done for all 901 stars with unused 200-second sectors ([test 08](test-08-tess-with-full-frame-sectors.md)).

## 6. What it rules out, and what it cannot

- **Ruled out:** that the extra light after the flagged flares is a fault of the 2-minute files. It shows in
  the full-frame processing of the same sectors, flare by flare.
- **Not settled for TIC 270491761:** whether it repeats in new sectors. With the first measure, means of 3 to
  14 flares move by more than their quoted noise when the processing changes, and single flares carry them.
- **Yes for TIC 159510452:** the extra light shows after its new big flares in both processings and under five
  baselines (5.5, 5.6), and it fades steadily. An ordinary afterglow does exactly that.
- **Cannot be settled this way:** step or afterglow. Both give a positive measure.
- TIC 176980970, the strongest of the three, has no new big flare. Nothing new can be said about it.

## 7. Open points

- Why the processings differ: which moments each drops, how each removes slow changes, and what the flare of
  day 3502.59 is.
- The noise estimate from random moments looks too small in places (five smaller flares, all positive).
- `DET_FLUX` is filtered by QLP; that filter may remove part of a signal lasting hours (*Guess*, not checked).
- TESS-SPOC keeps few flares usable (3 of 8 and 6 of 15), because many moments are missing in its recent
  sectors and the rotation removal needs data one turn before and after.
- The scripts are a pilot: written in one morning, each run once, not reviewed.
- Not built into the tool yet. A wider run (5.7) needs the tool to handle two sampling rates in one star:
  the flare finder and the noise would have to be set per stretch of data, not per star.

## 8. How to reproduce

    cd flarestack
    .venv/bin/python extra/ffi_pilot/list_and_read.py . data_ffi
    .venv/bin/python extra/ffi_pilot/crosscheck.py . data_ffi
    .venv/bin/python extra/ffi_pilot/same_flares.py . data_ffi
    .venv/bin/python extra/ffi_pilot/new_sectors.py . data_ffi
    .venv/bin/python extra/ffi_pilot/new_sectors_qlp.py . data_ffi

## 9. Corrections and changes

- **14 Nov, 08:16.** The first reading of the new sectors, from the TESS-SPOC files alone, was "the new big
  flares do not repeat the extra light". Minutes later the QLP files gave the opposite sign for the same
  sectors. The reading was withdrawn before it was sent anywhere. Both sets of numbers are in 5.4.

## 10. Sources

- [MAST](https://mast.stsci.edu/): the TESS-SPOC and QLP full-frame light curves and the 2-minute light curves.
- [Quick-Look Pipeline at MAST](https://archive.stsci.edu/hlsp/qlp): description of the QLP light curves.
