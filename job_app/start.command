#!/bin/bash
# Double-click this file to start the Job Aggregator app.
# It installs dependencies (first run only) and opens your browser automatically.

cd "$(dirname "$0")"

echo "Starting Job Aggregator..."
echo "(First run may take a minute to install dependencies)"
echo ""

pip3 install -q -r requirements.txt

python3 app.py
