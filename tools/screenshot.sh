#!/usr/bin/env bash
# Screenshots on Linux without a monitor, two at a time (JOBS=4 for more).
# Usage: tools/screenshot.sh [folder] [WxH] [shot ...]
# Shots: menu_first menu new_game saves settings market arena cards stall tailor errands rivals versus reward levels land_welcome land_cyndra land_cyndra_<x>,<y> land_nereth land_nereth_<x>,<y> land_start land_iskrak land_szkwalia land_glazomir land_perlosz land_switka land_zgliszcz land_velmo land_fulmi land_kettlo land_rootusk land_umbrelle land_basalda land_rimvald land_glimra land_tarkana land_sirrok land_ossandra land_benthra land_aurelin land_morvane land_mirello land_track land_boss land_caught land_duel land_dark fight_1 fight_2 fight_picture fight_sun fight_boom fight_spikes fight_wave fight_rain fight_dark (default: all)
# impact_<card>,<card>,... (or basic_<hero>): a blow in eight pictures; LAST=1 the last one, FOE=1 I am hit
# GAME_LANG=en: in English
# skill_<card>,<card>,...: four moments of each skill, all in one run (quicker than one by one)
set -euo pipefail
project="$(cd "$(dirname "$0")/.." && pwd)"
out="$(realpath -m "${1:-$project/build/screenshots}")"
size="${2:-1280x720}"
shots=("${@:3}")
(( ${#shots[@]} )) || shots=(menu_first menu new_game saves settings market arena cards stall tailor errands rivals versus reward levels land_welcome land_start land_iskrak land_szkwalia land_glazomir land_perlosz land_switka land_zgliszcz land_velmo land_fulmi land_kettlo land_rootusk land_umbrelle land_basalda land_rimvald land_glimra land_tarkana land_sirrok land_ossandra land_benthra land_aurelin land_morvane land_mirello land_track land_boss land_caught land_duel land_dark fight_1 fight_2 fight_picture fight_sun fight_boom fight_spikes fight_wave fight_rain fight_dark)
mkdir -p "$out"
[[ -f /opt/lavapipe/lvp_icd.json ]] && export VK_ICD_FILENAMES=/opt/lavapipe/lvp_icd.json
export project out size
one() {
    timeout 300 xvfb-run -a -s "-screen 0 ${size}x24" "${GODOT:-godot}" --path "$project" --resolution "$size" \
        --audio-driver Dummy --fixed-fps 60 -s res://tools/screenshot.gd -- "$out" "_$size" "$1" 2>&1 | grep -E "^saved|ERROR|WARNING|  at:" || true
}
export -f one
printf '%s\n' "${shots[@]}" | xargs -P "${JOBS:-2}" -I{} bash -c 'one {}'
