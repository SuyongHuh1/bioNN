#!/bin/sh
# raw/ 폴더를 raw.tar.xz로 묶고 해시를 쓴다
set -eu; cd "$(dirname "$0")"
for d in S*/; do (cd "$d"; [ -d raw ] && tar --sort=name --mtime=2026-12-23 --owner=0 --group=0 --numeric-owner -cJf raw.tar.xz raw || true); done
find . -type f ! -path '*/raw/*' ! -path '*/__pycache__/*' ! -name SHA256SUMS | LC_ALL=C sort | xargs sha256sum > SHA256SUMS
