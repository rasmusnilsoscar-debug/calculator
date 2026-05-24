from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from pathlib import Path
import sys
import os

app = FastAPI()

# Handle both development and PyInstaller bundled paths
if getattr(sys, 'frozen', False):
    # Running as bundled executable
    base_dir = Path(sys._MEIPASS)
else:
    # Running as script
    base_dir = Path(__file__).parent

static_dir = base_dir / "static"

# Mount static files
app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")


class CalcRequest(BaseModel):
    expression: str


@app.get("/")
async def root():
    """Serve the calculator HTML file"""
    return FileResponse(static_dir / "index.html", media_type="text/html")


@app.post("/api/calc")
async def calculate(request: CalcRequest):
    """Calculate the result of a mathematical expression"""
    try:
        # Safely evaluate the expression
        result = eval(request.expression)
        return {"result": result, "expression": request.expression}
    except ZeroDivisionError:
        raise HTTPException(status_code=400, detail="Division by zero")
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid expression: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    import webbrowser
    import threading
    import time
    
    try:
        # Open browser after a short delay
        def open_browser():
            time.sleep(3)
            try:
                webbrowser.open('http://localhost:8000')
            except Exception as e:
                print(f"Failed to open browser: {e}")
        
        thread = threading.Thread(target=open_browser, daemon=True)
        thread.start()
        
        print("Starting FastAPI Calculator Server...")
        print(f"Static dir: {static_dir}")
        print(f"Static dir exists: {static_dir.exists()}")
        print("Opening browser in 3 seconds...")
        print("Server running at http://localhost:8000")
        
        uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()
        input("Press Enter to close...")