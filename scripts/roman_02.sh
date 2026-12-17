#!/bin/sh
# Regenerate all source stages, the candidate and the bilingual proofs.
set -eu
cd "$(dirname "$0")/.."
(cd sources/upstream/computer-modern && sha256sum -c SHA256SUMS)
export PYTHONPATH="$PWD/scripts${PYTHONPATH:+:$PYTHONPATH}"
python3 scripts/inventory_cm.py --check
python3 -m unittest discover -s tests
for stage in weight ligatures roman spanish text
do
    python3 "scripts/build_${stage}.py"
done
python3 scripts/check_text.py
python3 scripts/proof_text.py
