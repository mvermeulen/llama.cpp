#!/usr/bin/env bash
# Print the prebuilt server UI release nearest to an upstream build tag. Not every tag has a UI release.
#
# Usage:
#   ./scripts/find-ui-release.sh b<N>
#
# Exit status is 1 if no release is found within 20 builds of b<N>, or if the server cannot be reached.

set -uo pipefail

if ! [[ "${1:-}" =~ ^b([0-9]+)$ ]]; then
    echo "usage: $0 b<N>" >&2
    exit 1
fi
N="${BASH_REMATCH[1]}"

for d in 0 $(seq 1 20 | sed 's/.*/& -&/'); do
    v="b$((N + d))"
    curl -sfL -o /dev/null --max-time 15 "https://huggingface.co/buckets/ggml-org/llama-ui/resolve/${v}/dist.tar.gz.sha256?download=true" 2>/dev/null
    rc=$?
    if [ "${rc}" -eq 0 ]; then
        echo "${v}"
        exit 0
    fi
    # 22 is an HTTP error such as 404, anything else is a network problem
    [ "${rc}" -eq 22 ] || exit 1
done
exit 1
