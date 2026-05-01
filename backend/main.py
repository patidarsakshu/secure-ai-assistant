import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, UploadFile, File, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from database import init_db, run_query
from tools import call_tool
from ai_engine import answer_question

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting up — init DB …")
    init_db()
    yield

app = FastAPI(title="Secure AI Insights Assistant", version="1.0.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"], allow_headers=["*"])

class Q(BaseModel):
    question: str = Field(..., min_length=3, max_length=500)

class ToolReq(BaseModel):
    tool: str
    params: dict = {}

@app.get("/")
def root(): return {"status":"ok"}

@app.get("/health")
def health(): return {"status":"healthy"}

@app.post("/api/ask")
def ask(req: Q):
    logger.info(f"Question: {req.question}")
    try:
        return answer_question(req.question)
    except Exception as e:
        raise HTTPException(500, str(e))

@app.post("/api/tool")
def run_tool(req: ToolReq):
    r = call_tool(req.tool, req.params)
    if not r.get("success", True): raise HTTPException(400, r.get("error"))
    return r

@app.get("/api/analytics/top-movies")
def top_movies(year: int = None, limit: int = 5):
    p = {"limit": limit}
    if year: p["year"] = year
    return call_tool("top_movies", p)

@app.get("/api/analytics/genres")
def genres(): return call_tool("genre_performance", {})

@app.get("/api/analytics/cities")
def cities(month: str = None):
    return call_tool("city_engagement", {"month": month} if month else {})

@app.get("/api/analytics/compare")
def compare(title_a: str, title_b: str):
    return call_tool("compare_movies", {"title_a": title_a, "title_b": title_b})

@app.get("/api/analytics/device-breakdown")
def devices():
    try:
        rows = run_query("SELECT device,COUNT(*) as count FROM watch_activity GROUP BY device ORDER BY count DESC")
        return {"source":"SQL Database","success":True,"rows":rows}
    except Exception as e:
        raise HTTPException(500, str(e))


@app.post("/api/upload-pdf")
async def upload_pdf(file: UploadFile):
    import shutil, os
    os.makedirs("documents", exist_ok=True)
    dest = f"documents/{file.filename}"
    with open(dest, "wb") as f:
        shutil.copyfileobj(file.file, f)
    # Re-index documents
    try:
        from tools import index_documents
        index_documents()
    except Exception as e:
        pass
    return {"message": f"Uploaded {file.filename}", "path": dest}
