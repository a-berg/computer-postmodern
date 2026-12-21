#!/bin/sh
# Use a clean export. Generated UFOs are overwritten by the builders.
set -eu
cd "$(dirname "$0")/.."
export PYTHONPATH="$PWD/scripts${PYTHONPATH:+:$PYTHONPATH}"
unset CPM_BOLD
python3 scripts/check_candidate.py --sources
for dir in sources/upstream/*; do
    (cd "$dir" && sha256sum --quiet -c SHA256SUMS)
done
if [ "$#" = 0 ]; then
    CPM_BOLD=cmbx sh scripts/roman_02.sh
elif [ "$#" != 1 ] || [ "$1" != --after-roman ]; then
    echo "Usage: sh scripts/validate.sh [--after-roman]" >&2
    exit 2
fi
for stage in build_caps check_caps build_figures check_figures \
    build_italic space_italic check_italic build_family check_family \
    build_latin space_latin check_latin check_latin_pairs \
    math_sources build_math math_repertoire math_alphabets math_core \
    check_math_core check_assemblies review_mixed check_hint check_static_hint proof_hint check_browser check_install \
    check_candidate check_delivery pilot_scripts pilot_cyrillic check_script_hint
do
    echo "Running $stage"
    python3 "scripts/$stage.py"
done
