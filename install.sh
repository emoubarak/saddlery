#!/usr/bin/env bash
# Puts the `saddlery` installer on the PATH. It installs nothing else: pick tools with `saddlery add`.
set -euo pipefail
src="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
command -v python3 >/dev/null && command -v git >/dev/null || { echo "python3 (3.11+) and git are needed" >&2; exit 1; }
python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)' || { echo "Python 3.11 or later is needed" >&2; exit 1; }
link="$HOME/.local/bin/saddlery"
mkdir -p "$(dirname "$link")"
if [ "$(readlink -f "$link" 2>/dev/null)" = "$src/bin/saddlery" ]; then echo "already linked: $link"
elif [ -e "$link" ] || [ -L "$link" ]; then echo "$link exists and is not ours: left as it is" >&2; exit 1
else ln -s "$src/bin/saddlery" "$link"; echo "linked $link"; fi
