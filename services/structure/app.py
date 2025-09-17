from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel
import os, tempfile, uuid
from typing import Optional, Dict
import torch
import json

# Lazy import ESMFold
from esm import pretrained
from esm.inverse_folding.util import CoordBatchConverter

app = FastAPI(title="Structure Service", version="1.0")

AUTH = os.getenv("STRUCTURE_API_AUTH", "")

class PredictIn(BaseModel):
    sequence: str

class PredictOut(BaseModel):
    pdb_uri: str
    metrics: Dict[str, float]

def _check_auth(authorization: Optional[str]):
    if AUTH:
        if not authorization or not authorization.startswith("Bearer ") or authorization.split(" ",1)[1] != AUTH:
            raise HTTPException(status_code=401, detail="Unauthorized")

# Load model once
_model = None
def load_model():
    global _model
    if _model is None:
        _model, _ = pretrained.esmfold_v1()  # ESMFold small
        _model = _model.eval().cuda() if torch.cuda.is_available() else _model.eval()
    return _model

@app.post("/predict", response_model=PredictOut)
def predict(p: PredictIn, authorization: Optional[str] = Header(None)):
    _check_auth(authorization)
    seq = p.sequence.strip().upper()
    if not (10 <= len(seq) <= 1200):
        raise HTTPException(400, "Sequence length out of bounds (10..1200).")
    model = load_model()
    with torch.no_grad():
        pdb_str = model.infer_pdb(seq)
    # simple confidence proxy: length-based + model's internal pLDDT is embedded in pdb REMARKs
    # Save to temp; actual S3 upload is done by caller
    tmp = tempfile.gettempdir()
    fname = f"{uuid.uuid4()}.pdb"
    path = os.path.join(tmp, fname)
    with open(path, "w") as f:
        f.write(pdb_str)
    return {"pdb_uri": f"file://{path}", "metrics": {"length": len(seq)}}

@app.get("/healthz")
def health():
    return {"ok": True}



