#!/bin/bash
set -euo pipefail
[[ "$EUID" == 0 && "$#" == 1 ]] || exit 1
case "$1" in
 check) exit 0 ;;
 refresh) exec /usr/bin/apt-get -o Acquire::Retries=2 update ;;
 clean-cache) exec /usr/bin/apt-get clean ;;
 *) exit 2 ;;
esac
