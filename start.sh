#!/usr/bin/env sh
set -eu
python preflight.py
exec python app.py
