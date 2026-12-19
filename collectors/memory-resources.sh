#!/bin/bash

set -eo pipefail

PROJECT_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
source "$PROJECT_ROOT/config.sh"


mem_used=$(free -k | tail -n +2 | head -1 | awk '{print $3}')
mem_total=$( grep 'MemTotal:' /proc/meminfo | awk '{print $2}')
mem_avail=$(free -k | tail -n +2 | head -1 | awk '{print $7}')
mem_free=$(free -k | tail -n +2 | head -1 | awk '{print $4}')
mem_cache=$(free -k | tail -n +2 | head -1 | awk '{print $6}')
swap_mem_total=$(free -k | tail -n +3 | awk '{print $2}')
swap_mem_used=$(free -k | tail -n +3 | awk '{print $3}')

{       
	echo "Used memory=$mem_used"
	echo "Total memory=$mem_total"
	echo "Available memory=$mem_avail"
	echo "Free memory=$mem_free"
	echo "Cache memory=$mem_cache"
	echo "Total swapped memory=$swap_mem_total"
	echo "Used swapped memory=$swap_mem_used"
}>"$DATA_DIR/memory-fields.txt"

{ ps -eo pid,comm,%mem --sort=-%cpu |head -5 |
	awk 'BEGIN {OFS="\t"} {print $1,$2,$3}'
         
}>"$DATA_DIR/memory-processes.tsv"      
