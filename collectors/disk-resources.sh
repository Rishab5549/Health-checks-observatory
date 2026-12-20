#!/bin/bash


set -o pipefail

PROJECT_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
source "$PROJECT_ROOT/config.sh"

HOST_ROOT="/host"
if [ ! -d "$HOST_ROOT" ]; then
	echo "$(date) ERROR: Host root mount unavailable" >> "$LOGS_DIR/disk.log"
	exit 1
fi

{
 printf 'f-name\ttotal_space\tused_space\tavail_space\tusage%%\tmount\n'
 df -T "$HOST_ROOT" | awk 'BEGIN {OFS="\t"} NR >1 {print $1,$3,$4,$5,$6,"/"}' 
} >"$DATA_DIR/disk-stats.tsv"
{
 printf 'f-name\tIusage%%\n'
 df -Ti "$HOST_ROOT" | awk 'BEGIN {OFS="\t"} NR > 1 {print $1,$6}'
} >"$DATA_DIR/disk-inodes.tsv"
