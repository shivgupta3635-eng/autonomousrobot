#!/usr/bin/env bash
set -euo pipefail

workspace_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
launcher="$workspace_root/src/smayaautonomous/scripts/start_robot_eyes.sh"
autostart_dir="${XDG_CONFIG_HOME:-$HOME/.config}/autostart"
desktop_file="$autostart_dir/smaya-robot-eyes.desktop"

if [[ "${1:-}" == '--remove' ]]; then
    rm -f "$desktop_file"
    printf 'Removed %s\n' "$desktop_file"
    exit 0
fi

if [[ ! -x "$workspace_root/install/smayaautonomous/lib/smayaautonomous/robot_eyes" ]]; then
    printf 'Build smayaautonomous before installing autostart.\n' >&2
    exit 1
fi

mkdir -p "$autostart_dir"
cat > "$desktop_file" <<EOF
[Desktop Entry]
Type=Application
Name=Smaya Robot Eyes
Comment=Animated idle face for the robot screen
Exec="$launcher"
TryExec="$launcher"
Terminal=false
X-GNOME-Autostart-enabled=true
EOF
chmod +x "$desktop_file"
printf 'Installed desktop autostart: %s\n' "$desktop_file"
