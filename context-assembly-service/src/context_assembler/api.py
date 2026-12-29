from fastapi import FastAPI
from pydantic import BaseModel, Field

from .adapters import build_items
from .assembler import assemble
from .models import ContextItem, SourceType
from .render import render
from .explain import build_response

app = FastAPI(title="Context Assembly Service")


class ItemIn(BaseModel):
    source: SourceType
    text: str
    score: float = Field(default=1.0, ge=0, le=1)


class AssembleRequest(BaseModel):
    items: list[ItemIn]
    total_budget: int = Field(gt=0)


class QueryRequest(BaseModel):
    query: str
    total_budget: int = Field(gt=0)
    system: list[str] = Field(default_factory=list)
    memory: list[str] = Field(default_factory=list)
    docs: list[str] = Field(default_factory=list)
    tools: list[str] = Field(default_factory=list)

class Decision(BaseModel):
    source: str
    preview: str
    score: float
    tokens: int
    status: str
    reason: str

class AssembleResponse(BaseModel):
    prompt: str
    used_tokens: int
    kept_count: int
    dropped_count: int
    decisions: list[Decision] | None = None


def run_pipeline(items: list[ContextItem], total_budget: int,truncate:bool=False,explain:bool=False) -> AssembleResponse:
    kept, dropped = assemble(items, total_budget,truncate)
    return AssembleResponse(
        prompt=render(kept),
        used_tokens=sum(i.tokens for i in kept),
        kept_count=len(kept),
        dropped_count=len(dropped),
        decaisions=build_response(kept, dropped) if explain else None,
    )


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/assemble", response_model=AssembleResponse)
def assemble_endpoint(req: AssembleRequest):
    items = [ContextItem(source=i.source, text=i.text, score=i.score) for i in req.items]
    return run_pipeline(items, req.total_budget,req.truncate,req.explain)


@app.post("/assemble/query", response_model=AssembleResponse)
def assemble_from_query(req: QueryRequest):
    items = [ContextItem(SourceType.SYSTEM, t, score=1.0) for t in req.system]
    items += build_items(SourceType.MEMORY, req.memory, req.query)
    items += build_items(SourceType.DOCS, req.docs, req.query)
    items += build_items(SourceType.TOOLS, req.tools, req.query)
    return run_pipeline(items, req.total_budget,req.truncate,req.explain)