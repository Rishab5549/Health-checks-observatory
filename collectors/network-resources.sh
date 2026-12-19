#!/bin/bash

set -eo pipefail

PROJECT_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
source "$PROJECT_ROOT/config.sh"

{
  printf 'IName\tRbytes\tRpackets\tRerror\tRdrop\tTbytes\tTpackets\tTerror\tTdrop\n'
  awk 'BEGIN {OFS="\t"} {print $1,$2,$3,$4,$5,$10,$11,$12,$13}' /proc/net/dev | tail -n +3
}>"$DATA_DIR/network-interfaces.tsv"

{
  ip -4 addr show | awk '
  /^[0-9]+:/ {
      iface=$2
  }

  /inet / && !seen[iface] {
      print $2
      seen[iface]=1
  }'
}>"$DATA_DIR/network-ip.tsv"

{
  ip addr | awk 'BEGIN {OFS="\t"} /state / { 
	  for(i=1;i<=NF;i++)
	    if ($i=="state")
		    print $(i+1)
  }'
} >"$DATA_DIR/network-status.tsv"

