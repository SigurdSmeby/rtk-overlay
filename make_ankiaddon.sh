#!/bin/sh
# Makes the file to upload to AnkiWeb: ./make_ankiaddon.sh [where to put it]
# Only the add-on itself goes in: no stories, favorites, edits, log or settings of your own.
set -e
out=$(realpath -m "${1:-$HOME/Repos/rtk_overlay.ankiaddon}")
cd "$(dirname "$(realpath "$0")")"
new=$(mktemp -d)
trap 'rm -r "$new"' EXIT
zip -q "$new/new.zip" *.py *.json *.csv user_files/README.txt -x meta.json  # files at the top, as AnkiWeb wants
mv "$new/new.zip" "$out"
unzip -l "$out"
echo "Made $out"
