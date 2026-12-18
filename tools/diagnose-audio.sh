#!/usr/bin/env bash
set -u
OUT="$HOME/nitro-audio-diagnostic"
mkdir -p "$OUT"
REPORT="$OUT/report.txt"
: > "$REPORT"
section() { printf '\n\n===== %s =====\n' "$1" | tee -a "$REPORT"; }
run() {
  local label="$1"; shift
  printf '\n--- %s ---\n' "$label" >> "$REPORT"
  if command -v "$1" >/dev/null 2>&1; then
    "$@" >> "$REPORT" 2>&1 || true
  else
    printf 'Command not installed: %s\n' "$1" >> "$REPORT"
  fi
}
section "SYSTEM"
run "Kernel" uname -a
run "Distribution" cat /etc/os-release
run "Audio hardware" lspci -nnk
run "ALSA cards" cat /proc/asound/cards
run "ALSA codec" bash -c 'for f in /proc/asound/card*/codec#*; do echo "--- $f ---"; cat "$f"; done'
section "PIPEWIRE"
run "wpctl status" wpctl status
run "PipeWire version" pipewire --version
run "WirePlumber version" wireplumber --version
run "Pulse sinks" pactl list short sinks
run "Pulse cards" pactl list short cards
section "EASYEFFECTS"
run "EasyEffects version" easyeffects --version
run "EasyEffects process" pgrep -a easyeffects
section "BLUETOOTH"
run "Bluetooth devices" bluetoothctl devices
section "SERVICES"
run "PipeWire service" systemctl --user status pipewire
run "WirePlumber service" systemctl --user status wireplumber
printf '\nReport written to %s\n' "$REPORT"
printf 'Review it for hostnames, Bluetooth MACs, usernames, and other identifiers before sharing.\n'
