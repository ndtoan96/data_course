#!/usr/bin/env bash
set -euo pipefail

python3 /docker-entrypoint-initdb.d/populate_data.py
