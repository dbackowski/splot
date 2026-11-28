#!/bin/bash
# Regenerates docs/screenshot.png for the README: a partly solved puzzle (optionally with a rule explanation open).
# Usage: docs/screenshot.sh        (needs Google Chrome; set CHROME=... if it lives elsewhere)
# If a data change alters the puzzle for CODE, pick another code and update FILL (words to type in) and TIP.
set -euo pipefail
CODE=2-niebo               # <level>-<seed>
FILL="serce rozum logika"   # answers already typed in (must be open tiles of this puzzle)
TIP=${TIP-}                # optionally open the explanation of the first edge of this type (e.g. TIP=HIP)
W=1200; H=860
CHROME=${CHROME:-"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"}

cd "$(dirname "$0")/.."
python3 web/assemble.py >/dev/null
OUT=${OUT:-docs/screenshot.png}
srv=; tmp=$(mktemp -d); trap '[ -n "$srv" ] && { kill $srv 2>/dev/null; wait $srv 2>/dev/null || true; }; rm -rf "$tmp"' EXIT
cp web/index.html web/splot-data.json "$tmp/"

# saved game state (same shape as page.html's localStorage) + index of the edge whose explanation to open
state=$(CODE=$CODE FILL=$FILL TIP=$TIP node -e '
  const W=require("./web/engine.js"), X=W.buildIndex(require("./web/splot-data.json"));
  const [lv,seed]=process.env.CODE.split("-"), P=W.generate(X,seed,+lv), vals={};
  for(const w of process.env.FILL.split(" ")){ const k=P.solution.indexOf(w);
    if(k<0||P.givens.includes(k)) throw new Error(`"${w}" is not an open tile of ${process.env.CODE}`); vals[k]=w; }
  const tip=process.env.TIP ? P.edges.findIndex(e=>e.t===process.env.TIP) : -1;
  if(process.env.TIP&&tip<0) throw new Error(`no ${process.env.TIP} edge`);
  const S={[process.env.CODE]:{vals,hints:0,checks:0,elapsed:83,solved:false,started:true}};
  console.log(JSON.stringify({save:{S,c:{1:0,2:0,3:0},level:+lv},tip}));')

cat > "$tmp/shot.html" <<EOF
<!doctype html><meta charset="utf-8"><body style="margin:0"><script>
const s=$state; localStorage.setItem('splot-gen-v1',JSON.stringify(s.save));
const f=document.createElement('iframe'); f.src='index.html#$CODE'; f.style='width:${W}px;height:${H}px;border:0'; document.body.append(f);
if(s.tip>=0) f.onload=()=>setTimeout(()=>f.contentDocument.querySelector('.pill[data-k="'+s.tip+'"]').click(),2000);
</script>
EOF

port=8777; (cd "$tmp" && exec python3 -m http.server $port >/dev/null 2>&1) & srv=$!; sleep 1
"$CHROME" --headless=new --disable-gpu --hide-scrollbars --window-size=$W,$H --virtual-time-budget=8000 \
  --screenshot="$PWD/$OUT" "http://localhost:$port/shot.html" >/dev/null 2>&1
echo "wrote $OUT ($(($(wc -c < "$OUT")/1024)) KB)"
