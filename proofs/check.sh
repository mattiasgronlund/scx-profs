#!/usr/bin/env bash
# Written for solidcorex. Apache-2.0.
# check.sh RATTLE [SCX]: compares the Rust and the Rattle text, and then checks the proofs.
# RATTLE is a checkout of https://github.com/anthropics/rattle with a compiler (rattle/build/rattle).
# SCX is an SCX checkout that has the commits of the files `mass_*/pairs.py`: then it also compares the crates of `scx-mass`.
# BAZEL names the Bazel program (default: bazel). See README.md.
set -euo pipefail
commit=3237c1496bb7566637d2bacf51c67d8c984d4e56
[ $# = 1 ] || [ $# = 2 ] || { sed -n '3,6s/^# //p' "$0" >&2; exit 2; }
bazel=$(command -v "${BAZEL:-bazel}") || { echo "check: no Bazel: set BAZEL" >&2; exit 2; }
rattle=$(cd "$1/rattle" && pwd)
[ -x "$rattle/build/rattle" ] || { echo "check: no compiler at $rattle/build/rattle: run bootstrap.sh there" >&2; exit 2; }
[ "$(git -C "$rattle" rev-parse HEAD)" = "$commit" ] || echo "check: warning: Rattle is not at commit $commit" >&2
scx=${2:+$(cd "$2" && pwd)}
cd "$(dirname "$0")"
python3 compare.py
if [ -n "$scx" ]; then python3 compare_mass.py --scx "$scx"; fi
# `print` builds only when every function that it calls has a proof.
env -i HOME="$HOME" USER="${USER:-}" PATH=/usr/bin:/bin "$bazel" build --override_module=rattle="$rattle" \
  --lockfile_mode=off --symlink_prefix=/ --jobs="${JOBS:-6}" //...
echo "The proofs are complete."
