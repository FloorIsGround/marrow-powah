#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
stage=${1:?Pass a stage directory}
hosts=${2:?Pass one or more Fleet hosts}
case ${3:?Pass a scenario} in
    guide) shots=(start energize furnator layers focus wireless) ;;
    reactor) shots=(operating automatic cooling reactor) ;;
    orb) shots=(working detail done) ;;
    hall) shots=(operating automatic cooling hall core output) ;;
    infusion) shots=(infusion prism orb facet emerald crystal) ;;
    starter) shots=(starter cable battery manual recipes) ;;
    generators) shots=(generators thermal solar cells tiers) ;;
    *) echo 'Unknown scenario' >&2; exit 1 ;;
esac
dir=$(mktemp -d "$PWD/build/$3.XXXXXXXX")
echo "$dir"
python3 "tests/$3.py" "$dir/$3.json" "${@:4}"
args=(run --kind client --hosts "$hosts" --marrow-runtime 0.3.26 --mod "$stage/packed"
      --scenario "$dir/$3.json" --timeout 540 --out-dir "$dir/results")
for shot in "${shots[@]}"; do args+=(--expect-shot "$shot.png"); done
marrow-fleet "${args[@]}"
