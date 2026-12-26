#!/usr/bin/env bash
set -euo pipefail

if [[ $# -lt 2 || $# -gt 3 ]]; then
  echo "Usage: bash render_thumbnail.sh <input.html> <output.jpg> [preview_380.jpg]" >&2
  exit 2
fi

INPUT_HTML="$1"
OUTPUT_JPG="$2"
PREVIEW_JPG="${3:-}"
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

if [[ ! -f "$INPUT_HTML" ]]; then
  echo "ERROR: Input HTML not found: $INPUT_HTML" >&2
  exit 2
fi

if [[ ! -x "$CHROME" ]]; then
  echo "ERROR: Google Chrome binary not found at $CHROME" >&2
  exit 2
fi

# Resolve absolute input HTML path for file:// URL
ABS_HTML="$(cd "$(dirname "$INPUT_HTML")" && pwd)/$(basename "$INPUT_HTML")"
mkdir -p "$(dirname "$OUTPUT_JPG")"

TMP_PNG="$(mktemp /tmp/nativetype_thumb_XXXXXX.png)"
trap 'rm -f "$TMP_PNG"' EXIT

"$CHROME" \
  --headless=new \
  --disable-gpu \
  --hide-scrollbars \
  --window-size=1920,1080 \
  --force-device-scale-factor=1 \
  --virtual-time-budget=2000 \
  --screenshot="$TMP_PNG" \
  "file://$ABS_HTML"

sips -s format jpeg -s formatOptions 92 "$TMP_PNG" --out "$OUTPUT_JPG" >/dev/null

if [[ -n "$PREVIEW_JPG" ]]; then
  mkdir -p "$(dirname "$PREVIEW_JPG")"
  sips -Z 380 "$OUTPUT_JPG" --out "$PREVIEW_JPG" >/dev/null
fi

sips -g pixelWidth -g pixelHeight -g format "$OUTPUT_JPG"
ls -lh "$OUTPUT_JPG"
