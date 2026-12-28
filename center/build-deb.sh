#!/bin/bash
set -euo pipefail
exec bash "$(dirname "$0")/../packaging/build-debs.sh" "$@"
