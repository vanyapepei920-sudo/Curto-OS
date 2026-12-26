#!/bin/bash
set -euo pipefail
case " $* " in *" --version "*|*" --help "*|*" -v "*) exec /usr/bin/calamares.curto-real "$@";; esac
if (( EUID != 0 )); then
  exec pkexec /usr/bin/calamares "$@"
fi
export QT_STYLE_OVERRIDE=Fusion
/usr/local/bin/curto-installer || exit 0
exec /usr/bin/calamares.curto-real "$@"
