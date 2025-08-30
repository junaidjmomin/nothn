#!/usr/bin/env bash
set -e
export OUTPUT_DIR=${OUTPUT_DIR:-/tmp/rockfall}
mkdir -p "$OUTPUT_DIR"
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
