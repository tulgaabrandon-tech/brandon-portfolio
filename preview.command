#!/bin/bash
# Build the Dentsu Japan portfolio on this computer and open it (macOS: double-click).
cd "$(dirname "$0")"
if [ ! -x .venv/bin/python ]; then
  echo "Setting up, first run only..."
  python3 -m venv .venv && .venv/bin/pip install -q -r requirements.txt || { echo "Setup failed"; read; exit 1; }
fi
.venv/bin/python -m engine.build editions/dentsu-japan.yaml || { echo "The build stopped. Read the message above."; read; exit 1; }
open "$(ls -t output/dentsu-japan-2*.pdf | head -1)"
