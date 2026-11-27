#!/bin/sh
# when_gaia_is_back.sh NAME RA DEC RADIUS: wait until the Gaia archive answers again, then read and search the patch (run_patch.sh).
# Written on 18 November 2026: the archive showed its "ESDC Archives downtime" page and had aborted the star list of cap5 twice.
# Asks the archive one tiny question every 15 minutes, for at most 24 hours. Machine only; start it detached.
cd "$(dirname "$0")" || exit 1
PY=../flarestack/.venv/bin/python
n=0
while [ $n -lt 96 ]; do
  n=$((n + 1))
  a=$(curl -s -m 60 https://gea.esac.esa.int/tap-server/tap/sync --data-urlencode 'REQUEST=doQuery' --data-urlencode 'LANG=ADQL' --data-urlencode 'FORMAT=csv' --data-urlencode 'QUERY=SELECT TOP 1 source_id FROM gaiadr3.gaia_source' | head -c 9)
  if [ "$a" = "source_id" ]; then
    echo "$(date '+%Y-%m-%d %H:%M:%S')  the Gaia archive answers; asking for the star list of $1"
    if $PY patch.py lists --name "$1" --ra "$2" --dec "$3" --radius "$4"; then
      exec ./run_patch.sh "$@"
    fi
    echo "$(date '+%Y-%m-%d %H:%M:%S')  the star list failed; waiting"
  else
    echo "$(date '+%Y-%m-%d %H:%M:%S')  the Gaia archive does not answer yet"
  fi
  sleep 900
done
echo "$(date '+%Y-%m-%d %H:%M:%S')  gave up after 24 hours"
