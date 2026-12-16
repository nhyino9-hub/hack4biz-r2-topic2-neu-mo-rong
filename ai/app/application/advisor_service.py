"""Application service orchestrating AI explanation and draft generation."""

from __future__ import annotations

from app.application.errors import ConsentRequiredError, DraftLockedError
from app.application.ports import LlmProviderPort
from app.domain.models import (
    DraftResult,
    DraftType,
    ExplanationResult,
    OrderContext,
    check_draft_allowed,
)
from app.domain.prompts import build_draft_prompt, build_explain_prompt


class AdvisorService:
    def __init__(self, llm_provider: LlmProviderPort) -> None:
        self._llm = llm_provider

    def explain_order(self, order: OrderContext) -> ExplanationResult:
        if not order.consent_granted:
            raise ConsentRequiredError("Cần bật đồng ý AI trước khi tạo giải thích.")
        summary = self._llm.generate_text(build_explain_prompt(order))
        return ExplanationResult(
            what_happened=summary,
            why=f"Nguyên nhân đối soát: {order.root_cause_code}.",
            next_step=(
                "Chờ hết hạn quyết toán, không khiếu nại."
                if order.root_cause_code == "IN_TRANSIT"
                else f"Kiểm tra bằng chứng và trình duyệt cấp {order.approval_level}."
            ),
        )

    def generate_draft(
        self, order: OrderContext, draft_type: DraftType
    ) -> DraftResult:
        if not order.consent_granted:
            raise ConsentRequiredError("Cần bật đồng ý AI trước khi soạn bản nháp.")
        lock_reason = check_draft_allowed(order, draft_type)
        if lock_reason is not None:
            raise DraftLockedError(lock_reason)
        content = self._llm.generate_text(build_draft_prompt(order, draft_type))
        return DraftResult(draft_type=draft_type, content=content)
