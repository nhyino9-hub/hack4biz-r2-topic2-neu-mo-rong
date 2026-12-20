from __future__ import annotations

from typing import Literal

from pydantic import BaseModel

DraftType = Literal["claim", "refund", "journal"]


class HealthResponse(BaseModel):
    status: str


class OrderAdvisoryRequest(BaseModel):
    order_id: str
    merchant_id: str
    channel_code: str
    root_cause_code: str
    open_exposure_vnd: int
    changes_books: bool
    approval_level: int
    consent_granted: bool


class DraftRequest(OrderAdvisoryRequest):
    draft_type: DraftType


class ExplanationResponse(BaseModel):
    what_happened: str
    why: str
    next_step: str
    advisory_only: bool
    disclaimer: str


class DraftResponse(BaseModel):
    draft_type: DraftType
    content: str
    advisory_only: bool
    disclaimer: str
