#!/bin/zsh
# Trains, then tests the result on the 40 questions. Progress goes to runs/progress.log.
cd "${0:A:h}/.."
set -o pipefail
PY=.venv/bin/python
{
  echo "[$(date +%H:%M)] 1/2 Training, 600 steps"
  $PY -u scripts/train.py --iters 600 2>&1 &&
  echo "[$(date +%H:%M)] 2/2 Testing the trained model on 40 questions" &&
  $PY -u scripts/evaluate.py models/gemma-4-e2b-it-4bit --adapter runs/gemma-e2b --name tuned-gemma-e2b 2>&1
  echo "[$(date +%H:%M)] Finished, exit $?"
} | sed -l $'s/\x1b\\[[0-9;]*m//g' > runs/progress.log
