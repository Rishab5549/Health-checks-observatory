#!/bin/bash

set -eo pipefail

PROJECT_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"

source "$PROJECT_ROOT/config.sh"


bash "$PROJECT_ROOT/collectors/cpu-resources.sh" || echo "CPU collector failed">>"$LOGS_DIR/collector.log"
bash "$PROJECT_ROOT/collectors/disk-resources.sh" || echo "Disk collector failed">>"$LOGS_DIR/collector.log"
bash "$PROJECT_ROOT/collectors/network-resources.sh" || echo "Network collector failed">>"$LOGS_DIR/collector.log"
bash "$PROJECT_ROOT/collectors/memory-resources.sh" || echo "Memory collector failed">>"$LOGS_DIR/collector.log"
 

 
python3 "$PROJECT_ROOT/formatter.py" || echo "Python Formatter Failed">>"$LOGS_DIR/collector.log"
python3 "$PROJECT_ROOT/agent.py" || echo "Python Agent Failed">>"$LOGS_DIR/collector.log"
