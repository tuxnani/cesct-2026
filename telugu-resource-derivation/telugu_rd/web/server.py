"""FastAPI web server for the CESCT Classical Telugu Resource Derivation Workbench."""

from __future__ import annotations

import json
import uuid
from collections import OrderedDict
from pathlib import Path
from typing import Any, Dict, Optional

from fastapi import FastAPI, File, Form, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from ..pipeline import AnalysisSession, DerivationPipeline
from ..sandhi import SandhiVicchedaEngine

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
SAMPLES_DIR = BASE_DIR.parent.parent / "samples"

app = FastAPI(
    title="CESCT Classical Telugu Resource Derivation Workbench",
    version="1.0.0",
    description="Derive linguistic, prosodic, morphological, stylometric, semantic, and publishing resources from raw Classical Telugu OCR text.",
)

app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

# Keep up to 12 recent sessions in memory
_SESSIONS: "OrderedDict[str, AnalysisSession]" = OrderedDict()
_MAX_SESSIONS = 12
_PIPELINE = DerivationPipeline()


def _store_session(session: AnalysisSession) -> str:
    sid = uuid.uuid4().hex[:12]
    _SESSIONS[sid] = session
    while len(_SESSIONS) > _MAX_SESSIONS:
        _SESSIONS.popitem(last=False)
    return sid


def _get_session(session_id: str) -> AnalysisSession:
    if session_id not in _SESSIONS:
        raise HTTPException(status_code=404, detail="Session not found. Please run analysis first.")
    return _SESSIONS[session_id]


class AnalyzeRequest(BaseModel):
    text: str
    title: str = "Classical Telugu Text"
    comparison_text: Optional[str] = None
    comparison_title: str = "Comparison Text"
    kwic_window: int = 4


class SearchRequest(BaseModel):
    session_id: str
    query: str = ""
    mode: str = "wildcard"  # exact | wildcard | regex | fuzzy | kwic | meter | rhyme | prasa
    max_distance: int = 2
    window: int = 4
    only_violations: bool = False
    use_padaccheda: bool = True


class SandhiSplitRequest(BaseModel):
    text: str
    session_id: Optional[str] = None


@app.get("/")
async def index():
    return FileResponse(str(STATIC_DIR / "index.html"))


@app.get("/api/health")
async def health():
    return {"status": "ok", "toolkit": "CESCT Telugu Resource Derivation"}


@app.get("/api/samples")
async def list_samples():
    samples = []
    if SAMPLES_DIR.exists():
        for p in sorted(SAMPLES_DIR.glob("*.txt")):
            samples.append({
                "id": p.stem,
                "filename": p.name,
                "text": p.read_text(encoding="utf-8"),
            })
    return {"samples": samples}


@app.post("/api/analyze")
async def analyze_json(req: AnalyzeRequest):
    if not req.text or not req.text.strip():
        raise HTTPException(status_code=400, detail="Input text cannot be empty.")
    session = _PIPELINE.run(
        raw_text=req.text,
        title=req.title or "Classical Telugu Text",
        comparison_text=req.comparison_text,
        comparison_title=req.comparison_title or "Comparison Text",
        kwic_window=max(1, min(10, req.kwic_window)),
    )
    sid = _store_session(session)
    return JSONResponse({"session_id": sid, "data": session.result})


@app.post("/api/analyze-upload")
async def analyze_upload(
    file: UploadFile = File(...),
    title: str = Form("Uploaded Classical Telugu Text"),
    comparison_file: Optional[UploadFile] = File(None),
    comparison_title: str = Form("Comparison Text"),
):
    raw_bytes = await file.read()
    try:
        text = raw_bytes.decode("utf-8")
    except UnicodeDecodeError:
        text = raw_bytes.decode("utf-16", errors="replace")

    comp_text = None
    if comparison_file is not None:
        c_bytes = await comparison_file.read()
        if c_bytes:
            try:
                comp_text = c_bytes.decode("utf-8")
            except UnicodeDecodeError:
                comp_text = c_bytes.decode("utf-16", errors="replace")

    session = _PIPELINE.run(
        raw_text=text,
        title=title or file.filename or "Uploaded Text",
        comparison_text=comp_text,
        comparison_title=comparison_title or (comparison_file.filename if comparison_file else "Comparison Text"),
    )
    sid = _store_session(session)
    return JSONResponse({"session_id": sid, "data": session.result})


@app.post("/api/search")
async def search_corpus(req: SearchRequest):
    session = _get_session(req.session_id)
    mode = req.mode.lower()
    if mode == "kwic":
        hits = session.kwic(
            req.query,
            window=max(1, min(12, req.window)),
            limit=120,
            use_padaccheda=req.use_padaccheda,
        )
        return {"mode": "kwic", "use_padaccheda": req.use_padaccheda, "count": len(hits), "results": hits}
    if mode == "meter":
        hits = session.search_engine.search_by_meter(req.query, only_violations=req.only_violations)
        return {"mode": "meter", "count": len(hits), "results": hits}
    if mode in ("rhyme", "prasa"):
        hits = session.search_engine.search_by_rhyme(
            req.query, match_type="prasa" if mode == "prasa" else "ending"
        )
        return {"mode": mode, "count": len(hits), "results": hits}
    hits = session.search_engine.search_text(
        req.query, mode=mode, max_distance=max(1, min(4, req.max_distance))
    )
    return {"mode": mode, "count": len(hits), "results": hits}


@app.post("/api/sandhi-split")
async def sandhi_split_sandbox(req: SandhiSplitRequest):
    """Interactive Sandhi Vicchēda (Padacchēda) splitter for any Telugu line or compound."""
    if not req.text or not req.text.strip():
        raise HTTPException(status_code=400, detail="Input text cannot be empty.")
    if req.session_id and req.session_id in _SESSIONS:
        engine = _SESSIONS[req.session_id].sandhi_engine
    else:
        engine = SandhiVicchedaEngine()
    lines_out = [engine.split_line(ln) for ln in req.text.strip().splitlines() if ln.strip()]
    return {"lines": lines_out}


@app.get("/api/neighbors")
async def word_neighbors(
    session_id: str = Query(...),
    word: str = Query(...),
    top_n: int = Query(10),
):
    session = _get_session(session_id)
    return session.neighbor_profile(word.strip(), top_n=max(3, min(25, top_n)))


@app.get("/api/export/{session_id}/{fmt}")
async def export_resource(session_id: str, fmt: str):
    session = _get_session(session_id)
    safe_name = "classical_telugu_resources"
    fmt = fmt.lower()

    if fmt == "json":
        payload = json.dumps(session.result, ensure_ascii=False, indent=2).encode("utf-8")
        return Response(
            content=payload,
            media_type="application/json; charset=utf-8",
            headers={"Content-Disposition": f'attachment; filename="{safe_name}.json"'},
        )
    if fmt in ("tei", "tei-xml", "xml"):
        payload = session.to_tei_xml().encode("utf-8")
        return Response(
            content=payload,
            media_type="application/xml; charset=utf-8",
            headers={"Content-Disposition": f'attachment; filename="{safe_name}.tei.xml"'},
        )
    if fmt == "conllu":
        payload = session.to_conllu().encode("utf-8")
        return Response(
            content=payload,
            media_type="text/plain; charset=utf-8",
            headers={"Content-Disposition": f'attachment; filename="{safe_name}.conllu"'},
        )
    if fmt in ("csv", "csv-zip", "zip"):
        payload = session.to_csv_zip_bytes()
        return Response(
            content=payload,
            media_type="application/zip",
            headers={"Content-Disposition": f'attachment; filename="{safe_name}_csv_bundle.zip"'},
        )
    if fmt == "sqlite":
        payload = session.to_sqlite_bytes()
        return Response(
            content=payload,
            media_type="application/x-sqlite3",
            headers={"Content-Disposition": f'attachment; filename="{safe_name}.sqlite3"'},
        )
    if fmt == "inverted-index":
        inv = session.search_engine.export_inverted_index()
        payload = json.dumps(inv, ensure_ascii=False, indent=2).encode("utf-8")
        return Response(
            content=payload,
            media_type="application/json; charset=utf-8",
            headers={"Content-Disposition": f'attachment; filename="{safe_name}_inverted_index.json"'},
        )

    raise HTTPException(status_code=400, detail=f"Unsupported export format: {fmt}")
