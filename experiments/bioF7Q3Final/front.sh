#!/bin/sh
# sh front.sh BUILD_DIR : builds q3front. First run ../selective/build.py and ../redirect/run.sh BUILD_DIR dev as in trace/contact/README.md
set -eu
b=$(realpath "$1"); cd "$(dirname "$0")/../bioF7Q3Collective/process/trace/contact"
sed -e 's/q3contact/q3front/' -e 's#contact.cpp#../../../../bioF7Q3Final/front.cpp#' build.sh > "$b/front-build.sh"; sh "$b/front-build.sh" "$b"
