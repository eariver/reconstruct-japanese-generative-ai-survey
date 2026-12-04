#!/usr/bin/env bash
# Frozen launch SP-efficient-llm-2026 — DO NOT EXECUTE YET. Root review required before actual children.
# Enforces: explicit argv/cwd/env, owned new session (setsid), 1200s TERM then 5s KILL, reap, raw only in packet.
set -u
PACKET="notes/rephase-1-architecture-review-surface-20261203/retention-20261204T020448Z"
VERIFIER="$PACKET/pending-verifier.py"
RAW_BASE="$PACKET/raw-pending-SP"
if [ "${PYTHONDONTWRITEBYTECODE:-unset}" != "1" ]; then echo "REFUSE: PYTHONDONTWRITEBYTECODE=1 required" >&2; exit 2; fi
if env | grep -Eq '^(GIT_DIR|GIT_WORK_TREE|GIT_INDEX_FILE|GIT_OBJECT_DIRECTORY)='; then echo "REFUSE: inherited GIT_* override" >&2; exit 2; fi
if [ -e "$RAW_BASE" ]; then echo "REFUSE: raw exists $RAW_BASE" >&2; exit 2; fi
echo "argv: $0 --issue-id SP-efficient-llm-2026"
echo "cwd: $(pwd)"
echo "utc_start=$(date -u +%Y%m%dT%H%M%SZ) pid=$$"
echo "env: GIT_NO_LAZY_FETCH=1 GIT_OPTIONAL_LOCKS=0 GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null PYTHONDONTWRITEBYTECODE=1"
# Actual child (FROZEN, not executed now):
# setsid timeout --signal=TERM --kill-after=5 1200 \
#   env GIT_NO_LAZY_FETCH=1 GIT_OPTIONAL_LOCKS=0 GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null PYTHONDONTWRITEBYTECODE=1 \
#   python3 "$VERIFIER" --issue-id SP-efficient-llm-2026 \
#     --repo-root .rephase-1-editorial-runtime/architecture-human-review-20261203T134658Z/candidate-work \
#     --indep-machine notes/rephase-1-architecture-review-surface-20261203/independent-snapshot-resolution-20261204T015235Z/independent-snapshot-resolution-machine.json \
#     --inclusion-inventory .rephase-1-editorial-runtime/architecture-human-review-20261203T134658Z/candidate-work/review-data-retained/inclusion-inventory-20261204T012413Z.json \
#     --gitonly-inventory .rephase-1-editorial-runtime/architecture-human-review-20261203T134658Z/candidate-work/review-data-retained/git-only-retained-inventory-20261204T013614Z.json \
#     --raw-dir "$RAW_BASE"
echo "FROZEN plan only; no execution. Root must review pending-verifier.py + this plan before any 1200s child."
