#!/usr/bin/env bash
set -euo pipefail

# Dockerfile.base pins both upstream images. Source-only changes reuse this key.
fingerprint=$(
    {
        printf 'platform=%s\n' "$PLATFORM"
        sha256sum pyproject.toml uv.lock docker/Dockerfile.base docker/Dockerfile.base.dockerignore
    } | sha256sum | cut -d' ' -f1
)
tag=fp-$fingerprint
ref=$BASE_IMAGE:$tag
printf 'fingerprint=%s\ntag=%s\n' "$fingerprint" "$tag" >> "$GITHUB_OUTPUT"

if [[ ${FORCE_REBUILD:-false} == true ]]; then
    echo "Rebuilding $ref on request."
    exit 0
fi

# Only a missing manifest is a cache miss. Authentication and transport failures
# must not silently turn a source-only release into a new dependency build.
if digest=$(docker buildx imagetools inspect "$ref" --format '{{.Manifest.Digest}}' 2>&1); then
    if [[ ! $digest =~ ^sha256:[0-9a-f]{64}$ ]]; then
        echo "Invalid manifest digest for $ref" >&2
        exit 1
    fi
    echo "Reusing $ref at $digest"
    echo "digest=$digest" >> "$GITHUB_OUTPUT"
elif [[ $digest == "ERROR: $ref: not found" ]]; then
    echo "No published image for $ref."
else
    echo "$digest" >&2
    exit 1
fi
