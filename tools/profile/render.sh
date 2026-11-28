#!/usr/bin/env bash
# Render plates on the lab server: ./render.sh
set -euo pipefail
cd "$(dirname "$0")"
O=(-n -i ~/.ssh/id_ed25519_piai_render -o IdentitiesOnly=yes -o BatchMode=yes -o StrictHostKeyChecking=yes)
C=(-i ~/.ssh/id_ed25519_piai_render -o IdentitiesOnly=yes -o BatchMode=yes -o StrictHostKeyChecking=yes)
R=lzq@10.16.4.51; RW=piai-render/work/gh-plates
ssh "${O[@]}" $R "rm -rf ~/$RW && mkdir -p ~/$RW/out"
scp "${C[@]}" -q render_plates.mjs plates.json $R:$RW/
ssh "${O[@]}" $R "source ~/piai-render/env.sh >/dev/null && cd ~/$RW && nice -n 10 timeout 180 node render_plates.mjs plates.json out"
rm -rf plates && mkdir -p plates
scp "${C[@]}" -q "$R:$RW/out/*.png" plates/
ssh "${O[@]}" $R "rm -rf ~/$RW"
ls plates | wc -l
