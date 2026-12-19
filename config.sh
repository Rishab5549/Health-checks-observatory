#!/bin/bash


BASE_PATH="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"

export BASE_PATH
export DATA_DIR="$BASE_PATH/data"
export LOGS_DIR="$BASE_PATH/logs"
export REPORTS_DIR="$BASE_PATH/reports"

mkdir -p "$DATA_DIR" "$LOGS_DIR" "$REPORTS_DIR"
