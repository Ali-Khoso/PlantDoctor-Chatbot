#!/bin/zsh
# Trains one round, then tests it. Usage: scripts/train_and_test.sh round2 700
# Progress goes to runs/progress.log and is copied to reports/logs/<round>.log at the end.
cd "${0:A:h}/.."
set -o pipefail
PY=.venv/bin/python; MODEL=models/gemma-4-e2b-it-4bit; ROUND=$1; STEPS=$2
say() { echo "[$(date +%H:%M)] $1"; }
{
  say "1/5 Training $ROUND, $STEPS steps"
  $PY -u scripts/train.py --iters $STEPS --name $ROUND 2>&1 &&
  say "2/5 Testing $ROUND on the 56 new questions" &&
  $PY -u scripts/evaluate.py $MODEL --adapter runs/$ROUND --name $ROUND-after-new 2>&1 &&
  say "3/5 Testing $ROUND on the 40 old questions" &&
  $PY -u scripts/evaluate.py $MODEL --adapter runs/$ROUND --name $ROUND-after --questions test_questions.json 2>&1 &&
  say "4/5 Testing the untrained model on the 56 new questions" &&
  $PY -u scripts/evaluate.py $MODEL --name untrained-new 2>&1 &&
  say "5/5 Testing round 1 on the 56 new questions" &&
  $PY -u scripts/evaluate.py $MODEL --adapter runs/round1 --name round1-after-new 2>&1
  say "Finished, exit $?"
} | sed -l $'s/\x1b\\[[0-9;]*m//g' > runs/progress.log
cp runs/progress.log reports/logs/$ROUND.log
