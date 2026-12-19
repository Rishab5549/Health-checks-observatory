#!/bin/bash

####################
#purpose : Archive older reports (more than 7 days ago)
####################


mkdir -p $BASE_PATH/archives

for f in $(find $BASE_PATH/reports -name "*.json" -type f -mtime +7);do
	name=$(basename "$f")
	tar -czf "$BASE_PATH/archives/$name.tar.gz" "$f"
done
