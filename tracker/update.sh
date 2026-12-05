#!/bin/sh
# Usage: ./update.sh YYYY-MM-DD   (reads status.json: {"YYYY-MM-DD": ticks 0-3})
set -e
cd "$(dirname "$0")"
python3 make_wallpaper.py status.json "$1" wallpaper.png 1440 3120
python3 make_widget.py status.json "$1" widget.png
