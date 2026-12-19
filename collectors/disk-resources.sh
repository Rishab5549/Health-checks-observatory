#!/bin/bash


set -o pipefail

PROJECT_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
source "$PROJECT_ROOT/config.sh"

{
 printf 'f-name\ttotal_space\tused_space\tavail_space\tusage%%\tmount\n'
 df -T | awk 'BEGIN {OFS="\t"} $2=="9p" || $2=="ext4" {print $1,$3,$4,$5,$6,$7}' 
} >"$DATA_DIR/disk-stats.tsv"
{
 printf 'f-name\tIusage%%\n'
 df -Ti | awk 'BEGIN {OFS="\t"} $2 =="ext4" || $2=="9p" {print $1,$6}'
} >"$DATA_DIR/disk-inodes.tsv"
