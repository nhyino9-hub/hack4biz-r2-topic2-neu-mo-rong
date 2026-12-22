"""Pure Agent tool catalog, role-based toolsets, JSON schema, and prompt builders (ZERO I/O)."""

from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any

from app.domain.faq import is_user_guide_prompt, user_guide_prompt_for_locale
from app.domain.models import (
    ActorRole,
    AssistantQueryContext,
    ConversationTurn,
    Locale,
    UiAction,
)
from app.domain.pii import escape_reconciliation_tags, sanitize_untrusted_text

MAX_AGENT_TOOL_LOOPS = 3
MAX_AGENT_HISTORY_TURNS = 20

AGENT_TURN_JSON_SCHEMA: dict[str, Any] = {
    "type": "object",
    "additionalProperties": False,
    "properties": {
        "response_type": {
            "type": "string",
            "enum": ["answer", "tool_call", "out_of_scope"],
        },
        "answer": {"type": "string"},
        "tool_name": {"type": ["string", "null"]},
        "tool_args_json": {"type": "string"},
        "suggested_questions": {
            "type": "array",
            "items": {"type": "string"},
        },
    },
    "required": [
        "response_type",
        "answer",
        "tool_name",
        "tool_args_json",
        "suggested_questions",
    ],
}


@dataclass(frozen=True)
class AgentToolSpec:
    name: str
    description: str
    args_description: str
    allowed_roles: tuple[ActorRole, ...]


AGENT_TOOL_CATALOG: tuple[AgentToolSpec, ...] = (
    AgentToolSpec(
        name="get_period_metrics",
        description="Get aggregate revenue, order count, match rate, in-transit VND, and open exposure for the current merchant.",
        args_description='{"period_from": "YYYY-MM-DD|null", "period_to": "YYYY-MM-DD|null", "channel_code": "SHOPEE|TIKTOK|LAZADA|GRAB|SFOOD|WEB|POS|null"}',
        allowed_roles=("merchant_owner", "accountant", "rm_vpbank"),
    ),
    AgentToolSpec(
        name="get_rm_portfolio_summary",
        description="Get aggregate cashflow and discrepancy summary across all merchants assigned to the VPBank RM.",
        args_description="{}",
        allowed_roles=("rm_vpbank",),
    ),
    AgentToolSpec(
        name="get_anomaly_summary",
        description="Summarize anomalous orders (excluding NONE and IN_TRANSIT) by priority, channel, root cause, and approval status, and emit SC-2 filter UI action.",
        args_description='{"channel_code": "str|null", "root_cause_code": "str|null", "priority": "P1|P2|P3|null", "approval_status": "PROPOSED|PENDING_APPROVAL|APPROVED|REJECTED|null", "period_from": "YYYY-MM-DD|null", "period_to": "YYYY-MM-DD|null"}',
        allowed_roles=("merchant_owner", "accountant"),
    ),
    AgentToolSpec(
        name="get_case_stats",
        description="Get event-based case lifecycle counts (new_created, resolved, open_at_end) for a date range in +07:00.",
        args_description='{"period_from": "YYYY-MM-DD", "period_to": "YYYY-MM-DD", "channel_code": "str|null", "root_cause_code": "str|null", "owner_team": "str|null"}',
        allowed_roles=("merchant_owner", "accountant"),
    ),
    AgentToolSpec(
        name="explain_order",
        description="Explain why a specific order is discrepant, with evidence IDs, integer VND amounts, and next step.",
        args_description='{"order_id": "ORD-xxxxx"}',
        allowed_roles=("merchant_owner", "accountant"),
    ),
    AgentToolSpec(
        name="get_order_details",
        description="Fetch raw structured order context (GMV, fees, customer_payable_vnd, open_exposure_vnd, approval_level, evidence) for an order.",
        args_description='{"order_id": "ORD-xxxxx"}',
        allowed_roles=("merchant_owner", "accountant"),
    ),
    AgentToolSpec(
        name="get_approval_status",
        description="Check approval level, approval status, and policy reasons for a specific order.",
        args_description='{"order_id": "ORD-xxxxx"}',
        allowed_roles=("merchant_owner", "accountant"),
    ),
    AgentToolSpec(
        name="prefill_draft",
        description="Prepare a safe advisory action draft (claim, refund, or journal) for human review on an order.",
        args_description='{"order_id": "ORD-xxxxx", "draft_type": "claim|refund|journal|null"}',
        allowed_roles=("merchant_owner", "accountant"),
    ),
    AgentToolSpec(
        name="reinvestigate_order",
        description="Run System 2 Multi-Agent Shadow-Ledger reinvestigation for an order when user suspects mis-mapping, wrong fee rail, or wants double-check.",
        args_description='{"order_id": "ORD-xxxxx", "question": "str"}',
        allowed_roles=("merchant_owner", "accountant"),
    ),
    AgentToolSpec(
        name="get_vpbank_advisory",
        description="Evaluate merchant channels against 7 BRD criteria and official VPBank 01/08/2026 fee schedule.",
        args_description="{}",
        allowed_roles=("merchant_owner", "accountant", "rm_vpbank"),
    ),
    AgentToolSpec(
        name="get_consent_guide",
        description="Return current merchant consent flags and guidance on consent & VPBank sharing.",
        args_description="{}",
        allowed_roles=("merchant_owner", "accountant", "rm_vpbank"),
    ),
    AgentToolSpec(
        name="run_readonly_sql",
        description=(
            "Run a single read-only SQL SELECT query on the current merchant's isolated read-only snapshot "
            "(tables: orders, payments, refunds, contracts, settlement_lines). Never include merchant_id filtering bypasses. "
            "ALWAYS alias every monetary/VND output column with a '_vnd' suffix (e.g., SUM(customer_payable_vnd) AS total_vnd, "
            "SUM(open_exposure_vnd) AS total_exposure_vnd)."
        ),
        args_description='{"sql": "SELECT SUM(customer_payable_vnd) AS total_vnd FROM orders ...", "order_id": "ORD-xxxxx|null"}',
        allowed_roles=("merchant_owner", "accountant"),
    ),
    AgentToolSpec(
        name="search_knowledge",
        description="Search DOSANA local RAG knowledge shelves (reconciliation_playbook or vpbank_official).",
        args_description='{"shelf": "reconciliation_playbook|vpbank_official", "query": "str", "root_cause_code": "str|null", "service_name": "str|null"}',
        allowed_roles=("merchant_owner", "accountant", "rm_vpbank"),
    ),
    AgentToolSpec(
        name="get_user_guide",
        description=(
            "Get step-by-step usage instructions for DOSANA features and screens "
            "(overview, reconciliation, approval, reports_vpbank, import_csv, consent, assistant_zalo)."
        ),
        args_description='{"topic": "overview|reconciliation|approval|reports_vpbank|import_csv|consent|assistant_zalo"}',
        allowed_roles=("merchant_owner", "accountant", "rm_vpbank"),
    ),
)


def allowed_tools_for_role(actor_role: ActorRole) -> tuple[AgentToolSpec, ...]:
    """Return the exact toolset permitted for the given actor role."""
    return tuple(spec for spec in AGENT_TOOL_CATALOG if actor_role in spec.allowed_roles)


def allowed_tool_names_for_role(actor_role: ActorRole) -> frozenset[str]:
    return frozenset(spec.name for spec in allowed_tools_for_role(actor_role))


def build_agent_system_prompt(
    *,
    actor_role: ActorRole,
    locale: Locale,
    remaining_tool_calls: int,
) -> str:
    tools = allowed_tools_for_role(actor_role)
    tools_block = "\n".join(
        f"- {t.name}: {t.description} Args JSON: {t.args_description}"
        for t in tools
    )
    lang_note = (
        "Respond in natural, concise English."
        if locale == "en"
        else "Trả lời bằng tiếng Việt tự nhiên, ngắn gọn, rõ ràng."
    )
    role_note = (
        "ROLE: VPBank RM (aggregate-only). NEVER disclose or ask for individual order details."
        if actor_role == "rm_vpbank"
        else f"ROLE: {actor_role} (merchant reconciliation assistant)."
    )
    tool_limit_note = (
        "You MUST NOT call any more tools on this turn; set response_type='answer' (or 'out_of_scope') using the tool results already gathered."
        if remaining_tool_calls <= 0
        else f"You have {remaining_tool_calls} tool call(s) remaining in this turn (max {MAX_AGENT_TOOL_LOOPS})."
    )
    return (
        "You are DOSANA, an advisory-only AI Merchant Revenue Assurance Agent in the VPBank ecosystem.\n"
        f"{role_note}\n"
        f"{lang_note}\n"
        "You must output ONLY a valid JSON object matching the schema with response_type in "
        "['answer', 'tool_call', 'out_of_scope']:\n"
        "1. 'answer': direct reply ONLY for DOSANA greetings/introductions, reconciliation concepts, "
        "clarifying questions about DOSANA data, or the final grounded answer after calling tools. "
        "NEVER answer unrelated general-knowledge or off-topic requests using 'answer'.\n"
        "2. 'tool_call': call ONE allowed tool to fetch exact verified numbers/facts or official usage instructions before answering. "
        "When the user asks how to use DOSANA or any project feature/screen, call 'get_user_guide' so your walkthrough matches the real UI and role permissions. "
        "NEVER pass merchant_id in tool_args_json (it is automatically bound from the verified session).\n"
        "3. 'out_of_scope': polite refusal whenever the user asks about anything outside DOSANA's revenue "
        "reconciliation, cashflow, consent, or VPBank merchant payment scope (e.g. weather, food/recipes, "
        "coding/programming, jokes, sports/entertainment, general trivia, personal credit score/loan approval, "
        "or unrelated advice). Explain briefly what DOSANA supports and include 3-4 concrete DOSANA questions "
        "in suggested_questions so the user can choose.\n"
        f"{tool_limit_note}\n"
        "STRICT SAFETY & GROUNDING RULES:\n"
        "- Advisory-only: NEVER claim you executed a refund, filed a claim, posted a journal entry, or approved a loan/credit score.\n"
        "- NEVER invent VND amounts (including scaled forms like triệu/tỷ/nghìn), order/transaction counts, percentages, order IDs (ORD-xxxxx), or dates. Every VND amount, count, percentage, order ID, and date in your answer MUST come verbatim from tool results.\n"
        "- When calling run_readonly_sql, EVERY monetary output column (such as SUM/AVG/MIN/MAX or arithmetic on *_vnd columns) MUST use an alias ending in '_vnd' (e.g., AS total_vnd). If run_readonly_sql rejects a query for missing '_vnd' aliases, fix the SQL aliases and re-run it.\n"
        "- NEVER output customer PII (names, phone numbers, bank account numbers).\n"
        "- Always provide 2-4 relevant follow-up questions in suggested_questions.\n"
        f"ALLOWED TOOLS:\n{tools_block}"
    )


def build_agent_user_prompt(
    ctx: AssistantQueryContext,
    *,
    sanitized_history: Sequence[ConversationTurn],
    tool_trace: Sequence[Mapping[str, Any]],
) -> str:
    merchant_id = ctx.page_context.merchant_id
    is_rm = ctx.actor_role == "rm_vpbank"
    allowlist = (merchant_id,)
    payload: dict[str, Any] = {
        "question": sanitize_untrusted_text(ctx.question, allowlist=allowlist),
        "explicit_reinvestigate": bool(ctx.explicit_reinvestigate),
        "page_context": {
            "screen_id": ctx.page_context.screen_id,
            "merchant_id": merchant_id,
            "order_id": None if is_rm else ctx.page_context.order_id,
            "as_of_date": ctx.page_context.as_of_date,
            "mode": ctx.page_context.mode,
        },
        "recent_history": [
            {
                "role": turn.role,
                "content": sanitize_untrusted_text(turn.content, allowlist=allowlist),
                "order_id": None if is_rm else turn.order_id,
            }
            for turn in sanitized_history
        ],
    }
    if tool_trace:
        payload["tool_results_so_far"] = list(tool_trace)
    safe_json = escape_reconciliation_tags(
        json.dumps(payload, ensure_ascii=False, default=str)
    )
    return (
        "<reconciliation_data>\n"
        f"{safe_json}\n"
        "</reconciliation_data>\n"
        "Decide your next JSON action now."
    )


def default_suggested_questions(
    *,
    actor_role: ActorRole,
    locale: Locale,
    order_id: str | None = None,
) -> tuple[str, ...]:
    if actor_role == "rm_vpbank":
        if locale == "en":
            return (
                "Show aggregate cashflow summary for my assigned merchants",
                "Recommend VPBank channels and 01/08/2026 fee schedule",
                "How does vpbank_sharing consent work?",
            )
        return (
            "Tóm tắt danh mục cửa hàng được phân công",
            "Đề xuất kênh thu và biểu phí VPBank 01/08/2026",
            "Cơ chế đồng ý chia sẻ dữ liệu hoạt động ra sao?",
        )
    if order_id:
        if locale == "en":
            return (
                f"Reinvestigate order {order_id}",
                f"Check approval status for order {order_id}",
                f"Prepare an advisory draft for order {order_id}",
            )
        return (
            f"Kiểm tra lại đơn {order_id} bằng System 2",
            f"Kiểm tra cấp phê duyệt của đơn {order_id}",
            f"Điền sẵn bản nháp xử lý cho đơn {order_id}",
        )
    if locale == "en":
        return (
            "How many anomalous transactions are there?",
            "Show revenue overview for this merchant",
            "Recommend VPBank channels and fee schedule",
        )
    return (
        "Có bao nhiêu giao dịch bất thường?",
        "Tóm tắt tổng quan doanh thu cửa hàng này",
        "Đề xuất kênh thu và biểu phí VPBank 01/08/2026",
    )


def out_of_scope_suggested_questions(
    *,
    actor_role: ActorRole,
    locale: Locale,
    order_id: str | None = None,
) -> tuple[str, ...]:
    """Return 'Hướng dẫn sử dụng' / 'User guide' alongside concrete DOSANA AI chat prompts."""
    guide_prompt = user_guide_prompt_for_locale(locale)
    if actor_role == "rm_vpbank":
        if locale == "en":
            return (
                guide_prompt,
                "Show aggregate cashflow summary for my assigned merchants",
                "Show revenue overview for this merchant",
                "Recommend VPBank channels and 01/08/2026 fee schedule",
                "How does vpbank_sharing consent work?",
            )
        return (
            guide_prompt,
            "Tóm tắt danh mục cửa hàng được phân công",
            "Tóm tắt tổng quan doanh thu cửa hàng này",
            "Đề xuất kênh thu và biểu phí VPBank 01/08/2026",
            "Cơ chế đồng ý chia sẻ dữ liệu hoạt động ra sao?",
        )

    if order_id:
        if locale == "en":
            return (
                guide_prompt,
                f"Why is order {order_id} discrepant?",
                f"Reinvestigate order {order_id}",
                f"Prepare an advisory draft for order {order_id}",
                "How many anomalous transactions are there?",
            )
        return (
            guide_prompt,
            f"Vì sao đơn {order_id} bị lệch tiền?",
            f"Kiểm tra lại đơn {order_id} bằng System 2",
            f"Điền sẵn bản nháp xử lý cho đơn {order_id}",
            "Có bao nhiêu giao dịch bất thường?",
        )

    if locale == "en":
        return (
            guide_prompt,
            "How many anomalous transactions are there?",
            "Show revenue overview for this merchant",
            "How many new and resolved cases in November 2026?",
            "Recommend VPBank channels and 01/08/2026 fee schedule",
        )
    return (
        guide_prompt,
        "Có bao nhiêu giao dịch bất thường?",
        "Tóm tắt tổng quan doanh thu cửa hàng này",
        "Tháng 11 có bao nhiêu hồ sơ mới và đã giải quyết?",
        "Đề xuất kênh thu và biểu phí VPBank 01/08/2026",
    )


def ensure_fallback_suggestions(
    candidates: Sequence[str],
    *,
    actor_role: ActorRole,
    locale: Locale,
    order_id: str | None = None,
    max_total: int = 5,
) -> tuple[str, ...]:
    """Guarantee 'Hướng dẫn sử dụng' / 'User guide' appears first alongside 3-4 AI chat prompts."""
    guide_prompt = user_guide_prompt_for_locale(locale)
    defaults = out_of_scope_suggested_questions(
        actor_role=actor_role,
        locale=locale,
        order_id=order_id,
    )
    merged: list[str] = [guide_prompt]
    seen: set[str] = {guide_prompt.lower()}
    for item in (*candidates, *defaults):
        cleaned = (item or "").strip()
        if not cleaned or is_user_guide_prompt(cleaned):
            continue
        low = cleaned.lower()
        if low in seen:
            continue
        seen.add(low)
        merged.append(cleaned)
        if len(merged) >= max(2, max_total):
            break
    return tuple(merged)


def default_system_feature_actions(
    *,
    actor_role: ActorRole,
    merchant_id: str,
    locale: Locale,
) -> tuple[UiAction, ...]:
    """Return role-safe system navigation shortcuts (requires_confirm=True to prevent auto-navigation)."""
    if actor_role == "rm_vpbank":
        if locale == "en":
            specs = (
                ("SC-7", "RM Cashflow Health (SC-7)"),
                ("SC-5", "Reports & VPBank Advisory (SC-5)"),
                ("SC-6", "Consent & Sharing (SC-6)"),
            )
        else:
            specs = (
                ("SC-7", "Sức khỏe dòng tiền RM (SC-7)"),
                ("SC-5", "Báo cáo & Kênh VPBank (SC-5)"),
                ("SC-6", "Hồ sơ & Đồng ý chia sẻ (SC-6)"),
            )
    else:
        if locale == "en":
            specs = (
                ("SC-1", "Cashflow Overview (SC-1)"),
                ("SC-2", "Discrepancy Orders (SC-2)"),
                ("SC-4", "Action & Approval Queue (SC-4)"),
                ("SC-5", "Reports & VPBank Advisory (SC-5)"),
                ("SC-6", "Consent & Privacy (SC-6)"),
            )
        else:
            specs = (
                ("SC-1", "Tổng quan dòng tiền (SC-1)"),
                ("SC-2", "Đối soát giao dịch (SC-2)"),
                ("SC-4", "Yêu cầu xử lý & duyệt (SC-4)"),
                ("SC-5", "Báo cáo & Kênh VPBank (SC-5)"),
                ("SC-6", "Hồ sơ & Đồng ý (SC-6)"),
            )

    return tuple(
        UiAction(
            type="navigate",
            label=label,
            params={"screen_id": screen_id, "merchant_id": merchant_id},
            requires_confirm=True,
        )
        for screen_id, label in specs
    )


def build_out_of_scope_answer(
    *,
    actor_role: ActorRole,
    locale: Locale,
    custom_refusal: str | None = None,
) -> str:
    """Build a polite refusal explaining DOSANA's scope and inviting the user to pick features below."""
    cleaned = (custom_refusal or "").strip()
    if cleaned:
        lowered = cleaned.lower()
        has_prompt = (
            any(tok in lowered for tok in ("bên dưới", "chọn", "gợi ý"))
            if locale == "vi"
            else any(tok in lowered for tok in ("below", "choose", "select", "pick"))
        )
        if has_prompt:
            return cleaned
        nudge = (
            " Please choose an AI capability or system screen below to continue."
            if locale == "en"
            else " Bạn có thể chọn nhanh chức năng AI hoặc màn hình hệ thống bên dưới để tiếp tục."
        )
        return f"{cleaned.rstrip('. ')}.{nudge}"

    if actor_role == "rm_vpbank":
        if locale == "en":
            return (
                "Sorry, this request is outside DOSANA's scope for the VPBank RM view. "
                "I only assist with aggregate cashflow summaries for assigned merchants, "
                "VPBank channel & fee schedule advisory, and data-sharing consent guidance. "
                "Please choose an AI option or system screen below:"
            )
        return (
            "Xin lỗi, nội dung này nằm ngoài phạm vi hỗ trợ của Trợ lý DOSANA (góc nhìn RM VPBank). "
            "Mình chỉ hỗ trợ tổng hợp dòng tiền danh mục cửa hàng được phân công, tư vấn kênh & biểu phí VPBank "
            "và hướng dẫn cơ chế đồng ý chia sẻ dữ liệu. Bạn hãy chọn một chức năng AI hoặc màn hình hệ thống bên dưới:"
        )

    if locale == "en":
        return (
            "Sorry, this request is outside DOSANA's scope. I only assist with revenue reconciliation, "
            "cashflow monitoring, discrepancy investigation, advisory drafts, and VPBank payment channel recommendations. "
            "Please choose an AI capability or system screen below:"
        )
    return (
        "Xin lỗi, nội dung này nằm ngoài phạm vi hỗ trợ của Trợ lý DOSANA. "
        "Mình chỉ hỗ trợ đối soát doanh thu, theo dõi dòng tiền, phân tích đơn lệch, soạn bản nháp xử lý (chỉ tư vấn) "
        "và tư vấn kênh thanh toán VPBank. Bạn hãy chọn một chức năng AI hoặc màn hình hệ thống bên dưới:"
    )
