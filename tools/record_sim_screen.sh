#!/usr/bin/env bash
# Screen video of the running simulator window (SIMULATION ONLY; read-only, never sends commands to the simulator).
#   tools/record_sim_screen.sh start OUT.webm [FPS]   start recording the Unreal simulator window (default 10 fps)
#   tools/record_sim_screen.sh stop                   stop and finalise the file (EOS, so the WebM is playable)
#   tools/record_sim_screen.sh status
# GStreamer: ximagesrc (window by xid) -> VP8 (realtime) -> WebM. x264 is not installed on this machine.
# The window's screen area is captured (root window, fixed rectangle), as shown on screen: if another window covers it,
# the covering window is recorded. Capturing by xid died with X BadMatch (X_ShmGetImage) when the window was moved,
# resized or minimised mid-recording (2026-10-06 demo: 0.8 s of video); a root rectangle cannot fail that way.
set -u
PIDF=/tmp/record_sim_screen.pid
case "${1:-}" in
  start)
    OUT=${2:?usage: start OUT.webm [FPS]}; FPS=${3:-10}
    [ -f $PIDF ] && kill -0 "$(cat $PIDF)" 2>/dev/null && { echo "already recording (pid $(cat $PIDF))"; exit 1; }
    XID=$(xwininfo -root -tree | grep -E '"UnrealEditor"' | grep -oE '0x[0-9a-f]+' | head -1)
    [ -n "$XID" ] || { echo "simulator window not found"; exit 2; }
    mkdir -p "$(dirname "$OUT")"
    G=$(xwininfo -id $XID); gx=$(awk '/Absolute upper-left X/{print $NF}' <<<"$G"); gy=$(awk '/Absolute upper-left Y/{print $NF}' <<<"$G")
    gw=$(awk '/Width:/{print $NF}' <<<"$G"); gh=$(awk '/Height:/{print $NF}' <<<"$G")
    gx=$((gx<0?0:gx)); gy=$((gy<0?0:gy)); ex=$(( (gx+gw-1)/2*2+1 )); ey=$(( (gy+gh-1)/2*2+1 ))  # even width/height for VP8
    nohup gst-launch-1.0 -e ximagesrc startx=$gx starty=$gy endx=$ex endy=$ey use-damage=false show-pointer=false \
      ! video/x-raw,framerate=$FPS/1 ! videoconvert ! videoscale ! video/x-raw,width=960,height=540 \
      ! vp8enc deadline=1 cpu-used=8 target-bitrate=1500000 threads=4 ! webmmux ! filesink location="$OUT" \
      > "${OUT%.webm}.gst.log" 2>&1 &
    P=$!; echo $P > $PIDF; sleep 2
    kill -0 $P 2>/dev/null || { echo "recorder died at start:"; tail -3 "${OUT%.webm}.gst.log"; rm -f $PIDF; exit 3; }
    echo "recording window $XID area ${gx},${gy}-${ex},${ey} -> $OUT (pid $P, $FPS fps)" ;;
  stop)
    [ -f $PIDF ] || { echo "not recording"; exit 0; }
    P=$(cat $PIDF); kill -INT "$P" 2>/dev/null
    for _ in $(seq 1 30); do kill -0 "$P" 2>/dev/null || break; sleep 0.5; done
    kill -0 "$P" 2>/dev/null && kill -9 "$P"; rm -f $PIDF; echo "stopped" ;;
  status)
    [ -f $PIDF ] && kill -0 "$(cat $PIDF)" 2>/dev/null && echo "recording (pid $(cat $PIDF))" || echo "not recording" ;;
  *) sed -n 2,7p "$0"; exit 1 ;;
esac
