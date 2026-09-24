#!/usr/bin/env bash
# Unreal launcher for this machine -- a small stand-in for the Windows Epic launcher.
#
# Double-click "Unreal Launcher" in the app menu, or run:
#   scripts/unreal_launcher.sh            # menu window
#   scripts/unreal_launcher.sh 54         # UE 5.4 editor, our 5.4 project (Fab works here)
#   scripts/unreal_launcher.sh 54-browser # UE 5.4 project browser (new / other projects)
#   scripts/unreal_launcher.sh 52         # UE 5.2 editor, our working 5.2 project
#   scripts/unreal_launcher.sh 52-browser # UE 5.2 project browser
#
# Editor logs go to ~/hercules_ws/launcher_logs/.
# It refuses to open a project that an editor already has open (two editors on one
# project corrupt each other's saves), and warns if a simulator is serving RPC.
set -u

UE54=/home/holetown/hercules_ws/UE_5.4/Engine/Binaries/Linux/UnrealEditor
UE52=/home/holetown/hercules_ws/UE_5.2/Engine/Binaries/Linux/UnrealEditor
PROJ54=/home/holetown/hercules_ws/HERCULES54/Unreal/Environments/Blocks/Blocks.uproject
PROJ52=/home/holetown/hercules_ws/HERCULES/Unreal/Environments/Blocks/Blocks.uproject
LOGDIR=/home/holetown/hercules_ws/launcher_logs
mkdir -p "$LOGDIR"

say() {  # message to the window if there is one, else the terminal
    if [ -n "${DISPLAY:-}${WAYLAND_DISPLAY:-}" ] && command -v zenity >/dev/null; then
        zenity --"$1" --width=420 --text="$2" 2>/dev/null
    else
        printf "%b\n" "$2"
    fi
}

choice="${1:-}"
if [ -z "$choice" ]; then
    choice=$(zenity --list --title="Unreal Launcher" --width=560 --height=320 \
        --text="Choose what to open" --column=key --column="Open" --hide-column=1 \
        "54"         "UE 5.4 — our project (HERCULES54, Fab, Rural Australia)" \
        "54-browser" "UE 5.4 — project browser (new or other project)" \
        "52"         "UE 5.2 — our working simulator project (HERCULES)" \
        "52-browser" "UE 5.2 — project browser" 2>/dev/null) || exit 0
fi

case "$choice" in
    54)         ue=$UE54; proj=$PROJ54 ;;
    54-browser) ue=$UE54; proj="" ;;
    52)         ue=$UE52; proj=$PROJ52 ;;
    52-browser) ue=$UE52; proj="" ;;
    *) say error "Unknown choice: $choice (use 54, 54-browser, 52, 52-browser)"; exit 1 ;;
esac

[ -x "$ue" ] || { say error "Engine not found:\n$ue"; exit 1; }

# never open the same project twice (match the exact project path argument)
if [ -n "$proj" ] && ps -eo args | awk -v p="$proj" '$1 ~ /UnrealEditor$/ { for (i = 2; i <= NF; i++) if ($i == p) f = 1 } END { exit !f }'; then
    say warning "An editor already has this project open:\n$proj\n\nSwitch to that window instead."
    exit 0
fi
if ss -ltn 2>/dev/null | grep -qE '127.0.0.1:4145[12]'; then
    say warning "A simulator is already serving RPC (ports 41451/41452).\nThe editor will open, but Play will clash with it until that simulator is stopped."
fi

log="$LOGDIR/$(date +%Y%m%d_%H%M%S)_${choice}.log"
if [ -n "$proj" ]; then
    setsid nohup "$ue" "$proj" -stdout -FullStdOutLogOutput >"$log" 2>&1 </dev/null &
else
    setsid nohup "$ue" -stdout -FullStdOutLogOutput >"$log" 2>&1 </dev/null &
fi
echo "started $choice (PID $!) — log: $log"
