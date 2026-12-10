from fastapi import FastAPI
from pydantic import BaseModel, Field

from .assembler import assemble
from .models import ContextItem, SourceType
from .render import render

app = FastAPI(title="Context Assembly Service")


class ItemIn(BaseModel):
    source: SourceType
    text: str
    score: float = Field(default=1.0, ge=0, le=1)


class AssembleRequest(BaseModel):
    items: list[ItemIn]
    total_budget: int = Field(gt=0)


class AssembleResponse(BaseModel):
    prompt: str
    used_tokens: int
    kept_count: int
    dropped_count: int


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/assemble", response_model=AssembleResponse)
def assemble_endpoint(req: AssembleRequest):
    items = [ContextItem(source=i.source, text=i.text, score=i.score) for i in req.items]
    kept, dropped = assemble(items, req.total_budget)
    return AssembleResponse(
        prompt=render(kept),
        used_tokens=sum(i.tokens for i in kept),
        kept_count=len(kept),
        dropped_count=len(dropped),
    )