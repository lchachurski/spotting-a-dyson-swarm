# Pilot: TESS full-frame light curves for the flagged stars (14 November 2026)

First scripts for the next data source. They are a pilot: written in one morning, not yet reviewed, and not
part of the tool's command line. Each takes the `flarestack` folder and a download folder:

    cd flarestack
    .venv/bin/python extra/ffi_pilot/list_and_read.py . data_ffi     # which full-frame curves exist, fetch and describe the unused sectors
    .venv/bin/python extra/ffi_pilot/crosscheck.py . data_ffi        # sectors with both kinds of data: same flares, same measure?
    .venv/bin/python extra/ffi_pilot/same_flares.py . data_ffi       # the search's own big flares in the other processing
    .venv/bin/python extra/ffi_pilot/new_sectors.py . data_ffi       # big flares in sectors the search never used (TESS-SPOC files)
    .venv/bin/python extra/ffi_pilot/new_sectors_qlp.py . data_ffi   # the same from the QLP files, three of their brightness columns

    .venv/bin/python extra/ffi_pilot/look.py . data_ffi extra/ffi_pilot/look_270491761.png   # four new flares by eye
    .venv/bin/python extra/ffi_pilot/look.py . data_ffi extra/ffi_pilot/look_159510452.png 159510452 3353.85,3354.85,3456.12,3462.49,3462.99,3464.80,3650.29

    .venv/bin/python extra/ffi_pilot/local_baseline.py . data_ffi     # steadier measure: each flare against its own baseline

    .venv/bin/python extra/ffi_pilot/local_profile.py . data_ffi      # hour by hour, and five choices of baseline

    .venv/bin/python extra/ffi_pilot/count_sectors.py .                # unused full-frame sectors of all catalogue stars with curves (catalogue questions only)

Results and their limits: `notes/idea-1-flare-reflex/test-06-fresh-sectors.md`.
