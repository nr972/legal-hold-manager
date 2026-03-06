#!/usr/bin/env bash
# Legal Hold Manager — one-command startup
# Creates venv, installs deps, seeds DB, starts API + Streamlit

set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

# Create virtual environment if it doesn't exist
if [ ! -d ".venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv .venv
fi

# Activate venv
source .venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -e . --quiet

# Initialize database and seed if empty
echo "Initializing database..."
python -m lhm_app.seed

# Start API server in background
echo "Starting API server on port 8000..."
uvicorn lhm_app.main:app --host 0.0.0.0 --port 8000 &
API_PID=$!

# Wait for API to be ready
echo "Waiting for API..."
for i in $(seq 1 30); do
    if curl -s http://localhost:8000/health > /dev/null 2>&1; then
        break
    fi
    sleep 1
done

# Start Streamlit
echo "Starting frontend on port 8501..."
streamlit run lhm_frontend/app.py --server.port 8501 --server.headless false &
STREAMLIT_PID=$!

# Open browser
sleep 2
if command -v open &> /dev/null; then
    open http://localhost:8501
elif command -v xdg-open &> /dev/null; then
    xdg-open http://localhost:8501
fi

echo ""
echo "Legal Hold Manager is running!"
echo "  Frontend: http://localhost:8501"
echo "  API docs: http://localhost:8000/docs"
echo ""
echo "Default login: admin@acmecorp.com / admin123"
echo ""
echo "Press Ctrl+C to stop all services."

# Clean shutdown — handles both Ctrl+C and the API shutdown endpoint
cleanup() {
    echo ""
    echo "Shutting down..."
    kill $STREAMLIT_PID 2>/dev/null
    kill $API_PID 2>/dev/null
    wait $STREAMLIT_PID 2>/dev/null
    wait $API_PID 2>/dev/null
    echo "Stopped."
    exit 0
}

trap cleanup SIGINT SIGTERM

# Wait for either child to exit; if one dies, clean up both
wait -n $API_PID $STREAMLIT_PID 2>/dev/null
cleanup
