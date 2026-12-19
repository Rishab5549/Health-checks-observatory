#!/bin/bash

set -o pipefail

PROJECT_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
source "$PROJECT_ROOT/config.sh"


vmstat_output=$(vmstat 1 2 | tail -1 | awk '{print $13,$14,$15,$16}')
if [ $? -ne 0 ];then
	echo " $(date +"%Y-%m-%d %H:%M:%S") ERROR vmstat unavailable">>"$LOGS_DIR/cpu.log"
else
        read user system idle iowait <<< "$vmstat_output"

fi

load1=$(awk '{print $1}' /proc/loadavg)
load5=$(awk '{print $2}' /proc/loadavg) 
load15=$(awk '{print $3}' /proc/loadavg)

cpu_usage_storage=$((100-$idle))
cpu_cores=$(nproc)


{
    echo "user_percent=$user"
    echo "system_percent=$system"
    echo "idle_percent=$idle"
    echo "iowait_percent=$iowait"
    echo "cpu_usage_percent=$cpu_usage_storage"
    echo "cpu_cores=$cpu_cores"
    echo "load1=$load1"
    echo "load5=$load5"
    echo "load15=$load15"
}>"$DATA_DIR/cpu_metrics.txt"

{ printf 'pid\tprocess-name\tcpu-percent\n'
  ps -eo pid,comm,%cpu --sort=-%cpu |tail -n +2|  head -5 |
  awk 'BEGIN {OFS="\t"}{print $1,$2,$3}'
}>"$DATA_DIR/cpu.tsv"
