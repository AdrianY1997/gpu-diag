#!/usr/bin/env bash
set -eu
if [ "$(id -u)" != 0 ]; then echo 'Ejecuta con sudo.'; exit 1; fi
here=$(cd -- "$(dirname -- "$0")" && pwd)
exec python3 "$here/diagnostico.py" "$@"
