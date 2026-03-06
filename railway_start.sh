#!/usr/bin/env bash
set -e

# Seed database
python -m lhm_app.seed

# Start API in background
uvicorn lhm_app.main:app --host 0.0.0.0 --port 8000 &

# Start Streamlit (foreground)
streamlit run lhm_frontend/app.py \
    --server.port 8501 \
    --server.headless true \
    --server.address 0.0.0.0
