#!/bin/sh
# Remove what depends on the working directory and the clock: the relative path prefix of test ids, and durations.
sed -E 's#^(FAILED |ERROR )?[./]*[^ ]*/(tests/|examples/)#\1\2#; s#\.\./(\.\./)+quantumsw/#../#g; s/ in [0-9.]+s( \([0-9:]+\))?/ in T/; s/^[=]+ /= /; s/ [=]+$/ =/' "$1"
