#!/usr/bin/env bash
# DEPRECATED: Moved to cli/wrappers/ (v4.0)
# This shim will be removed in v5.0

WRAPPER_NAME="$(basename "${BASH_SOURCE[0]}")"
CLI_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../cli/wrappers" && pwd)"

if [[ "${QUIET_DEPRECATION:-}" != "true" ]]; then
    echo "⚠️  WARNING: bin/${WRAPPER_NAME} is deprecated. Use: cli/wrappers/${WRAPPER_NAME}" >&2
fi

exec "$CLI_DIR/$WRAPPER_NAME" "$@"
