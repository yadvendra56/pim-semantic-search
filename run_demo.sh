set -e
 
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'
 
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}  PIM Semantic Search — Demo Startup   ${NC}"
echo -e "${GREEN}========================================${NC}"
 
# ── Step 1: Check OpenSearch ─────────────────────────────────
echo -e "\n${YELLOW}[1/5] Checking OpenSearch...${NC}"
if curl -s http://localhost:9200/_cluster/health > /dev/null 2>&1; then
    echo -e "${GREEN}✓ OpenSearch is running on port 9200${NC}"
else
    echo -e "${RED}✗ OpenSearch not found on port 9200${NC}"
    echo ""
    echo "Start OpenSearch first. Options:"
    echo "  Docker:  docker run -d -p 9200:9200 -e discovery.type=single-node -e DISABLE_SECURITY_PLUGIN=true opensearchproject/opensearch:2.11.0"
    echo "  Docker Compose: docker-compose up opensearch -d"
    echo ""
    echo "Then re-run this script."
    exit 1
fi
 
# ── Step 2: Virtual environment ──────────────────────────────
echo -e "\n${YELLOW}[2/5] Setting up Python environment...${NC}"
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi
source venv/bin/activate
pip install -r requirements.txt -q
echo -e "${GREEN}✓ Dependencies installed${NC}"
 
# ── Step 3: Index products ───────────────────────────────────
echo -e "\n${YELLOW}[3/5] Checking product index...${NC}"
INDEX_EXISTS=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:9200/pim-products)
if [ "$INDEX_EXISTS" = "200" ]; then
    COUNT=$(curl -s http://localhost:9200/pim-products/_count | python3 -c "import sys,json; print(json.load(sys.stdin)['count'])")
    echo -e "${GREEN}✓ Index exists with ${COUNT} products${NC}"
else
    echo "Index not found. Generating and indexing products..."
    python3 data/generate_products.py
    python3 scripts/index_products.py
    echo -e "${GREEN}✓ Products indexed${NC}"
fi
 
# ── Step 4: Start FastAPI ────────────────────────────────────
echo -e "\n${YELLOW}[4/5] Starting FastAPI backend...${NC}"
pkill -f "uvicorn app.main" 2>/dev/null || true
sleep 1
nohup uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload > logs/api.log 2>&1 &
API_PID=$!
echo "API PID: $API_PID"
 
# Wait for API to be ready
echo "Waiting for API..."
for i in {1..20}; do
    if curl -s http://localhost:8000/health > /dev/null 2>&1; then
        echo -e "${GREEN}✓ FastAPI running at http://localhost:8000${NC}"
        echo -e "  API docs: http://localhost:8000/docs"
        break
    fi
    sleep 1
    if [ $i -eq 20 ]; then
        echo -e "${RED}✗ API failed to start. Check logs/api.log${NC}"
        exit 1
    fi
done
 
# ── Step 5: Start Streamlit ───────────────────────────────────
echo -e "\n${YELLOW}[5/5] Starting Streamlit demo UI...${NC}"
pkill -f "streamlit run" 2>/dev/null || true
sleep 1
 
mkdir -p logs
nohup streamlit run app/streamlit_app.py \
    --server.port 8501 \
    --server.address 0.0.0.0 \
    --server.headless true \
    > logs/streamlit.log 2>&1 &
STREAMLIT_PID=$!
echo "Streamlit PID: $STREAMLIT_PID"
 
sleep 3
echo -e "${GREEN}✓ Streamlit UI running${NC}"
 
# ── Summary ───────────────────────────────────────────────────
echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}  🚀 Demo is LIVE!                     ${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo "  🖥️  Demo UI:      http://Persistent_Mentorship_project.local:8501"
echo "  ⚡  API:          http://Persistent_Mentorship_project.local:8000"
echo "  📚  API Docs:     http://Persistent_Mentorship_project.local:8000/docs"
echo "  🔍  OpenSearch:   http://localhost:9200"
echo ""
echo "  Logs:  tail -f logs/api.log"
echo "         tail -f logs/streamlit.log"
echo ""
echo "  Stop:  bash stop_demo.sh"
echo ""
 
# Save PIDs for cleanup
echo "$API_PID" > .api.pid
echo "$STREAMLIT_PID" > .streamlit.pid
 