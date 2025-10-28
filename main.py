"""
Main entry point - redirects to src.main

Run with: uv run python main.py
Or better: uv run uvicorn src.main:app --reload
"""
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("src.main:app", host="0.0.0.0", port=8000, reload=True)
