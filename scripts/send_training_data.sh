#!/usr/bin/env bash
set -euo pipefail

REMOTE_HOST="ben@corsair-ai.tailb286a5.ts.net"
REMOTE_DIR="~/training_data"
LOCAL_BASE="/home/red/Development/qwen-code-finetune/training_data"

DIRS=("chunks" "query_chunks")

echo "Creating remote directories on ${REMOTE_HOST}..."
ssh "$REMOTE_HOST" "mkdir -p ${REMOTE_DIR}/chunks ${REMOTE_DIR}/query_chunks"

for dir in "${DIRS[@]}"; do
    src="${LOCAL_BASE}/${dir}"
    if [[ ! -d "$src" ]]; then
        echo "Skipping ${dir}/ (directory not found)"
        continue
    fi

    files=("${src}"/*.json)
    if [[ ! -e "${files[0]}" ]]; then
        echo "Skipping ${dir}/ (no .json files)"
        continue
    fi

    echo "Sending ${dir}/ ($(ls "${src}"/*.json | wc -l) files)..."
    rsync -avh --progress --exclude="*:Zone.Identifier" \
        "${src}/"*.json \
        "${REMOTE_HOST}:${REMOTE_DIR}/${dir}/"
done

echo "Done."
