#!/bin/sh
set -eu

# Pinned to a reviewed commit so everyone installs the same code.
COMMIT=bb0a4f7b69cc41de9a2a3716ae2db6071bdc00d4
VENV="$HOME/.venvs/vipaccess"

command -v python3 >/dev/null || { echo "python3 is required: https://www.python.org/downloads/" >&2; exit 1; }

python3 -m venv "$VENV"
"$VENV/bin/pip" install --quiet \
    "python-vipaccess[qr] @ https://github.com/mpardue/python-vipaccess/archive/$COMMIT.zip"

cat <<EOF

Installed: $VENV/bin/vipaccess

Next steps:
  1. $VENV/bin/vipaccess provision
       Creates ~/.vipaccess and prints your credential ID.
  2. Register that credential ID with the service that asks for VIP Access codes.
  3. $VENV/bin/vipaccess
       Prints the current 6-digit code.

Create your own credential. Never copy someone else's ~/.vipaccess.
EOF
