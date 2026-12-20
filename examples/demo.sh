#!/bin/sh
# Real demo: creates a demo database and prints the board
set -e
python3 -m taskboard --db /tmp/taskboard-demo.db demo
python3 -m taskboard --db /tmp/taskboard-demo.db card list 1
python3 -m taskboard --db /tmp/taskboard-demo.db stats 1
