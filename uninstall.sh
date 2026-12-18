#!/usr/bin/env bash
set -euo pipefail

STATE_HOME="${XDG_STATE_HOME:-$HOME/.local/state}"
STATE_DIR="$STATE_HOME/nitro-audio"
POINTER="$STATE_DIR/latest-install"

if [[ ! -s "$POINTER" ]]; then
  echo "No Nitro Audio installation manifest found at $POINTER" >&2
  exit 1
fi
MANIFEST="$(<"$POINTER")"
if [[ ! -f "$MANIFEST" ]]; then
  echo "Installation manifest is missing: $MANIFEST" >&2
  exit 1
fi

TARGET=""
BACKUP_DIR=""
while IFS=$'\t' read -r kind value; do
  case "$kind" in
    TARGET) TARGET="$value" ;;
    BACKUP) BACKUP_DIR="$value" ;;
  esac
done < "$MANIFEST"
if [[ -z "$TARGET" || -z "$BACKUP_DIR" || ! -d "$TARGET" ]]; then
  echo "Manifest is invalid or preset directory no longer exists." >&2
  exit 1
fi

printf 'This will undo the latest Nitro Audio preset installation in:\n  %s\n' "$TARGET"
read -r -p "Continue? [y/N] " answer
case "$answer" in y|Y|yes|YES) ;; *) echo "Cancelled."; exit 0 ;; esac

while IFS=$'\t' read -r kind name; do
  case "$kind" in
    NEW)
      rm -f -- "$TARGET/$name"
      echo "Removed: $name"
      ;;
    SAVED)
      if [[ -f "$BACKUP_DIR/$name" ]]; then
        cp -a -- "$BACKUP_DIR/$name" "$TARGET/$name"
        echo "Restored previous file: $name"
      else
        echo "Backup missing; left in place: $name" >&2
      fi
      ;;
  esac
done < "$MANIFEST"
rm -f -- "$POINTER"
echo "Latest Nitro Audio installation rolled back. Older backup snapshots were retained."
