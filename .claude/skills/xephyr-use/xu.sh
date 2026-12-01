#!/usr/bin/env bash
# xu.sh — computer-use style actions, locked to the Xephyr screen :99.
# Same tool set as computer-use-mcp (screenshot, click, double_click, type_text,
# key_press, mouse_move, scroll, drag, get_screen_size, get_cursor_position),
# but every action runs on DISPLAY=:99 only, so it can never reach the real desktop.
#
# Usage: xu.sh <tool> [args]   (run with no args for help)

set -euo pipefail

XU_DISPLAY=":99"
export DISPLAY="$XU_DISPLAY"
SHOT_DIR="${XU_SHOT_DIR:-${TMPDIR:-/tmp}}"

die() { echo "xu: $*" >&2; exit 1; }

# Refuse to run unless the Xephyr screen exists (otherwise xdotool would fail
# or, worse, a misconfigured env could point elsewhere).
xdotool getdisplaygeometry >/dev/null 2>&1 || die "display $XU_DISPLAY is not running (start Xephyr first, see the chrome-debug skill)"

# Validate integer coordinates inside the screen.
check_xy() {
  [[ "$1" =~ ^[0-9]+$ && "$2" =~ ^[0-9]+$ ]] || die "coordinates must be non-negative integers: '$1' '$2'"
  read -r w h < <(xdotool getdisplaygeometry)
  (( $1 < w && $2 < h )) || die "($1,$2) is outside the ${w}x${h} screen"
}

usage() {
  cat <<EOF
xu.sh — actions on Xephyr display $XU_DISPLAY only

  screenshot [out.png] [scale_width]   full screen PNG (default \$TMPDIR/xu-shot.png);
                                       scale_width downsizes, coords then need rescaling
  click X Y [left|right|middle]        move and click (default left)
  double_click X Y                     move and double-click (left)
  mouse_move X Y                       move the pointer
  drag X1 Y1 X2 Y2                     left-button drag
  scroll X Y up|down [N]               scroll N notches (default 3) at X,Y
  type_text "text"                     type into the focused element
  key_press KEYS                       xdotool key syntax, e.g. ctrl+a, Return, shift+F10
  get_screen_size                      prints "W H"
  get_cursor_position                  prints "X Y"
  find_window "name substring"         prints the first visible window id matching the name
EOF
}

btn() { case "${1:-left}" in left) echo 1 ;; middle) echo 2 ;; right) echo 3 ;; *) die "button must be left|right|middle" ;; esac; }

tool="${1:-}"; shift || true
case "$tool" in
  screenshot)
    out="${1:-$SHOT_DIR/xu-shot.png}"; scale="${2:-}"
    tmp="$(mktemp --suffix=.xwd)"
    xwd -root -display "$XU_DISPLAY" -silent > "$tmp"
    if [[ -n "$scale" ]]; then
      ffmpeg -loglevel error -y -i "$tmp" -vf "scale=${scale}:-1" "$out"
    else
      ffmpeg -loglevel error -y -i "$tmp" "$out"
    fi
    rm -f "$tmp"; echo "$out"
    ;;
  click)         check_xy "$1" "$2"; xdotool mousemove "$1" "$2" click "$(btn "${3:-left}")" ;;
  double_click)  check_xy "$1" "$2"; xdotool mousemove "$1" "$2" click --repeat 2 --delay 80 1 ;;
  mouse_move)    check_xy "$1" "$2"; xdotool mousemove "$1" "$2" ;;
  drag)
    check_xy "$1" "$2"; check_xy "$3" "$4"
    xdotool mousemove "$1" "$2" mousedown 1 sleep 0.1 mousemove "$3" "$4" sleep 0.1 mouseup 1
    ;;
  scroll)
    check_xy "$1" "$2"; n="${4:-3}"
    case "$3" in up) b=4 ;; down) b=5 ;; *) die "direction must be up|down" ;; esac
    xdotool mousemove "$1" "$2" click --repeat "$n" "$b"
    ;;
  type_text)     xdotool type --delay 20 -- "$1" ;;
  key_press)     xdotool key -- "$1" ;;
  get_screen_size)      xdotool getdisplaygeometry ;;
  get_cursor_position)  xdotool getmouselocation --shell | awk -F= '/^X=/{x=$2} /^Y=/{y=$2} END{print x, y}' ;;
  find_window)   xdotool search --onlyvisible --name "$1" | head -1 ;;
  ""|-h|--help|help) usage ;;
  *) die "unknown tool '$tool' (run without args for help)" ;;
esac

# Small settle delay after actions, like computer-use-mcp.
case "$tool" in click|double_click|mouse_move|drag|scroll|type_text|key_press) sleep 0.1 ;; esac
