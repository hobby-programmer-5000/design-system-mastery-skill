#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SRC="${SCRIPT_DIR}/design-system-mastery"
DST="${HOME}/.gemini/config/skills/design-system-mastery"

mkdir -p "$(dirname "${DST}")"
rm -rf "${DST}"
cp -R "${SRC}" "${DST}"
echo "Installed design-system-mastery skill to: ${DST}"
