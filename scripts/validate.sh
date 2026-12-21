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
phases='roman editorial italic family latin pairs math rendering pilots'
case "$#:${1-}" in
    0:) ;;
    1:--after-roman) phases=${phases#roman } ;;
    2:--only)
        case " $phases " in
            *" $2 "*) [ -n "$2" ] && [ "$2" = "${2%% *}" ] || exit 2 ;;
            *) echo "Unknown phase. Choose from $phases" >&2; exit 2 ;;
        esac
        phases=$2 ;;
    *) echo "Usage: sh scripts/validate.sh [--after-roman | --only PHASE]" >&2; exit 2 ;;
esac
run_stages() {
    for stage do
        echo "Running $stage"
        python3 "scripts/$stage.py"
    done
}
for phase in $phases; do
    echo "Starting $phase"
    case "$phase" in
        roman) CPM_BOLD=cmbx sh scripts/roman_02.sh ;;
        editorial) run_stages build_caps check_caps build_figures check_figures ;;
        italic) run_stages build_italic space_italic check_italic ;;
        family) run_stages build_family check_family ;;
        latin) run_stages build_latin space_latin check_latin ;;
        pairs) run_stages check_latin_pairs ;;
        math) run_stages math_sources build_math math_repertoire math_alphabets \
                math_core check_math_core check_assemblies review_mixed ;;
        rendering) run_stages check_hint check_grade_layout check_static_hint proof_hint check_browser \
                check_install check_candidate check_delivery ;;
        pilots) run_stages pilot_scripts pilot_cyrillic check_script_hint check_multilingual_math ;;
    esac
    echo "Passed $phase"
done
