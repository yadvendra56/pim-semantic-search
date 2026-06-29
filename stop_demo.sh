echo "Stopping demo services..."
pkill -f "uvicorn app.main" 2>/dev/null && echo "✓ API stopped" || true
pkill -f "streamlit run" 2>/dev/null && echo "✓ Streamlit stopped" || true
rm -f .api.pid .streamlit.pid
echo "Done."