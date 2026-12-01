"""/v1/ai: write briefs from stored facts only (TRD §8). Request bodies cannot carry numbers."""

import json
from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Depends
from pydantic import BaseModel, ConfigDict

from app.ai import facts, writer
from app.deps import User, current_user
from app.engines import economics as eco
from app.errors import ApiError
from app.routers.siting import load_run

router = APIRouter(prefix="/v1/ai", tags=["ai"])


class BriefIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    run_id: UUID
    lang: Literal["id", "en"] = "id"


class MemoIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    preset: Literal["pilot_hutan", "phe_rendah", "phe_dasar", "phe_tinggi"] = "phe_dasar"
    params: dict[str, float] = {}
    lang: Literal["id", "en"] = "id"


@router.post("/siting-brief")
def siting_brief(body: BriefIn, _: User = Depends(current_user)) -> dict:
    run = load_run(body.run_id)
    if run is None:
        raise ApiError(404, "not_found", "Run siting tidak ditemukan.", "Siting run not found.")
    f = facts.siting_facts(run, body.lang)
    text, source = writer.write("siting", f, body.lang, str(body.run_id))
    return {"text": text, "source": source}


@router.post("/memo")
def memo(body: MemoIn, _: User = Depends(current_user)) -> dict:
    base = eco.to_dict(eco.PRESETS[body.preset])
    unknown = set(body.params) - set(base)
    if unknown:
        raise ApiError(400, "invalid_param", f"Parameter tidak dikenal: {sorted(unknown)}", f"Unknown parameters: {sorted(unknown)}")
    p = eco.params_from_dict({**base, **body.params})
    f = facts.memo_facts(p, body.lang)
    text, source = writer.write("memo", f, body.lang, json.dumps(eco.to_dict(p), sort_keys=True))
    return {"text": text, "source": source}
