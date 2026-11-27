#!/bin/sh
# run_patch.sh NAME RA DEC RADIUS: read one patch of sky and search it, start to finish, without anyone watching.
#   lists (Gaia stars, SPHEREx images) -> read every image -> one table -> search against look-alikes -> fake-cliff test
# Restartable: images already read are skipped. Needs the Mac on power with the lid open.
# Printouts: search_NAME.txt and fake_cliffs_NAME.txt; progress in patch_NAME.log.
cd "$(dirname "$0")" || exit 1
PY=../flarestack/.venv/bin/python
name=$1
$PY patch.py lists --name "$name" --ra "$2" --dec "$3" --radius "$4" || exit 1
$PY patch.py run --name "$name" --workers 24 || exit 1
$PY patch.py finish --name "$name" || exit 1
echo "None" > "out_patch_$name/complete_below_dec.txt"
$PY extra/search3.py "$name" scan > "scan_$name.out" 2>&1 || exit 1
$PY extra/search3.py "$name" judge > "search_$name.txt" 2>&1 || exit 1
$PY extra/fake_cliffs3.py "$name" 2>&1 | grep -v -E "RuntimeWarning|ret = ret" > "fake_cliffs_$name.txt"
echo "$(date '+%Y-%m-%d %H:%M:%S')  patch $name read and searched" >> "patch_$name.log"
