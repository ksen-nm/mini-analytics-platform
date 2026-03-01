#!/bin/bash
set -e

echo "=============================================="
echo "    MINI-SUPERCELL-PLATFORM PIPELINE GATE     "
echo "=============================================="

echo "[1/2] Running Data Quality Gate (Great Expectations)..."
source .venv-ge/bin/activate
cd quality
python run_quality_checks.py
cd ..

echo ""
echo "[2/2] Data Quality Passed! Running Transformations (dbt)..."
source .venv-dbt/bin/activate
cd dbt/game_dbt
dbt run
cd ../..

echo ""
echo "=============================================="
echo "         PIPELINE EXECUTED SUCCESSFULLY       "
echo "=============================================="
