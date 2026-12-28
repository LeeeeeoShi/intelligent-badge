#!/bin/bash
set -eu
cd "$(dirname "$0")"
export KC="${KC:-/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli}"
export KP="${KP:-/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3}"
export EV="$(mktemp -d)"
echo "Isolated review: $EV"
cp -R 工程 "$EV/"
cp *.py "$EV/"
mkdir "$EV/结构"
cp 结构/{STEP实读.csv,J2.step} "$EV/结构/"
cd "$EV"
set -eu
export TMPDIR="$EV/temp/"
mkdir -p "$TMPDIR"
"$KC" version
for b in Pro21_c50 Link51; do
 f="工程/$b/$b"
 mkdir -p "审查/$b"
 d=审查/$b
 shasum -a 256 "$f.kicad_pcb" "$f.kicad_pro" "$f.kicad_sch"
 "$KC" sch erc --severity-all --format json -o "$d/erc.json" "$f.kicad_sch"
 for state in input refill saved; do
  set --
  if [ "$state" = refill ];then set -- --refill-zones --save-board;fi
  "$KC" pcb drc --all-track-errors --severity-all --schematic-parity "$@" --format json -o "$d/$state.json" "$f.kicad_pcb"
 done
 shasum -a 256 "$f.kicad_pcb" "$f.kicad_pro" "$f.kicad_sch"
 "$KC" sch export netlist --format kicadxml -o "$d/nets.xml" "$f.kicad_sch"
 "$KC" pcb export pos --side both --format csv --units mm -o "$d/位置.csv" "$f.kicad_pcb"
 "$KC" pcb export drill --format excellon --excellon-units mm --excellon-zeros-format decimal -o "$d/" "$f.kicad_pcb"
 "$KC" pcb export gerbers -o "$d/" --layers F.Paste,B.Paste,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts "$f.kicad_pcb"
done

"$KP" extract.py
"$KP" layers.py
python3 production.py
python3 fold.py
python3 fit.py
python3 check.py
