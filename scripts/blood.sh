#!/usr/bin/env bash
# Compile against a private scratch workspace. Never alter the installed SDK.
set -euo pipefail
cd "$(dirname "$0")/.."
: "${MARROW_SDK:?Set MARROW_SDK to the sdk directory of Marrow 0.3.26}"
root="$PWD"
wrk=$(mktemp -d)
trap 'rm -rf "$wrk"' EXIT
mkdir -p "$wrk/mod"
cp mod/*.blood "$wrk/mod"
cp -R mod/src mod/tests "$wrk/mod/"
sed -i 's|"marrow.blood"|"mod/marrow.blood"|' "$wrk/mod/package.blood"
python3 - "$MARROW_SDK" "$wrk" <<'PY'
from pathlib import Path
import re, shutil, sys
sdk, dst = map(Path, sys.argv[1:])
packages = {}
for path in re.findall(r'"([^"]+)"', (sdk / 'workspace.blood').read_text()):
    config = sdk / path / 'package.blood'
    if config.exists():
        match = re.search(r'\bname:\s*"([^"]+)"', config.read_text())
        if match: packages[match[1]] = path
members = ['mod']
for path in members:
    pkg = (dst / path / 'package.blood').read_text()
    for name in re.findall(r'\bDep\s*\{\s*name:\s*"([^"]+)"', pkg):
        dep = packages[name]
        if dep not in members:
            shutil.copytree(sdk / dep, dst / dep)
            members.append(dep)
(dst / 'workspace.blood').write_text('Workspace { toolchain: "0.0.26", members: [' +
    ', '.join(f'"{p}"' for p in members) + '] }\n')
PY
cd "$wrk"
db="${BLOOD_DB:-$root/build/blood-db}"
for op in ${BLOOD_OPS:-check lint test}; do
    if [[ $op == test ]]; then blood test powah --db "$db" "$@"
    else blood "$op" powah --db "$db"; fi
done
