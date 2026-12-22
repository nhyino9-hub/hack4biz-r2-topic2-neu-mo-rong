"""V2 Contextual AI Assistant orchestrating cross-screen Q&A, safe UI actions, and Agent Harness."""

from __future__ import annotations

import calendar
import json
import re
import time
import unicodedata
from collections import OrderedDict
from collections.abc import Mapping
from dataclasses import asdict, dataclass, replace
from datetime import date, timedelta
from functools import lru_cache
from typing import Any

from app.application.advisor_service import OrderAdvisorService
from app.application.errors import ConsentRequiredError, ProviderCallError
from app.application.faq_matcher import FaqMatcher
from app.application.harness import FastSlowHarness
from app.application.ports import (
    InvestigationRuntimePort,
    KnowledgeRetrieverPort,
    SandboxRunnerPort,
    ToolGatewayPort,
)
from app.application.vpbank_service import VpbankAdvisorService
from app.domain.agent_tools import (
    AGENT_TURN_JSON_SCHEMA,
    MAX_AGENT_HISTORY_TURNS,
    MAX_AGENT_TOOL_LOOPS,
    allowed_tool_names_for_role,
    build_agent_system_prompt,
    build_agent_user_prompt,
    build_out_of_scope_answer,
    default_suggested_questions,
    default_system_feature_actions,
    ensure_fallback_suggestions,
    out_of_scope_suggested_questions,
)
from app.domain.faq import (
    faq_answer_for_role,
    faq_suggestions_for_locale,
    resolve_user_guide_entry,
)
from app.domain.guardrails import (
    detect_response_locale,
    find_missing_vnd_sql_aliases,
    has_deterministic_prompt_injection,
    mask_output_text,
    resolve_ai_consent,
    resolve_bank_consent,
    validate_agent_grounding,
    validate_assistant_output,
    validate_ui_actions,
)
from app.domain.pii import sanitize_untrusted_text
from app.domain.models import (
    ADVISORY_DISCLAIMER,
    ADVISORY_DISCLAIMER_EN,
    AssistantQueryContext,
    AssistantResponse,
    ConversationTurn,
    DraftType,
    HarnessTelemetry,
    InvestigationReport,
    Locale,
    OrderContext,
    ProgressEvent,
    TargetContext,
    UiAction,
    VpbankAdvisoryRequestContext,
    check_draft_allowed,
    format_vnd,
)

_ORDER_ID_RE = re.compile(r"\bORD-\d{5}\b", re.IGNORECASE)
_ISO_DATE_RE = re.compile(r"(?<!\d)(20\d{2}-\d{2}-\d{2})(?!\d)")
_EN_MONTH_NAMES: dict[str, int] = {
    "january": 1,
    "february": 2,
    "march": 3,
    "april": 4,
    "may": 5,
    "june": 6,
    "july": 7,
    "august": 8,
    "september": 9,
    "october": 10,
    "november": 11,
    "december": 12,
}
_EN_MONTH_NAMES_PAT = "|".join(_EN_MONTH_NAMES.keys())

_EN_MAY_MODAL_FOLLOW_RE = re.compile(
    r"^\s+(?:i|we|you|he|she|it|they|there|this|that)\b",
    re.IGNORECASE,
)
_EN_MONTH_TOKEN_RE = re.compile(
    rf"\b({_EN_MONTH_NAMES_PAT})\b(?:\s*(?:,|/)?\s*(20\d{{2}})\b)?",
    re.IGNORECASE,
)

_PREPARED_MONTH_RE = re.compile(
    r"(?<!\w)(?:tháng|thang|month)\s*(\d{1,2})(?:\s*(?:/|-|\s+năm|\s+nam)?\s*(20\d{2}))?(?!\w)",
    re.IGNORECASE,
)
_PREPARED_MONTH_NUM_RE = re.compile(
    r"(?<!\w)(?:tháng|thang)\s+(?:1[0-2]|0?[1-9])(?!\w)"
)

_RANGE_CONN_PAT = r"(?:\s*[-–]\s*|\s+(?:đến|den|tới|toi|to|through|until)\s+)"
_ISO_RANGE_RE = re.compile(
    r"(?:(?<!\w)(?:từ|tu|from)\s+)?"
    r"(?<!\d)(20\d{2}-\d{2}-\d{2})(?!\d)"
    + _RANGE_CONN_PAT
    + r"(?<!\d)(20\d{2}-\d{2}-\d{2})(?!\d)",
    re.IGNORECASE,
)
_VN_RANGE_RE = re.compile(
    r"(?:(?<!\w)(?:từ|tu|from)\s+)?"
    r"(?:(?<!\w)(?:ngày|ngay)\s+)?"
    r"(?<!\d)(\d{1,2})/(\d{1,2})(?:/(20\d{2}))?(?!\d)"
    + _RANGE_CONN_PAT
    + r"(?:(?<!\w)(?:ngày|ngay)\s+)?"
    r"(?<!\d)(\d{1,2})/(\d{1,2})(?:/(20\d{2}))?(?!\d)",
    re.IGNORECASE,
)
_MONTH_RANGE_RE = re.compile(
    r"(?:(?<!\w)(?:từ|tu|from)\s+)?"
    r"(?<!\w)(?:tháng|thang|month)\s*(\d{1,2})(?:\s*(?:/|-|\s+năm|\s+nam)\s*(20\d{2}))?"
    + _RANGE_CONN_PAT
    + r"(?:tháng|thang|month)\s*(\d{1,2})(?:\s*(?:/|-|\s+năm|\s+nam)\s*(20\d{2}))?(?!\w)",
    re.IGNORECASE,
)
_MAX_QUESTION_CHARS = 2000  # intent and time are read from the start of the question only
_PERIOD_MARK = "\x01"  # stands for a resolved period in the question
_NOW_MARK = "\x02"  # stands for "đến nay", "trở đi"
_VAGUE_TIME_MARK = "\x03"  # stands for a d/m that may be a date or a fraction
_EN_MONTH_ABBRS: dict[str, int] = {
    "jan": 1, "feb": 2, "mar": 3, "apr": 4, "jun": 6, "jul": 7,
    "aug": 8, "sep": 9, "sept": 9, "oct": 10, "nov": 11, "dec": 12,
}
_EN_MONTH_NUMBERS: dict[str, int] = {**_EN_MONTH_NAMES, **_EN_MONTH_ABBRS}
_EN_MONTH_ANY_PAT = "|".join(sorted(_EN_MONTH_NUMBERS, key=len, reverse=True))
_EN_MONTH_DAY_RE = re.compile(
    rf"\b({_EN_MONTH_ANY_PAT})\b\.?\s+(\d{{1,2}})(?:st|nd|rd|th)?(?![\w/])(?:\s*,?\s*(20\d{{2}})\b)?",
    re.IGNORECASE,
)
_EN_DAY_MONTH_RE = re.compile(
    rf"(?<![\w/])(\d{{1,2}})(?:st|nd|rd|th)?\s+(?:of\s+)?({_EN_MONTH_ANY_PAT})\b\.?(?:\s*,?\s*(20\d{{2}})\b)?",
    re.IGNORECASE,
)
_EN_MONTH_ABBR_RE = re.compile(
    rf"(?:(?:\b(in|for|of|during|since|from|to|until|through|and)\s+|([-–])\s*))?\b({'|'.join(_EN_MONTH_ABBRS)})\b\.?"
    rf"(?:\s*,?\s*(20\d{{2}})\b|(\s*)(?=(?:[-–]|to\b|and\b)\s*(?:{_EN_MONTH_ANY_PAT})\b))?",
    re.IGNORECASE,
)
_NOW_WORDS_PAT = r"(?:hôm\s+nay|hom\s+nay|nay|bây\s+giờ|bay\s+gio|giờ|gio|hiện\s+tại|hien\s+tai|hiện\s+nay|hien\s+nay|now|today|present)"
_DAY_UNIT_PAT = r"(?:ngày|ngay)"
_FRACTION_RE = re.compile(
    r"(?<![\d/])(\d{1,2})/(\d{1,2})(?![\d/])(?=\s+(?:tổng\s+|tong\s+|số\s+|so\s+)?"
    r"(?:đơn|don|doanh\s+thu|giao\s+dịch|giao\s+dich)(?!\w)(?!\s+(?:nào|nao)))"
)
_DATE_LEAD_RE = re.compile(
    r"(?:(?<!\w)(?:ngày|ngay|hôm|hom|từ|tu|đến|den|tới|trước|truoc|sau|và|va|giữa|giua|on|from|to|since)|[-–])\s*$"
)
# Ordered rewrites that bring common spellings to the few forms the resolvers know.
_TIME_REWRITES: tuple[tuple[re.Pattern[str], str], ...] = tuple(
    (re.compile(pattern), replacement)
    for pattern, replacement in (
        (r"(?<![\d/])24/7(?![\d/])", " "),
        (r"(?<!\w)(?:quí|qui)(?!\w)", "quý"),
        (r"(?<!\w)q\s?([1-4])(?!\w)", r"quý \1"),
        (r"(?<!\w)(tuần|tuan|tháng|thang|quý|quy)\s+(?:vừa\s+rồi|vua\s+roi|rồi|roi)(?!\w)", r"\1 trước"),
        # 1.11 đến 15.11 -> 1/11 đến 15/11 (a single 28.11 may be an amount, so it is only reported)
        (
            r"(?<![\w.,/\-])(\d{1,2})[.-](\d{1,2})(?:\s+[-–]\s+|\s+(?:đến|den|tới|to)\s+)(\d{1,2})[.-](\d{1,2})(?![\w/\-]|[.,]\d)",
            r"\1/\2 đến \3/\4",
        ),
        (r"(?<![\w.,/\-])(\d{1,2})-(20\d{2})(?![\w\-])", r"\1/\2"),
        (r"(?<![\d\-.])(\d{1,2})[-.](\d{1,2})[-./](20\d{2})(?!\d)", r"\1/\2/\3"),
        (r"(?<![\d/])(\d{1,2}/\d{1,2})/(\d{2})(?![\d/])", r"\1/20\2"),
        (
            r"(?<!\w)(?:ngày|ngay)\s+(\d{1,2})\s+(?:tháng|thang)\s+(\d{1,2})(?:\s*(?:/|,|năm|nam)?\s*(20\d{2}))(?!\d)",
            r"ngày \1/\2/\3",
        ),
        (r"(?<!\w)(?:ngày|ngay)\s+(\d{1,2})\s+(?:tháng|thang)\s+(\d{1,2})(?![\d/])", r"ngày \1/\2"),
        # 20-25 tháng 11, 20 tháng 11
        (
            r"(?<![\w/.,\-])(\d{1,2})\s*(?:-|–|đến|den|tới)\s*(\d{1,2})\s+(?:tháng|thang)\s+(\d{1,2})(?![\d/])",
            r"\1/\3 đến \2/\3",
        ),
        (
            r"(?<![\w/.,\-])(?<!top )(?<!tốp )(?<!đơn )(?<!don )(?<!trong )(\d{1,2})\s+(?:tháng|thang)\s+(\d{1,2})(?![\d/])",
            r"\1/\2",
        ),
        (r"(?<![\d/])(?<!quý )(?<!quy )(?:(?:tháng|thang|month)\s*)?(?<![\d/])(\d{1,2})/(20\d{2})(?!\d)", r"tháng \1/\2"),
        # 1-15/11 -> 1/11 đến 15/11
        (
            r"(?<![\d/.\-])(?<!tháng )(?<!thang )(?<!quý )(?<!quy )(\d{1,2})\s*(?:-|–|đến|den|tới|to)\s*(?:(?:ngày|ngay)\s+)?(\d{1,2})/(\d{1,2})((?:/20\d{2})?)(?![\d/])",
            r"\1/\3\4 đến \2/\3\4",
        ),
        (
            r"(?<!\w)(?:trong\s+)?(?:vòng\s+|vong\s+)?(\d{1,4})\s+(?:ngày|ngay)\s+"
            r"(?:vừa\s+qua|vua\s+qua|vừa\s+rồi|vua\s+roi|gần\s+nhất|gan\s+nhat|trở\s+lại(?:\s+đây)?|tro\s+lai(?:\s+day)?)(?!\w)",
            r"\1 ngày qua",
        ),
        (
            r"(?<!\w)trong\s+(?:vòng\s+|vong\s+)?(\d{1,4})\s+(?:ngày|ngay)(?!\s+(?:qua|gần|gan|tới|toi|sau|trước|truoc|nữa|nua|đầu|dau|cuối|cuoi|tiếp|tiep)(?!\w))(?!\w)",
            r"\1 ngày qua",
        ),
        (r"\bpast\s+week\b", "7 ngày qua"),
        (r"\bpast\s+month\b", "30 ngày qua"),
        # 2025 -> năm 2025, but not money, order numbers or a year that is part of a date
        (
            r"(?<![\w/\-.,])(?:(?:năm|nam|year|in)\s+)?(20[12]\d)(?![\w/\-]|[.,]\d|\s*(?:đơn|don|đồng|dong|₫|nghìn|nghin|ngàn|ngan|triệu|trieu|orders?))",
            r"năm \1",
        ),
        (
            r"(?:\s+(?:đến|den|tới|to|until|till)\s+|\s*[-–]\s*)" + _NOW_WORDS_PAT + r"(?!\w)",
            f" {_NOW_MARK} ",
        ),
        (r"(?<!\w)(?:trở\s+đi|tro\s+di|onwards?)(?!\w)", f" {_NOW_MARK} "),
    )
)
_BETWEEN_RE = re.compile(r"(?<!\w)(?:giữa|giua|between)\s+(.{1,30}?)\s+(?:và|va|and)\s+")
_COMPARE_RE = re.compile(r"(?<!\w)(?:so\s+sánh|so\s+sanh|compare|chênh|chenh)(?!\w)")
_SHORT_MONTH_RANGE_RE = re.compile(
    r"(?<!\w)(?:tháng|thang)\s*(\d{1,2})\s*(-|–|đến|den|tới|to|và|va|and|,)\s*(\d{1,2})(?![\d/])"
    r"(?!\s*(?:đơn|don|giao|ngày|ngay|triệu|trieu|orders?))"
)
_ROLLING_UNIT_RE = re.compile(
    r"(?<!\w)(?:(\d+|nửa|nua|mấy|may|vài|vai|hai|ba|bốn|bon|nhiều|nhieu|các|cac|những|nhung)\s+)?"
    r"(tuần|tuan|tháng|thang)\s+qua(?!\w)"
)
# "từ X", "từ X đến nay", "X đến nay" -> from the start of X to the as-of date
_OPEN_RANGE_RE = re.compile(
    rf"(?<!\w)(?:(?:kể|ke|tính|tinh)\s+)?(?:từ|tu|since|(from))\s+(?:{_DAY_UNIT_PAT}\s+)?{_PERIOD_MARK}(\s*{_NOW_MARK})?"
    rf"|{_PERIOD_MARK}\s*{_NOW_MARK}"
)
# A connector right beside the resolved period changes its meaning ("trước 15/11", "15/11 - 20").
_BOUND_CONNECTOR_RE = re.compile(
    r"(?<!\w)(?:trước|truoc|sau|(?<!quan )đến|(?<!quan )den|tới|before|after|until|till|"
    r"dưới|duoi|ngoài|ngoai|trừ|tru|không\s+tính|khong\s+tinh|by|through|up\s+to|as\s+of|excluding|except|excl|without|"
    r"so\s+với|so\s+voi|hơn|hon|than|compared\s+(?:to|with)|vs|versus)\s+"
    rf"(?:{_DAY_UNIT_PAT}\s+)?{_PERIOD_MARK}"
    rf"|\d\s*[-–]\s*{_PERIOD_MARK}"
    rf"|\d(?:st|nd|rd|th)\s+(?:to|-|–|until|through|and)\s+(?:the\s+)?{_PERIOD_MARK}"
    rf"|{_PERIOD_MARK}\s+(?:to\s+date|\d{{1,2}}(?=\s*(?:$|[?.!])))"
    rf"|(?<![\w\-])(?:\d{{1,3}}|nửa|nua|mấy|may|vài|vai|hai|ba)\s+{_PERIOD_MARK}"
    r"|(?<!\w)(?:hết|het|đầu|dau|cuối|cuoi|giữa|giua|nửa|nua|early|late|mid|beginning\s+of|start\s+of|end\s+of|half\s+of)\s+"
    rf"(?:the\s+)?{_PERIOD_MARK}"
    rf"|{_PERIOD_MARK}\s*(?:[-–]|(?:đến|den|tới|to|until|through)(?!\w))\s*(?=\d|{_PERIOD_MARK}|ngày|tháng|thang|tuần|tuan|quý|quy|cuối|cuoi)"
    rf"|{_PERIOD_MARK}\s*(?:trở\s+về|tro\s+ve)(?!\w)"
    rf"|{_PERIOD_MARK}\s*(?:và|va|and|,)\s*\d{{1,2}}(?!\d)(?!\s*(?:đơn|don|giao|orders?|₫|đ))"
)
_NUM_WORD_PAT = r"(?:\d+|mấy|may|vài|vai|hai|ba|bốn|bon|năm|sáu|bảy|bay|mười|muoi|nhiều|nhieu)"
# Harmless uses of a time unit: they do not name one period.
_NEUTRAL_TIME_RE = re.compile(
    r"(?<!\w)(?:mỗi|moi|hàng|hang|theo|từng|tung|một|mot|bao\s+nhiêu|bao\s+nhieu|qua\s+các)\s+(?:ngày|ngay|tuần|tuan|tháng|thang|quý|quy|năm|nam)(?!\w|\s+(?:qua|gần|gan|trước|truoc|nay))"
    r"|(?<!\w)(?:ngày|tuần|tuan|tháng|thang|quý|năm|nam)\s+(?:nào|nao)(?!\w)"
    rf"|(?<!\w)(?:trong|cả|ca|hồi|hoi)\s+(?:(?:ngày|tuần|tuan|tháng|thang|quý|năm)\s+)?(?={_PERIOD_MARK})"
    rf"|(?<!\w)(?:ngày|ngay)\s+(?={_PERIOD_MARK})"
    r"|(?<!\w)(?:quý\s+(?:khách|vị|anh|chị)|quy\s+(?:khach|vi|anh|chi|trinh|dinh|tac))(?!\w)"
    r"|\b(?:per|each|every|by|which|what)\s+(?:day|week|month|quarter|year)\b"
)
# Whatever time wording is left once resolved periods and neutral uses are removed. "ngay", "quy" and
# "nam"/"năm" are also common non-time words, so those count only beside a number or a relative word.
_LEFTOVER_TIME_RE = re.compile(
    _VAGUE_TIME_MARK
    + r"|(?<!\w)(?:ngày|hôm|tuần|tuan|tháng|thang|quý)(?!\w)"
    + r"|(?<!\w)(?:năm|nam|hom)\s+(?:qua|vừa|vua|gần|gan|trước|truoc|sau|tới|này|nay|rồi|roi|ngoái|ngoai|kia|đó)(?!\w)"
    + rf"|(?<!\w){_NUM_WORD_PAT}\s*(?:ngay|quy|giờ|gio|tiếng|tieng|h)\s+"
    + r"(?:qua|vừa|vua|gần|gan|trước|truoc|trở|tro|nay|liền|lien|tới|sau)(?!\w)"
    + r"|(?<!\w)\d+\s+(?:ngay|năm|nam)(?!\w)"
    + r"|(?<!\w)trong\s+(?:ngay|nam)(?!\w)"
    + r"|(?<!\w)quy\s+(?:một|mot|hai|ba|bốn|bon|tư|i{1,3}|iv)(?!\w)"
    + r"|(?<!\w)(?:gần\s+đây|gan\s+day|dạo\s+này|dao\s+nay|kỳ\s+trước|ky\s+truoc|"
    + r"(?:sáng|sang|trưa|trua|chiều|chieu|tối|toi|đêm|dem|bữa|bua)\s+(?:nay|qua))(?!\w)"
    + r"|\b(?:days?|weeks?|weekends?|months?|quarters?|years?|hours?\s+ago|h[12]|last\s+(?:period|night))\b"
    + r"|\b(?:recently|lately|tonight|this\s+(?:morning|afternoon|evening))\b"
    # 28.11 or 28-11 on its own, but not a price, a percentage or "3-5 đơn"
    + r"|(?<![\w.,/\-])(?:0?[1-9]|[12]\d|3[01])[.-](?:0?[1-9]|1[0-2])(?![\w/\-]|[.,]\d|\s*(?:%|tr|k|đ|₫|triệu|trieu|nghìn|nghin|ngàn|ngan|đơn|don|giao))"
)

_LAST_N_DAYS_RE = re.compile(
    r"(?<!\w)(\d{1,4})\s+(?:ngày|ngay)\s+(?:qua|gần\s+đây|gan\s+day)(?!\w)"
    r"|\b(?:last|past)\s+(\d{1,4})\s+days?\b",
    re.IGNORECASE,
)
_VN_SINGLE_DATE_RE = re.compile(
    r"(?:(?<!\w)(?:ngày|ngay)\s+)?(?<!\d)(\d{1,2})/(\d{1,2})(?:/(20\d{2}))?(?!\d)",
    re.IGNORECASE,
)
_REL_QUARTER_RE = re.compile(
    r"(?<!\w)(?:quý|quy)\s+(này|nay|trước|truoc)(?!\w)|\b(this|last)\s+quarter\b",
    re.IGNORECASE,
)
_REL_MONTH_RE = re.compile(
    r"(?<!\w)(?:tháng|thang)\s+(này|nay|trước|truoc)(?!\w)|\b(this|last)\s+month\b",
    re.IGNORECASE,
)
_REL_WEEK_RE = re.compile(
    r"(?<!\w)(?:tuần|tuan)\s+(này|nay|trước|truoc)(?!\w)|\b(this|last)\s+week\b",
    re.IGNORECASE,
)
_REL_DAY_RE = re.compile(
    r"(?<!\w)(hôm\s+kia|hom\s+kia|day\s+before\s+yesterday"
    r"|hôm\s+qua|hom\s+qua|yesterday|hôm\s+nay|hom\s+nay|today)(?!\w)",
    re.IGNORECASE,
)
_YEAR_RE = re.compile(
    r"(?<!\w)(?:năm|nam)\s+(nay)(?!\w)"
    r"|\b(this)\s+year\b"
    r"|(?<!\w)(?:năm|nam|year|in)\s+(20\d{2})(?!\w|[-/])",
    re.IGNORECASE,
)
_VN_WEEKDAY_RE = re.compile(
    r"(?<!\w)(?:thứ|thu)\s*(?:[2-7]|hai|ba|tư|tu|năm|nam|sáu|sau|bảy|bay)(?!\w)"
    r"|(?<!\w)(?:chủ\s+nhật|chu\s+nhat)(?!\w)",
    re.IGNORECASE,
)
_EN_WEEKDAY_FULL_RE = re.compile(
    r"\b(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b",
    re.IGNORECASE,
)
_EN_WEEKDAY_ABBR_RE = re.compile(
    r"\b(?:(?:last|this|next|past)\s+(?:mon|tue|wed|thu|fri|sat|sun)"
    r"|(?:mon|tue|wed|thu|fri|sat|sun)(?:\s*[-–]\s*|\s+(?:to|through|until)\s+)(?:mon|tue|wed|thu|fri|sat|sun))\b",
    re.IGNORECASE,
)
_UNSUPPORTED_REL_TIME_RE = re.compile(
    r"(?<!\w)(?:tuần|tuan|tháng|thang|quý|quy|năm|nam)\s+(?:trước|truoc)\s+(?:nữa|nua)(?!\w)"
    r"|(?<!\w)(?:tuần|tuan|tháng|thang|quý|quy|năm|nam)\s+(?:tới|toi|sau|vừa\s+rồi|vua\s+roi)(?!\w)"
    r"|(?<!\w)(?:năm|nam)\s+(?:ngoái|ngoai|trước|truoc)(?!\w)"
    r"|(?<!\w)(?:ngày\s+mai|ngay\s+mai|hôm\s+trước|hom\s+truoc)(?!\w)"
    r"|(?<!\w)(?:tuần|tuan)\s+(?:thứ\s+|thu\s+)?\d+(?!\w)"
    r"|(?<!\w)(?:đầu|dau|cuối|cuoi|giữa|giua)\s+(?:tuần|tuan|tháng|thang|quý|quy|năm|nam)(?!\w)"
    r"|(?<!\w)\d+\s+(?:tuần|tuan|tháng|thang|quý|quy|năm|nam)\s+(?:trước|truoc|qua|gần\s+đây|gan\s+day)(?!\w)"
    r"|(?<!\w)(?:ngày|ngay)\s+\d{1,2}(?!\s*/|\d)"
    r"|\b(?:next|following)\s+(?:week|month|quarter|year|day)\b"
    r"|\b(?:last|previous)\s+year\b"
    r"|\btomorrow\b"
    r"|\bweek\s+\d+\b"
    r"|\b\d+\s+(?:weeks?|months?|quarters?|years?)\s+ago\b",
    re.IGNORECASE,
)

_TOKEN_RE = re.compile(r"[^\W_]+")
_BN_WORD_RE = re.compile(r"(?<!\w)bn(?!\w)")
_BN_AFTER_GREETING_RE = re.compile(r"(?<!\w)(?:chào|chao)(?:,\s*|\s+)$")
_BN_BEFORE_YOU_RE = re.compile(
    r"^\s+(?:làm|lam|(?:có|co)\s+(?:thể|the)|giúp|giup|(?:hỗ|ho)\s+(?:trợ|tro)|(?:là|la)\s+ai)(?!\w)"
)
_ABBR_PATTERNS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"(?<!\w)(?:bnhieu|bnh)(?!\w)"), "bao nhiêu"),
    (re.compile(r"(?<!\w)gd(?!\w)"), "giao dịch"),
    (re.compile(r"(?<!\w)(?:đc|dc)(?!\w)"), "được"),
    (re.compile(r"(?<!\w)(?:ko|hok|k)(?!\w)"), "không"),
    (re.compile(r"(?<!\w)dt(?!\w)"), "doanh thu"),
    (re.compile(r"(?<!\w)hnay(?!\w)"), "hôm nay"),
    (re.compile(r"(?<!\w)hqua(?!\w)"), "hôm qua"),
    (re.compile(r"(?<!\w)trc(?!\w)"), "trước"),
)
_MONTH_ABBR_RE = re.compile(r"(?<!\w)t(1[0-2]|0?[1-9])(?!\w)")
_WEEK_WORD_RE = re.compile(r"(?<!\w)(?:tuần|tuan)(?!\w)")
_REL_TIME_FOLLOW_RE = re.compile(r"^\s+(?:này|nay|sau|trước|truoc)(?!\w)")
_YEAR_FOLLOW_RE = re.compile(r"^(?:\s*/\s*|\s+)20\d{2}(?!\w)")
_DOANH_THU_BEFORE_RE = re.compile(r"(?<!\w)doanh\s+thu\s+$")
_WEEKDAY_RANGE_RE = re.compile(
    r"(?<!\w)t[2-7](?:\s*[-–]\s*|\s+(?:đến|den|tới|toi)\s+)t[2-7](?!\w)"
)
_VN_WEEKDAY_RANGE_RE = re.compile(
    r"(?<!\w)(?:thứ|thu)\s*[2-7](?:\s*[-–]\s*|\s+(?:đến|den|tới|toi)\s+)(?:thứ|thu)\s*[2-7](?!\w)",
    re.IGNORECASE,
)
_EN_WEEKDAY_RANGE_RE = re.compile(
    r"\b(?:mon(?:day)?|tue(?:sday)?|wed(?:nesday)?|thu(?:rsday)?|fri(?:day)?|sat(?:urday)?|sun(?:day)?)"
    r"(?:\s*[-–]\s*|\s+(?:to|through|until)\s+)"
    r"(?:mon(?:day)?|tue(?:sday)?|wed(?:nesday)?|thu(?:rsday)?|fri(?:day)?|sat(?:urday)?|sun(?:day)?)\b",
    re.IGNORECASE,
)
_WEEKDAY_SINGLE_TOKEN_RE = re.compile(r"(?<!\w)t[2-7](?!\w)", re.IGNORECASE)
_WEEKDAY_REL_TOKEN_RE = re.compile(
    r"(?<!\w)t[2-7]\s+(?:này|nay|trước|truoc|sau)(?!\w)",
    re.IGNORECASE,
)
_QUARTER_RE = re.compile(
    r"(?<!\w)(?:quý|quy)\s*([1-4])(?:\s*(?:/|-|\s+năm|\s+nam)?\s*(20\d{2}))?(?!\w)"
    r"|(?<!\w)q([1-4])(?:\s*(?:/|-|\s+năm)?\s*(20\d{2}))?(?!\w)",
    re.IGNORECASE,
)
_QUARTER_INVALID_RE = re.compile(
    r"(?<!\w)(?:quý|quy)\s*(?:0|[5-9]|\d{2,})(?!\w)|(?<!\w)q(?:0|[5-9])(?!\w)",
    re.IGNORECASE,
)
_VI_DIACRITIC_RE = re.compile(
    r"[àáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ]",
    re.IGNORECASE,
)
_ORDINAL_NEIGHBOUR_WORDS: frozenset[str] = frozenset(
    {"lần", "lan", "đơn", "don", "khách", "khach", "người", "nguoi", "cái", "cai", "bước", "buoc"}
)
_BARE_THU_NON_WEEKDAY_PREV: frozenset[str] = frozenset(
    {"doanh", "tien", "phi", "da", "tong", "muc", "nguon", "khoan"}
)
_WEEKDAY_CUE_PHRASES: tuple[str, ...] = (
    "cn",
    "chủ nhật",
    "hôm qua",
    "hôm nay",
    "vừa rồi",
)
_WEEKDAY_SINGLE_CUE_PHRASES: tuple[str, ...] = (
    *_WEEKDAY_CUE_PHRASES,
    "tuần này",
    "tuần trước",
)


def _strip_diacritics(text: str) -> str:
    s = unicodedata.normalize("NFC", text).lower().replace("đ", "d")
    s = unicodedata.normalize("NFD", s)
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    return unicodedata.normalize("NFC", s)


def _expand_bn(text: str) -> str:
    def _replace_bn(m: re.Match[str]) -> str:
        before = text[: m.start()]
        after = text[m.end() :]
        if _BN_AFTER_GREETING_RE.search(before) or _BN_BEFORE_YOU_RE.match(after):
            return "bạn"
        return "bao nhiêu"

    return _BN_WORD_RE.sub(_replace_bn, text)


def _expand_month_abbrs(text: str) -> str:
    if _WEEK_WORD_RE.search(text):
        return text
    has_weekday_cue = bool(_WEEKDAY_RANGE_RE.search(text)) or _has_any_phrase(
        _tokenize(text), _WEEKDAY_CUE_PHRASES
    )

    def _replace_month(m: re.Match[str]) -> str:
        after = text[m.end() :]
        if _REL_TIME_FOLLOW_RE.match(after):
            return m.group(0)
        month_num = int(m.group(1))
        if month_num >= 10:
            return f"tháng {month_num}"
        if _YEAR_FOLLOW_RE.match(after):
            return f"tháng {month_num}"
        if 2 <= month_num <= 7 and has_weekday_cue:
            return m.group(0)
        before = text[: m.start()]
        if _DOANH_THU_BEFORE_RE.search(before):
            return f"tháng {month_num}"
        return m.group(0)

    return _MONTH_ABBR_RE.sub(_replace_month, text)


def _prepare_question(text: str) -> str:
    """Lowercase NFC question with context-aware chat and month abbreviations expanded, preserving diacritics."""
    s = unicodedata.normalize("NFC", (text or "")[:_MAX_QUESTION_CHARS]).lower()
    s = _expand_bn(s)
    for pattern, replacement in _ABBR_PATTERNS:
        s = pattern.sub(replacement, s)
    s = _expand_month_abbrs(s)
    return re.sub(r"\s+", " ", s).strip()


def _tokenize(text: str) -> tuple[str, ...]:
    return tuple(_TOKEN_RE.findall(unicodedata.normalize("NFC", text).lower()))


def _token_matches(q_tok: str, p_tok: str, p_stripped: str) -> bool:
    """Match identical tokens, or an unaccented question token equal to the stripped phrase token."""
    if q_tok == p_tok:
        return True
    return q_tok == _strip_diacritics(q_tok) and q_tok == p_stripped


def _has_phrase(q_tokens: tuple[str, ...], phrase: str) -> bool:
    """Match an accented phrase against question tokens without colliding differently accented words."""
    p_norm = unicodedata.normalize("NFC", phrase).lower().strip()
    p_tokens = _tokenize(p_norm)
    n = len(p_tokens)
    if n == 0 or n > len(q_tokens):
        return False
    p_pairs = tuple((pt, _strip_diacritics(pt)) for pt in p_tokens)
    for start in range(len(q_tokens) - n + 1):
        end = start + n
        if all(
            _token_matches(q_tokens[start + offset], pt, ps)
            for offset, (pt, ps) in enumerate(p_pairs)
        ):
            if p_norm == "thu trùng" and end < len(q_tokens) and q_tokens[end] in ("bình", "binh"):
                continue
            if p_norm == "trả thiếu" and start > 0 and q_tokens[start - 1] in ("kiểm", "kiem", "điều", "dieu"):
                continue
            return True
    return False


def _has_any_phrase(q_tokens: tuple[str, ...], phrases: tuple[str, ...]) -> bool:
    return any(_has_phrase(q_tokens, phrase) for phrase in phrases)


def _matches_money_where(q_tokens: tuple[str, ...]) -> bool:
    """Match 'tiền ... ở đâu' with accent-aware tokens so 'tiện ... ở đâu' does not collide."""
    tien_idx: int | None = None
    for idx, tok in enumerate(q_tokens):
        if _token_matches(tok, "tiền", "tien"):
            tien_idx = idx
            break
    if tien_idx is None:
        return False
    for idx in range(tien_idx + 1, len(q_tokens) - 1):
        if _token_matches(q_tokens[idx], "ở", "o") and _token_matches(q_tokens[idx + 1], "đâu", "dau"):
            return True
    return False


def _is_standalone_greeting(q_tokens: tuple[str, ...]) -> bool:
    if not q_tokens:
        return False
    if not any(_token_matches(q_tokens[0], lead, _strip_diacritics(lead)) for lead in _GREETING_LEAD_TOKENS):
        return False
    rest = q_tokens[1:]
    if not rest:
        return True
    for tail in _GREETING_TAIL_PHRASES:
        tail_tokens = _tokenize(tail)
        if len(rest) == len(tail_tokens) and all(
            _token_matches(r_tok, t_tok, _strip_diacritics(t_tok))
            for r_tok, t_tok in zip(rest, tail_tokens)
        ):
            return True
    return False


_P1_PHRASES: tuple[str, ...] = (
    "p1",
    "rủi ro cao",
    "ưu tiên cao",
    "khẩn cấp",
    "nghiêm trọng",
    "high risk",
    "high priority",
    "urgent",
    "critical",
)
_P2_PHRASES: tuple[str, ...] = ("p2", "ưu tiên trung bình", "medium priority")
_P3_PHRASES: tuple[str, ...] = ("p3", "ưu tiên thấp", "low priority")
_PENDING_APPROVAL_PHRASES: tuple[str, ...] = (
    "pending approval",
    "chờ duyệt",
    "chờ phê duyệt",
    "awaiting approval",
)
_PROPOSED_PHRASES: tuple[str, ...] = ("proposed", "đã đề xuất")
_APPROVED_PHRASES: tuple[str, ...] = ("approved", "đã duyệt")
_REJECTED_PHRASES: tuple[str, ...] = ("rejected", "từ chối")

_REINVESTIGATE_PHRASES: tuple[str, ...] = (
    "kiểm tra lại",
    "điều tra lại",
    "tính lại",
    "nghi ngờ",
    "ghép nhầm",
    "đã hoàn rồi",
    "chắc đã chọn đúng tuyến",
    "chọn đúng tuyến",
    "kiểm tra giúp",
    "check lại",
    "soát lại",
)
_CASE_STATS_PHRASES: tuple[str, ...] = (
    "bao nhiêu hồ sơ",
    "hồ sơ mới",
    "đã giải quyết",
    "hồ sơ đã đóng",
    "hồ sơ còn mở",
    "case đã đóng",
    "case còn mở",
    "thống kê hồ sơ",
    "vòng đời hồ sơ",
)
_PREFILL_DRAFT_PHRASES: tuple[str, ...] = (
    "soạn nháp",
    "điền nháp",
    "điền sẵn bản nháp",
    "điền sẵn nháp",
    "bản nháp",
    "nháp hoàn",
    "nháp khiếu nại",
    "nháp bút toán",
    "tạo bản nháp",
    "lập bản nháp",
    "viết bản nháp",
    "soạn khiếu nại",
)
_VPBANK_ADVISORY_PHRASES: tuple[str, ...] = (
    "biểu phí",
    "kênh này phù hợp",
    "chấm kênh",
    "đề xuất kênh",
    "tư vấn kênh",
    "so sánh kênh",
    "phí vpbank",
)
_CONSENT_GUIDE_PHRASES: tuple[str, ...] = (
    "tắt chia sẻ",
    "bật chia sẻ",
    "chia sẻ dữ liệu",
    "đồng ý chia sẻ",
    "quyền đồng ý",
    "cơ chế đồng ý",
    "tắt đồng ý",
    "bật đồng ý",
    "thu hồi đồng ý",
    "đồng ý ai",
    "rm sẽ xem được",
    "rm xem được",
)
_SINGLE_ORDER_PHRASES: tuple[str, ...] = ("đơn này", "đơn hàng này", "this order")
_PERIOD_OVERVIEW_GUARD_PHRASES: tuple[str, ...] = (
    "tổng quan",
    "doanh thu",
    "đang về",
    "đang chờ về",
    "bên nào đang giữ",
    "overview",
    "revenue",
    "in transit",
)
_EN_EXTRA_ANOMALY_PHRASES: tuple[str, ...] = ("errors", "wrong orders", "failed orders")
_ANOMALY_QUERY_PHRASES: tuple[str, ...] = (
    "bất thường",
    "thất thường",
    "đơn lệch",
    "đơn hàng lệch",
    "giao dịch lệch",
    "đơn nào lệch",
    "đơn nào bị lệch",
    "đơn nào lỗi",
    "đơn nào bị lỗi",
    "đơn nào sai lệch",
    "đơn nào chưa khớp",
    "đơn nào không khớp",
    "giao dịch nào lệch",
    "giao dịch nào bị lệch",
    "giao dịch nào lỗi",
    "có gì lệch",
    "gì lệch",
    "có đơn lệch",
    "có giao dịch lệch",
    "danh sách đơn",
    "danh sách đơn hàng",
    "danh sách giao dịch",
    "list orders",
    "order list",
    "orders list",
    "bị lệch",
    "lệch nhiều",
    "bị lỗi",
    "đơn lỗi",
    "đơn hàng lỗi",
    "giao dịch lỗi",
    "cần xử lý",
    "sai lệch",
    "rủi ro cao",
    "ngoại lệ",
    "đơn p1",
    "đơn p2",
    "đơn p3",
    "ưu tiên p1",
    "ưu tiên cao",
    "lệch tiền",
    "chưa khớp",
    "không khớp",
    "thu trùng",
    "trừ tiền hai lần",
    "cod chưa nộp",
    "chưa nộp cod",
    "lệch phí",
    "phí cao hơn",
    *_EN_EXTRA_ANOMALY_PHRASES,
)
_APPROVAL_STATUS_PHRASES: tuple[str, ...] = (
    "cấp duyệt",
    "hai người",
    "2 người",
    "hàng chờ duyệt",
    "phê duyệt",
    "chờ duyệt",
    "trạng thái duyệt",
    "cần duyệt",
    "duyệt cấp",
)
_PERIOD_METRICS_PHRASES: tuple[str, ...] = (
    "đơn quá hạn",
    "đơn mới",
    "doanh thu",
    "tổng quan",
    "bán được",
    "đang về",
    "đang chờ về",
    "chờ về",
    "quá hạn",
    "kỳ này",
    "tháng này",
    "tháng trước",
    "last month",
    "bên nào đang giữ",
    "ai đang giữ tiền",
    "ai giữ tiền",
    "dòng tiền",
    "tỷ lệ khớp",
    "tổng số đơn",
    "tổng tiền",
    "đã khớp",
    "khớp được",
    "tiền đã khớp",
    "bao nhiêu đơn",
    "in transit",
    "how many orders",
    "total orders",
    "total revenue",
    "matched amount",
    "total matched",
    "how much matched",
    "how much money",
)
_MATCHED_METRIC_PHRASES: tuple[str, ...] = (
    "đã khớp",
    "khớp được",
    "tiền đã khớp",
    "matched",
)
_IN_TRANSIT_COUNT_PHRASES: tuple[str, ...] = (
    "bao nhiêu đơn đang về",
    "bao nhiêu đơn đang chờ về",
    "mấy đơn đang về",
    "mấy đơn đang chờ về",
    "số đơn đang về",
    "số đơn đang chờ về",
    "how many orders are in transit",
    "how many orders in transit",
    "how many in transit orders",
    "in transit orders",
    "orders in transit",
    "orders are in transit",
)
_ORDER_EXPLAIN_PHRASES: tuple[str, ...] = (
    "đơn này",
    "đơn hàng này",
    "vì sao",
    "tại sao",
    "thiếu tiền",
    "giải thích",
    "hoàn tiền",
    "phí giao dịch",
    "phí thanh toán",
    "phí thẻ",
    "phí cổng thanh toán",
    "trừ phí",
    "tính phí",
    "chi tiết đơn",
    "xem đơn",
)
_EXPLICIT_SHOP_WIDE_PHRASES: tuple[str, ...] = (
    "đơn quá hạn",
    "đơn mới",
    "bao nhiêu đơn",
    "bao nhiêu giao dịch",
    "mấy đơn",
    "mấy giao dịch",
    "số đơn",
    "đơn nào",
    "giao dịch nào",
    "kênh nào",
    "các đơn",
    "những đơn",
    "các giao dịch",
    "những giao dịch",
    "danh sách",
    "liệt kê",
    "tất cả",
    "toàn bộ",
    "how many orders",
    "how many",
    "total orders",
    "total revenue",
    "tổng số đơn",
    "tổng quan",
    "overview",
    "cửa hàng",
    "shop mình",
    "doanh thu",
    "revenue",
    "bán được",
    "kênh shopee",
    "kênh tiktok",
    "kênh lazada",
    "kênh grab",
    "kênh pos",
    "kênh web",
    "errors",
    "wrong orders",
    "failed orders",
)
_SHOP_WIDE_QUERY_PHRASES: tuple[str, ...] = (
    *_EXPLICIT_SHOP_WIDE_PHRASES,
    "tỷ lệ khớp",
    "đã khớp",
    "khớp được",
    "tổng tiền",
    "đang về",
    "đang chờ về",
    "chờ về",
    "in transit",
    "how much matched",
    "matched amount",
    "total matched",
    "total money",
    "kỳ này",
)
_THANKS_PHRASES: tuple[str, ...] = (
    "cảm ơn",
    "cám ơn",
    "thanks",
    "thank you",
    "thank u",
    "thx",
    "tks",
    "appreciate it",
    "much appreciated",
)
_THANKS_FILLER_TOKENS: tuple[str, ...] = (
    "bạn",
    "anh",
    "chị",
    "em",
    "shop",
    "ad",
    "dosana",
    "trợ",
    "lý",
    "nhiều",
    "rất",
    "lắm",
    "nha",
    "nhé",
    "ạ",
    "ơi",
    "ok",
    "okay",
    "for",
    "that",
    "this",
    "it",
    "so",
    "very",
    "much",
    "a",
    "lot",
    "again",
    "you",
    "really",
    "i",
    "we",
    "your",
    "help",
    "the",
    "info",
    "assistant",
    "bot",
    "ai",
    "great",
)
_STRONG_ORDER_PHRASES: tuple[str, ...] = (
    "this transaction",
    "đơn này",
    "đơn hàng này",
    "đơn đó",
    "đơn hàng đó",
    "đơn kia",
    "mã này",
    "mã đó",
    "giao dịch này",
    "giao dịch đó",
    "cái này",
    "cái đó",
    "khoản này",
    "khoản đó",
    "hồ sơ này",
    "hồ sơ đó",
    "của nó",
    "this order",
    "that order",
    "the order",
    "this one",
    "that one",
    "about that",
    "explain that",
    "check that",
)
_WEAK_ORDER_PHRASES: tuple[str, ...] = (
    "của đơn",
    "đơn trên",
    "tiền về chưa",
    "đã về chưa",
    "vì sao",
    "tại sao",
    "sao lại lệch",
    "sao lệch",
    "thiếu tiền",
    "why",
    "ai xử lý",
    "ai phụ trách",
    "chi tiết",
    "cụ thể hơn",
    "rõ hơn",
    "xem thêm",
    "details",
    "detail",
)
_SHOP_TOPIC_PHRASES: tuple[str, ...] = (
    "doanh thu",
    "revenue",
    "sales",
    "bán được",
    "cửa hàng",
    "shop",
    "anomalies",
    "nợ tiền",
    "tiền tôi",
    "tiền mình",
)
_ANOMALY_LIST_PHRASES: tuple[str, ...] = (
    "đơn lệch",
    "đơn hàng lệch",
    "giao dịch lệch",
    "đơn bị lệch",
    "đơn lỗi",
    "đơn bị lỗi",
    "đơn bất thường",
    "giao dịch bất thường",
    "đơn chưa khớp",
    "đơn không khớp",
    "đơn p1",
    "đơn p2",
    "đơn p3",
)
# With an order open, a question on one of these topics is about that order.
_ORDER_TOPIC_PHRASES: tuple[str, ...] = (
    "trạng thái",
    "nguyên nhân",
    "thu thừa",
    "quyết toán",
    "phí",
    "đã hoàn",
    "status",
    "root cause",
    "overpaid",
    "payout",
    "settlement",
    "lệch",
    "thiếu",
    "tiền",
    "chứng từ",
    "xử lý",
    "làm gì",
    "khách",
    "shipper",
    "đối soát",
    "nghiêm trọng",
    "kênh",
    "khớp",
    "missing",
    "short",
    "paid",
    "next",
    "handle",
    "handles",
    "evidence",
    "money",
    "sao lại thế",
    "chuyện gì",
    "what happened",
    "bằng chứng",
    "khắc phục",
    "khiếu nại",
    "bước tiếp theo",
    "rủi ro",
    "ngày đặt",
    "đặt ngày nào",
)
_THIS_THAT_VERB_NEXT: frozenset[str] = frozenset(
    {"been", "match", "matched", "is", "was", "has", "not", "mean", "late", "due", "wrong"}
)
_ORDER_PREDICATE_TOKENS: tuple[str, ...] = (
    "đã",
    "đang",
    "bị",
    "chưa",
    "không",
    "còn",
    "có",
    "về",
    "thiếu",
    "khớp",
    "sao",
    "thế",
    "như",
    "vì",
    "tại",
)
_ORDER_PLURAL_PREV_TOKENS: frozenset[str] = frozenset(
    {
        "nhiêu",
        "nhieu",
        "mấy",
        "may",
        "các",
        "cac",
        "những",
        "nhung",
        "mọi",
        "moi",
        "tất",
        "tat",
        "cả",
        "ca",
        "số",
        "so",
        "nhiều",
        "có",
        "co",
        "danh",
        "sách",
        "sach",
        "lọc",
        "loc",
        "xem",
    }
)
_MORE_NEGATION_PREV_TOKENS: frozenset[str] = frozenset(
    {"no", "not", "nothing", "any", "never", "without", "much", "one", "two"}
)
_IT_NON_ORDER_FOLLOW_TOKENS: frozenset[str] = frozenset(
    {"raining", "snowing", "sunny", "cloudy", "windy", "weather", "cold", "hot", "warm"}
)
_ORDER_ADJACENT_WORDS: frozenset[str] = frozenset(
    {"don", "hang", "cai", "khoan", "dich", "order"}
)
_BARE_NO_NON_PRONOUN_PREV: frozenset[str] = frozenset(
    {
        "an",
        "ai",
        "con",
        "tra",
        "vay",
        "bi",
        "nguoi",
        "khach",
        "chu",
        "so",
        "tien",
        "khoan",
        "phai",
        "dang",
        "chua",
        "khong",
        "da",
    }
)
_BARE_NO_NON_PRONOUN_NEXT: frozenset[str] = frozenset(
    {"more", "thanks", "thank", "way", "problem", "one", "need", "worries", "idea", "tien", "nan"}
)
_BARE_NO_VI_PREDICATE_NEXT: frozenset[str] = frozenset(
    {"bi", "da", "thieu", "lech", "dang", "khop", "con", "sao"}
)
_BARE_DO_NON_PRONOUN_NEXT: frozenset[str] = frozenset(
    {"you", "i", "we", "they", "it", "not", "this", "that", "more", "dau", "vi"}
)
_IDENTITY_GREETING_PHRASES: tuple[str, ...] = (
    "bạn được tạo bởi ai",
    "bạn được ai tạo ra",
    "ai tạo ra bạn",
    "bạn do ai tạo ra",
    "ai làm ra bạn",
    "bạn tên gì",
    "bạn tên là gì",
    "who made you",
)
_GREETING_PHRASES: tuple[str, ...] = (
    "xin chào",
    "chào bạn",
    "chào anh",
    "chào chị",
    "chào em",
    "chào shop",
    "chào ad",
    "chào dosana",
    "chào trợ lý",
    "chào buổi sáng",
    "chào buổi chiều",
    "chào buổi tối",
    "good morning",
    "good afternoon",
    "good evening",
    "hello there",
    "hi there",
    "hey there",
    "bạn làm được gì",
    "bạn làm được những gì",
    "bạn có thể làm gì",
    "bạn có thể làm được gì",
    "bạn biết làm gì",
    "bạn có thể giúp gì",
    "bạn giúp được gì",
    "bạn giúp được những gì",
    "bạn giúp gì được",
    "bạn hỗ trợ gì",
    "bạn hỗ trợ được gì",
    "hỗ trợ được gì",
    "hỗ trợ những gì",
    "trợ lý làm được gì",
    "dosana làm được gì",
    "bạn là ai",
    *_IDENTITY_GREETING_PHRASES,
    "có tính năng gì",
    "what can you do",
    "what do you do",
    "how can you help",
    "how can you assist",
    "what can you help with",
    "who are you",
    "what are your capabilities",
)
_GREETING_LEAD_TOKENS: tuple[str, ...] = (
    "chào",
    "hello",
    "hi",
    "hey",
    "alo",
    "greetings",
)
_GREETING_TAIL_PHRASES: tuple[str, ...] = (
    "dosana",
    "bot",
    "ai",
    "trợ lý",
    "bạn",
    "anh",
    "chị",
    "em",
    "shop",
    "ad",
    "ơi",
    "nha",
    "nhé",
    "ạ",
)
_DRAFT_REFUND_PHRASES: tuple[str, ...] = ("hoàn tiền", "nháp hoàn")
_DRAFT_JOURNAL_PHRASES: tuple[str, ...] = ("bút toán", "nháp bút toán")
_DRAFT_CLAIM_PHRASES: tuple[str, ...] = ("khiếu nại", "nháp khiếu nại")

_ROOT_CAUSE_LABELS_VI: dict[str, str] = {
    "FEE_NOT_ACCRUED": "Chưa hạch toán phí cổng",
    "FEE_OVERCHARGE": "Phí cao hơn hợp đồng",
    "STALE_FEE_SCHEDULE": "Nội bộ đang dùng biểu phí cũ",
    "SETTLEMENT_LATE": "Payout quá hạn",
    "REFUND_NOT_SYNCED": "Đã hoàn tiền nhưng sổ chưa đảo",
    "COD_NOT_REMITTED": "COD đã thu nhưng chưa nộp về",
    "TRANSFER_UNMATCHED": "Báo có chưa gắn được vào đơn",
    "DUPLICATE_CAPTURE": "Bị trừ tiền hai lần",
    "PARTIAL_PAYMENT": "Khách thanh toán thiếu",
    "PLATFORM_SUBSIDY_MISSING": "Chưa ghi trợ giá sàn",
    "COMMISSION_NOT_ACCRUED": "Chưa hạch toán hoa hồng sàn",
    "PROVIDER_HOLD": "Nhà cung cấp đang giữ tiền",
    "SHIPPING_OMITTED": "Payout thiếu tiền ship",
    "CHARGEBACK": "Bị ghi nợ tranh chấp thẻ",
    "CANCEL_NOT_REFUNDED": "Đơn hủy nhưng chưa hoàn khách",
    "ORDER_MAPPING_ERROR": "Gắn nhầm mã đơn",
    "FALSE_PAYMENT_SUCCESS": "POS báo thành công nhưng không có tiền",
    "CASH_DRAWER_SHORT": "Tiền mặt cuối ca bị thiếu",
    "WITHHOLDING_NOT_ACCRUED": "Chưa ghi khoản khấu trừ trên payout",
    "PAYOUT_NETTING": "Bị phạt payout dù giao đúng hạn",
}

_ROOT_CAUSE_LABELS_EN: dict[str, str] = {
    "FEE_NOT_ACCRUED": "Gateway fee not accrued",
    "FEE_OVERCHARGE": "Fee charged above contract",
    "STALE_FEE_SCHEDULE": "Internal schedule uses stale fee rate",
    "SETTLEMENT_LATE": "Settlement payout overdue",
    "REFUND_NOT_SYNCED": "Refund issued but books not reversed",
    "COD_NOT_REMITTED": "COD collected but not remitted",
    "TRANSFER_UNMATCHED": "Bank transfer credit unmatched to order",
    "DUPLICATE_CAPTURE": "Duplicate payment capture",
    "PARTIAL_PAYMENT": "Partial customer payment",
    "PLATFORM_SUBSIDY_MISSING": "Platform subsidy not recorded",
    "COMMISSION_NOT_ACCRUED": "Marketplace commission not accrued",
    "PROVIDER_HOLD": "Funds held by payment provider",
    "SHIPPING_OMITTED": "Shipping amount omitted from payout",
    "CHARGEBACK": "Card dispute chargeback",
    "CANCEL_NOT_REFUNDED": "Cancelled order not refunded to customer",
    "ORDER_MAPPING_ERROR": "Incorrect order ID mapping",
    "FALSE_PAYMENT_SUCCESS": "POS reported success without settlement funds",
    "CASH_DRAWER_SHORT": "End-of-shift cash drawer shortfall",
    "WITHHOLDING_NOT_ACCRUED": "Payout withholding not accrued",
    "PAYOUT_NETTING": "Payout penalty deducted despite on-time delivery",
    "IN_TRANSIT": "In-transit within settlement SLA",
    "NONE": "Matched (no discrepancy)",
}

_APPROVAL_STATUS_LABELS_VI: dict[str, str] = {
    "NONE": "Không cần duyệt",
    "PROPOSED": "Đã đề xuất",
    "PENDING_APPROVAL": "Chờ phê duyệt",
    "APPROVED": "Đã duyệt",
    "REJECTED": "Từ chối",
}

_APPROVAL_STATUS_LABELS_EN: dict[str, str] = {
    "NONE": "No approval required",
    "PROPOSED": "Proposed",
    "PENDING_APPROVAL": "Pending approval",
    "APPROVED": "Approved",
    "REJECTED": "Rejected",
}

_KNOWN_ROOT_CAUSE_CODES: tuple[str, ...] = tuple(_ROOT_CAUSE_LABELS_VI.keys())

_ROOT_CAUSE_PHRASE_MAP: tuple[tuple[tuple[str, ...], str], ...] = (
    (("thu trùng", "trừ tiền hai lần", "trừ hai lần", "duplicate capture", "charged twice", "double charged"), "DUPLICATE_CAPTURE"),
    (("cod chưa nộp", "chưa nộp cod", "shipper chưa nộp", "cod not remitted", "unremitted cod"), "COD_NOT_REMITTED"),
    (("phí cao hơn", "lệch phí", "thu thừa phí", "fee overcharge", "overcharged fee"), "FEE_OVERCHARGE"),
    (("payout quá hạn", "chậm payout", "quá hạn quyết toán", "settlement late", "late payout", "overdue payout"), "SETTLEMENT_LATE"),
    (("tranh chấp thẻ", "chargeback", "chargebacks"), "CHARGEBACK"),
    (("hủy chưa hoàn", "chưa hoàn khách", "cancel not refunded", "cancelled not refunded"), "CANCEL_NOT_REFUNDED"),
    (("thanh toán thiếu", "trả thiếu", "partial payment"), "PARTIAL_PAYMENT"),
    (("báo có chưa gắn", "chuyển khoản chưa khớp", "unmatched transfer"), "TRANSFER_UNMATCHED"),
    (("hoàn tiền chưa đảo", "sổ chưa đảo", "refund not synced"), "REFUND_NOT_SYNCED"),
    (("giữ tiền", "tạm giữ", "provider hold", "funds held"), "PROVIDER_HOLD"),
)


def _rc_label(code: str, locale: Locale) -> str:
    if locale == "en":
        return _ROOT_CAUSE_LABELS_EN.get(code, code)
    return _ROOT_CAUSE_LABELS_VI.get(code, code)


def _approval_label(status: str, locale: Locale) -> str:
    if locale == "en":
        return _APPROVAL_STATUS_LABELS_EN.get(status, status)
    return _APPROVAL_STATUS_LABELS_VI.get(status, status)


def _disclaimer(locale: Locale) -> str:
    return ADVISORY_DISCLAIMER_EN if locale == "en" else ADVISORY_DISCLAIMER


def _lock_reason_en(order_root_cause: str, draft_type: DraftType, exposure_vnd: int, changes_books: bool) -> str:
    if order_root_cause == "IN_TRANSIT":
        return "Order is still within settlement SLA — cannot file a claim yet."
    if order_root_cause == "NONE":
        return "Order is already matched (0 ₫) — no action draft is required."
    if draft_type == "claim" and exposure_vnd <= 0:
        return "Claim drafts are only enabled when the merchant has positive receivable exposure (> 0 ₫)."
    if draft_type == "refund" and exposure_vnd >= 0:
        return "Refund drafts are only enabled when customer overpayment exists (open exposure < 0 ₫)."
    if draft_type == "journal" and not changes_books:
        return "This order does not require an accounting journal adjustment."
    return "Draft creation is locked for this order."


def _extract_channel_code(ctx: AssistantQueryContext) -> str | None:
    """Extract normalized channel code from target_context or question text."""
    tc = ctx.target_context
    if tc and tc.channel_code:
        return tc.channel_code.strip().upper()
    q = ctx.question.lower()
    q_tokens = _tokenize(_prepare_question(ctx.question))
    if "shopeefood" in q or "shopee food" in q or re.search(r"\bsfood\b", q):
        return "SFOOD"
    if "shopee" in q:
        return "SHOPEE"
    if "tiktok" in q:
        return "TIKTOK"
    if "lazada" in q:
        return "LAZADA"
    if "grab" in q:
        return "GRAB"
    if re.search(r"\bwebsite\b|\bweb\b", q):
        return "WEB"
    if re.search(r"\bpos\b", q) or _has_any_phrase(q_tokens, ("tại quầy",)):
        return "POS"
    return None


def _unique_evidence_ids(order: OrderContext) -> tuple[str, ...]:
    """Deduplicate evidence record IDs while preserving order (keeping all EvidenceItems intact)."""
    return tuple(dict.fromkeys(ev.record_id for ev in order.evidence if ev.record_id))


def _dedupe_evidence_list_in_text(text: str, order: OrderContext) -> str:
    """Deduplicate comma-separated evidence ID lists in explanation/draft text."""
    raw_ids = [ev.record_id for ev in order.evidence if ev.record_id]
    unique_ids = list(dict.fromkeys(raw_ids))
    if not raw_ids or len(unique_ids) == len(raw_ids):
        return text
    deduped_joined = ", ".join(unique_ids)
    updated = text
    for raw_joined in (
        ", ".join(ev.record_id for ev in order.evidence),
        ", ".join(raw_ids),
    ):
        if raw_joined and raw_joined != deduped_joined:
            updated = updated.replace(raw_joined, deduped_joined)
    return updated


def _extract_anomaly_filters(ctx: AssistantQueryContext) -> dict[str, Any]:
    """Extract normalized, validated order filter criteria from question & target_context."""
    q_upper = ctx.question.upper()
    q_tokens = _tokenize(_prepare_question(ctx.question))
    tc = ctx.target_context

    channel_code = _extract_channel_code(ctx)

    candidate_rc = tc.root_cause_code.strip().upper() if (tc and tc.root_cause_code) else None
    root_cause_code: str | None = (
        candidate_rc if candidate_rc in _KNOWN_ROOT_CAUSE_CODES else None
    )
    if not root_cause_code:
        for code in _KNOWN_ROOT_CAUSE_CODES:
            if code in q_upper:
                root_cause_code = code
                break
    if not root_cause_code:
        for phrases, code in _ROOT_CAUSE_PHRASE_MAP:
            if _has_any_phrase(q_tokens, phrases):
                root_cause_code = code
                break

    priority: str | None = None
    if _has_any_phrase(q_tokens, _P1_PHRASES):
        priority = "P1"
    elif _has_any_phrase(q_tokens, _P2_PHRASES):
        priority = "P2"
    elif _has_any_phrase(q_tokens, _P3_PHRASES):
        priority = "P3"

    approval_status: str | None = None
    if _has_any_phrase(q_tokens, _PENDING_APPROVAL_PHRASES):
        approval_status = "PENDING_APPROVAL"
    elif _has_any_phrase(q_tokens, _PROPOSED_PHRASES):
        approval_status = "PROPOSED"
    elif _has_any_phrase(q_tokens, _APPROVED_PHRASES):
        approval_status = "APPROVED"
    elif _has_any_phrase(q_tokens, _REJECTED_PHRASES):
        approval_status = "REJECTED"

    return {
        "channel_code": channel_code,
        "root_cause_code": root_cause_code,
        "priority": priority,
        "approval_status": approval_status,
        "only_anomalies": True,
    }


def _validate_iso_range(d1: str, d2: str) -> tuple[str | None, str | None]:
    try:
        start = date.fromisoformat(d1[:10])
        end = date.fromisoformat(d2[:10])
    except ValueError:
        return None, None
    if start > end:
        return None, None
    return start.isoformat(), end.isoformat()


def _resolve_as_of_date(
    ctx: AssistantQueryContext,
    summary: Mapping[str, Any] | None = None,
) -> str:
    if summary:
        raw_summary_date = str(summary.get("as_of_date") or "").strip()
        if raw_summary_date:
            return raw_summary_date
    raw_ctx_date = str(ctx.page_context.as_of_date or "").strip()
    if raw_ctx_date:
        return raw_ctx_date
    return "2026-12-02"


def _parse_as_of_date(raw: str | None) -> date:
    text = (raw or "").strip()
    if text:
        try:
            return date.fromisoformat(text[:10])
        except ValueError:
            pass
    return date(2026, 12, 2)


def _format_vn_date(iso_date: str) -> str:
    try:
        return date.fromisoformat(iso_date[:10]).strftime("%d/%m/%Y")
    except ValueError:
        return iso_date


def _format_period_range(period_from: str, period_to: str) -> str:
    return f"{_format_vn_date(period_from)} - {_format_vn_date(period_to)}"


def _whole_period_label(loc: Locale, as_of_date: str) -> str:
    as_of = _format_vn_date(as_of_date)
    return f"all data up to {as_of}" if loc == "en" else f"toàn kỳ dữ liệu đến {as_of}"


def _unresolved_range_note(loc: Locale, used_period_label: str) -> str:
    if loc == "en":
        return (
            "I could not resolve the specific time range in your question, "
            f"so these results use {used_period_label}. "
        )
    return (
        "Mình chưa thể xác định chính xác khoảng thời gian bạn nêu, "
        f"nên kết quả bên dưới đang tính theo {used_period_label}. "
    )


@dataclass(frozen=True)
class _TimeAnalysis:
    period_from: str | None = None
    period_to: str | None = None
    names_time: bool = False
    invalid_attempt: bool = False


def _month_bounds(year: int, month: int) -> tuple[str, str]:
    last_day = calendar.monthrange(year, month)[1]
    return f"{year}-{month:02d}-01", f"{year}-{month:02d}-{last_day:02d}"


def _quarter_bounds(year: int, quarter: int) -> tuple[str, str]:
    start_month = (quarter - 1) * 3 + 1
    end_month = start_month + 2
    last_day = calendar.monthrange(year, end_month)[1]
    return f"{year}-{start_month:02d}-01", f"{year}-{end_month:02d}-{last_day:02d}"


def _resolve_single_vn_date(
    day: int, month: int, year_str: str | None, ref: date
) -> date | None:
    if not (1 <= month <= 12 and 1 <= day <= 31):
        return None
    if year_str:
        try:
            return date(int(year_str), month, day)
        except ValueError:
            return None
    try:
        candidate = date(ref.year, month, day)
    except ValueError:
        return None
    if candidate > ref:
        try:
            candidate = date(ref.year - 1, month, day)
        except ValueError:
            return None
    return candidate


def _resolve_vn_date_range(
    d1: int,
    m1: int,
    y1_str: str | None,
    d2: int,
    m2: int,
    y2_str: str | None,
    ref: date,
) -> tuple[str | None, str | None]:
    if not (1 <= m1 <= 12 and 1 <= d1 <= 31 and 1 <= m2 <= 12 and 1 <= d2 <= 31):
        return None, None
    try:
        if y1_str and y2_str:
            start = date(int(y1_str), m1, d1)
            end = date(int(y2_str), m2, d2)
        elif y2_str:
            y2 = int(y2_str)
            y1 = y2 - 1 if m1 > m2 else y2
            start = date(y1, m1, d1)
            end = date(y2, m2, d2)
        elif y1_str:
            y1 = int(y1_str)
            y2 = y1 + 1 if m1 > m2 else y1
            start = date(y1, m1, d1)
            end = date(y2, m2, d2)
        else:
            start = _resolve_single_vn_date(d1, m1, None, ref)
            if start is None:
                return None, None
            y2 = start.year + 1 if m1 > m2 else start.year
            end = date(y2, m2, d2)
    except ValueError:
        return None, None
    if start > end:
        return None, None
    return start.isoformat(), end.isoformat()


def _resolve_month_range(
    m1: int,
    y1_str: str | None,
    m2: int,
    y2_str: str | None,
    ref: date,
) -> tuple[str | None, str | None]:
    if not (1 <= m1 <= 12 and 1 <= m2 <= 12):
        return None, None
    if y1_str and y2_str:
        y1, y2 = int(y1_str), int(y2_str)
    elif y2_str:
        y2 = int(y2_str)
        y1 = y2 - 1 if m1 > m2 else y2
    elif y1_str:
        y1 = int(y1_str)
        y2 = y1 + 1 if m1 > m2 else y1
    else:
        y1 = ref.year - 1 if m1 > ref.month else ref.year
        y2 = y1 + 1 if m1 > m2 else y1
    start_iso = f"{y1}-{m1:02d}-01"
    end_iso = _month_bounds(y2, m2)[1]
    return _validate_iso_range(start_iso, end_iso)


def _rewrite_en_months(question: str) -> str:
    """Rewrite English months and dates as 'tháng N' or d/m so one set of patterns handles both languages."""

    def _day_month(m: re.Match[str], day: str, name: str) -> str:
        if name.lower() == "may" and name != "May":
            return m.group(0)
        year = f"/{m.group(3)}" if m.group(3) else ""
        return f"{day}/{_EN_MONTH_NUMBERS[name.lower()]}{year}"

    text = _EN_MONTH_DAY_RE.sub(lambda m: _day_month(m, m.group(2), m.group(1)), question)
    text = _EN_DAY_MONTH_RE.sub(lambda m: _day_month(m, m.group(1), m.group(2)), text)

    def _abbr(m: re.Match[str]) -> str:
        prep, dash, name, year, joiner = m.groups()
        if not (prep or dash or year) and joiner is None:
            return m.group(0)
        lead = f"{prep} " if prep else (dash or "")
        return f"{lead}tháng {_EN_MONTH_ABBRS[name.lower()]}" + (f"/{year}" if year else "") + (joiner or "")

    text = _EN_MONTH_ABBR_RE.sub(_abbr, text)

    def _full(m: re.Match[str]) -> str:
        word, year = m.group(1), m.group(2)
        # Restrict 'may' so unaccented Vietnamese 'mấy' never collides.
        if word.lower() == "may" and not year:
            before, after = text[: m.start()], text[m.end() :]
            if not re.search(
                r"\b(?:in|for|of|during|since|from|to|until|through)\s+$", before, re.IGNORECASE
            ):
                if word != "May":
                    return m.group(0)
                if not re.search(r"\w", before) and (
                    _EN_MAY_MODAL_FOLLOW_RE.match(after)
                    or detect_response_locale(question, "vi") != "en"
                ):
                    return m.group(0)
        return f"tháng {_EN_MONTH_NAMES[word.lower()]}" + (f"/{year}" if year else "")

    return _EN_MONTH_TOKEN_RE.sub(_full, text)


def _rewrite_time_text(question: str) -> str:
    """Normalise the question and bring common time spellings to the forms the resolvers know."""
    text = _prepare_question(_rewrite_en_months(question))

    def _fraction(m: re.Match[str]) -> str:
        num, den = int(m.group(1)), int(m.group(2))
        if num > den or _DATE_LEAD_RE.search(text[: m.start()]):
            return m.group(0)
        return " " if den <= 4 else f" {_VAGUE_TIME_MARK} "

    text = _FRACTION_RE.sub(_fraction, text)
    is_comparison = bool(_COMPARE_RE.search(text))
    if not is_comparison:
        text = _BETWEEN_RE.sub(r"\1 đến ", text)

    def _short_months(m: re.Match[str]) -> str:
        first, joiner, second = int(m.group(1)), m.group(2), int(m.group(3))
        is_list = joiner in ("và", "va", "and", ",")
        if second > 12 or (is_list and (is_comparison or second != first + 1)):
            return m.group(0)
        return f"tháng {first} đến tháng {second}"

    for pattern, replacement in _TIME_REWRITES:
        text = pattern.sub(replacement, text)
    text = _SHORT_MONTH_RANGE_RE.sub(_short_months, text)

    def _rolling(m: re.Match[str]) -> str:
        count, is_week = m.group(1), m.group(2) in ("tuần", "tuan")
        if is_week and count and count.isdigit() and len(count) <= 3:
            return f"{int(count) * 7} ngày qua"
        return m.group(0) if count else ("7 ngày qua" if is_week else "30 ngày qua")

    return _ROLLING_UNIT_RE.sub(_rolling, text)


def _has_vn_weekday_match(text: str, pattern: re.Pattern[str]) -> bool:
    """Match VN weekday patterns while ignoring bare 'thu' used as revenue/collection nouns."""
    has_vi_diacritics = bool(_VI_DIACRITIC_RE.search(text))
    for match in pattern.finditer(text):
        matched = match.group(0)
        prev_words = _TOKEN_RE.findall(text[max(0, match.start() - 24) : match.start()])[-1:]
        next_words = _TOKEN_RE.findall(text[match.end() : match.end() + 24])[:2]
        # Ordinals: "lần thứ hai", "đơn thứ 2", "bị thu hai lần", "khach thu 5"
        if prev_words and prev_words[0] in _ORDINAL_NEIGHBOUR_WORDS:
            continue
        if next_words and next_words[0] in ("lần", "lan"):
            continue
        if not matched.startswith("thu"):
            return True
        if has_vi_diacritics:
            continue
        prev_tokens = _TOKEN_RE.findall(text[: match.start()])
        prev_word = prev_tokens[-1] if prev_tokens else ""
        if prev_word not in _BARE_THU_NON_WEEKDAY_PREV:
            return True
    return False


def _has_unsupported_time_modifier(question: str, prepared: str) -> bool:
    """Detect weekday, shifted, future, numbered-week, or other time cues that cannot map to exact dates."""
    q_norm = unicodedata.normalize("NFC", question or "").lower()
    if (
        _has_vn_weekday_match(q_norm, _VN_WEEKDAY_RE)
        or _WEEKDAY_RANGE_RE.search(q_norm)
        or _has_vn_weekday_match(q_norm, _VN_WEEKDAY_RANGE_RE)
        or _EN_WEEKDAY_RANGE_RE.search(q_norm)
        or _WEEKDAY_REL_TOKEN_RE.search(q_norm)
        or _EN_WEEKDAY_FULL_RE.search(q_norm)
        or _EN_WEEKDAY_ABBR_RE.search(q_norm)
        or _UNSUPPORTED_REL_TIME_RE.search(q_norm)
        or _UNSUPPORTED_REL_TIME_RE.search(prepared)
    ):
        return True
    if _WEEKDAY_SINGLE_TOKEN_RE.search(q_norm):
        if _has_any_phrase(_tokenize(q_norm), _WEEKDAY_SINGLE_CUE_PHRASES):
            return True
    return False


def _overlaps(span: tuple[int, int], claimed: list[tuple[int, int]]) -> bool:
    s, e = span
    return any(s < ce and e > cs for cs, ce in claimed)


def _scan_single_time_candidates(
    prepared: str,
    ref: date,
) -> tuple[list[tuple[str, str]], bool, bool, str]:
    """Scan non-overlapping single-period mentions.

    Returns (candidates, invalid_attempt, has_extra_unresolved, text with each mention replaced by a mark).
    """
    candidates: list[tuple[str, str]] = []
    claimed: list[tuple[int, int]] = []
    invalid_attempt = False
    has_unresolved = False

    def _claim(span: tuple[int, int]) -> bool:
        if _overlaps(span, claimed):
            return False
        claimed.append(span)
        return True

    # 1. N ngày qua / N ngày gần đây / last N days (inclusive ending on ref)
    for m in _LAST_N_DAYS_RE.finditer(prepared):
        if not _claim(m.span()):
            continue
        n = int(m.group(1) or m.group(2))
        if 1 <= n <= 3660:
            start_d = ref - timedelta(days=n - 1)
            candidates.append((start_d.isoformat(), ref.isoformat()))
        else:
            has_unresolved = True

    # 2. ISO single date (YYYY-MM-DD)
    for m in _ISO_DATE_RE.finditer(prepared):
        if not _claim(m.span()):
            continue
        iso = m.group(1)
        p_from, p_to = _validate_iso_range(iso, iso)
        if p_from and p_to:
            candidates.append((p_from, p_to))
        else:
            invalid_attempt = True

    # 3. VN single date (dd/mm, dd/mm/yyyy, ngày dd/mm)
    for m in _VN_SINGLE_DATE_RE.finditer(prepared):
        if not _claim(m.span()):
            continue
        resolved = _resolve_single_vn_date(
            int(m.group(1)), int(m.group(2)), m.group(3), ref
        )
        if resolved is not None:
            iso = resolved.isoformat()
            candidates.append((iso, iso))
        else:
            invalid_attempt = True

    # 4. Relative quarter (quý này/trước, this/last quarter)
    for m in _REL_QUARTER_RE.finditer(prepared):
        if not _claim(m.span()):
            continue
        mod = (m.group(1) or m.group(2) or "").lower()
        cur_q = (ref.month - 1) // 3 + 1
        if mod in ("trước", "truoc", "last"):
            year, q = (ref.year - 1, 4) if cur_q == 1 else (ref.year, cur_q - 1)
        else:
            year, q = ref.year, cur_q
        candidates.append(_quarter_bounds(year, q))

    # 5. Explicit quarter (quý 1..4, Q1..Q4) & invalid quarter attempt (quý 5, Q6)
    for m in _QUARTER_RE.finditer(prepared):
        if not _claim(m.span()):
            continue
        quarter = int(m.group(1) or m.group(3))
        year_str = m.group(2) or m.group(4)
        start_month = (quarter - 1) * 3 + 1
        if year_str:
            year = int(year_str)
        else:
            year = ref.year - 1 if start_month > ref.month else ref.year
        candidates.append(_quarter_bounds(year, quarter))

    for m in _QUARTER_INVALID_RE.finditer(prepared):
        if _claim(m.span()):
            invalid_attempt = True

    # 6. Relative month (tháng này/trước, this/last month)
    for m in _REL_MONTH_RE.finditer(prepared):
        if not _claim(m.span()):
            continue
        mod = (m.group(1) or m.group(2) or "").lower()
        if mod in ("trước", "truoc", "last"):
            year, month = (ref.year - 1, 12) if ref.month == 1 else (ref.year, ref.month - 1)
        else:
            year, month = ref.year, ref.month
        candidates.append(_month_bounds(year, month))

    # 7. Explicit month (tháng 1..12, thang 1..12, month 1..12, expanded t11)
    for m in _PREPARED_MONTH_RE.finditer(prepared):
        if not _claim(m.span()):
            continue
        month = int(m.group(1))
        year_str = m.group(2)
        if 1 <= month <= 12:
            year = (
                int(year_str)
                if year_str
                else (ref.year - 1 if month > ref.month else ref.year)
            )
            candidates.append(_month_bounds(year, month))
        else:
            invalid_attempt = True

    # 8. Relative week (tuần này/trước, this/last week)
    for m in _REL_WEEK_RE.finditer(prepared):
        if not _claim(m.span()):
            continue
        mod = (m.group(1) or m.group(2) or "").lower()
        if mod in ("trước", "truoc", "last"):
            monday = ref - timedelta(days=ref.weekday() + 7)
        else:
            monday = ref - timedelta(days=ref.weekday())
        sunday = monday + timedelta(days=6)
        candidates.append((monday.isoformat(), sunday.isoformat()))

    # 9. Relative day (hôm kia, hôm qua, hôm nay, yesterday, today)
    for m in _REL_DAY_RE.finditer(prepared):
        if not _claim(m.span()):
            continue
        phrase = _strip_diacritics(m.group(1))
        if "kia" in phrase or "before yesterday" in phrase:
            d = ref - timedelta(days=2)
        elif "qua" in phrase or "yesterday" in phrase:
            d = ref - timedelta(days=1)
        else:
            d = ref
        iso = d.isoformat()
        candidates.append((iso, iso))

    # 10. Year (năm nay, this year, năm 2026, year 2026, in 2026)
    for m in _YEAR_RE.finditer(prepared):
        if not _claim(m.span()):
            continue
        year_str = m.group(3)
        year = int(year_str) if year_str else ref.year
        candidates.append((f"{year}-01-01", f"{year}-12-31"))

    remainder = prepared
    for start, end in sorted(claimed, reverse=True):
        remainder = f"{remainder[:start]} {_PERIOD_MARK} {remainder[end:]}"
    return candidates, invalid_attempt, has_unresolved, remainder


def _has_leftover_time(remainder: str) -> bool:
    return bool(_LEFTOVER_TIME_RE.search(_NEUTRAL_TIME_RE.sub(" ", remainder)))


def _analyze_time_in_text(
    question: str,
    *,
    as_of_date: str | None = None,
) -> _TimeAnalysis:
    """Single source of truth for time-mention detection, period resolution, and invalid/unresolved checks."""
    return _analyze_time_cached((question or "")[:_MAX_QUESTION_CHARS], _parse_as_of_date(as_of_date))


@lru_cache(maxsize=256)
def _analyze_time_cached(raw: str, ref: date) -> _TimeAnalysis:
    """Resolve a period only when the whole time wording is understood; anything left over is unresolved."""
    unresolved = _TimeAnalysis(names_time=True)
    invalid = _TimeAnalysis(names_time=True, invalid_attempt=True)
    text = _rewrite_time_text(raw)

    periods: list[tuple[str, str]] = []
    remainder = text
    for kind, pattern in (
        ("iso_range", _ISO_RANGE_RE),
        ("vn_range", _VN_RANGE_RE),
        ("month_range", _MONTH_RANGE_RE),
    ):
        m = pattern.search(text)
        if not m:
            continue
        g = m.groups()
        if kind == "iso_range":
            p_from, p_to = _validate_iso_range(g[0], g[1])
        elif kind == "vn_range":
            p_from, p_to = _resolve_vn_date_range(int(g[0]), int(g[1]), g[2], int(g[3]), int(g[4]), g[5], ref)
        else:
            p_from, p_to = _resolve_month_range(int(g[0]), g[1], int(g[2]), g[3], ref)
        if not (p_from and p_to):
            return invalid
        periods.append((p_from, p_to))
        remainder = f"{text[: m.start()]} {_PERIOD_MARK} {text[m.end() :]}"
        break

    if _has_unsupported_time_modifier(remainder, remainder):
        return unresolved
    singles, invalid_attempt, has_unresolved, remainder = _scan_single_time_candidates(remainder, ref)
    if invalid_attempt:
        return invalid
    periods.extend(singles)
    if has_unresolved or len(periods) > 1:
        return unresolved
    if not periods:
        return unresolved if _has_leftover_time(remainder) else _TimeAnalysis()

    p_from, p_to = periods[0]
    m_open = _OPEN_RANGE_RE.search(remainder)
    # "revenue from November" means that month; "from 15/11" means since that day.
    if m_open and not (m_open.group(1) and not m_open.group(2) and p_from != p_to):
        p_to = ref.isoformat()
        if p_from > p_to:
            return unresolved
        remainder = f"{remainder[: m_open.start()]} {remainder[m_open.end() :]}"
    if _BOUND_CONNECTOR_RE.search(remainder) or _has_leftover_time(remainder):
        return unresolved
    return _TimeAnalysis(p_from, p_to, names_time=True)


def _names_a_time(question: str, *, as_of_date: str | None = None) -> bool:
    """Single helper answering 'does this question name a time?'."""
    return _analyze_time_in_text(question, as_of_date=as_of_date).names_time


def _has_unresolved_time_range(question: str, *, as_of_date: str | None = None) -> bool:
    """Return True when the question names a time that cannot be resolved to one exact range."""
    analysis = _analyze_time_in_text(question, as_of_date=as_of_date)
    return (
        analysis.names_time
        and not analysis.invalid_attempt
        and (analysis.period_from is None or analysis.period_to is None)
    )


def _has_period_attempt(query: AssistantQueryContext) -> bool:
    if query.target_context and (
        query.target_context.period_from or query.target_context.period_to
    ):
        return True
    analysis = _analyze_time_in_text(
        query.question, as_of_date=_resolve_as_of_date(query)
    )
    return (
        analysis.period_from is not None and analysis.period_to is not None
    ) or analysis.invalid_attempt


def _extract_period_from_text(
    question: str,
    *,
    as_of_date: str | None = None,
) -> tuple[str | None, str | None]:
    analysis = _analyze_time_in_text(question, as_of_date=as_of_date)
    return analysis.period_from, analysis.period_to


def _extract_period(
    query: AssistantQueryContext,
    *,
    as_of_date: str | None = None,
) -> tuple[str | None, str | None]:
    if query.target_context and query.target_context.period_from and query.target_context.period_to:
        return _validate_iso_range(
            query.target_context.period_from,
            query.target_context.period_to,
        )
    resolved_as_of = as_of_date or _resolve_as_of_date(query)
    return _extract_period_from_text(query.question, as_of_date=resolved_as_of)


def _is_thanks_only(q_tokens: tuple[str, ...]) -> bool:
    """Return True when the message is solely thanks (plus optional polite filler) with no follow-up request."""
    if not q_tokens:
        return False
    filler_pairs = tuple((ft, _strip_diacritics(ft)) for ft in _THANKS_FILLER_TOKENS)
    for phrase in _THANKS_PHRASES:
        p_tokens = _tokenize(phrase)
        n = len(p_tokens)
        if n == 0 or n > len(q_tokens):
            continue
        p_pairs = tuple((pt, _strip_diacritics(pt)) for pt in p_tokens)
        for start in range(len(q_tokens) - n + 1):
            if all(
                _token_matches(q_tokens[start + off], pt, ps)
                for off, (pt, ps) in enumerate(p_pairs)
            ):
                remaining = q_tokens[:start] + q_tokens[start + n :]
                if all(
                    any(_token_matches(r_tok, ft, fs) for ft, fs in filler_pairs)
                    for r_tok in remaining
                ):
                    return True
    return False


def _has_strong_order_cue(question: str) -> bool:
    """Demonstratives and pronouns that can only mean the open order; they beat time and count wording."""
    q_tokens = _tokenize(_prepare_question(question))
    if _has_any_phrase(q_tokens, _STRONG_ORDER_PHRASES):
        return True
    # "doanh thu của shop, nó tăng không" and "more about revenue" are about the shop
    return not _has_any_phrase(q_tokens, _SHOP_TOPIC_PHRASES) and _has_order_pronoun(question, q_tokens)


def _has_weak_order_cue(question: str, q_tokens: tuple[str, ...], *, names_time: bool) -> bool:
    """Short follow-ups that mean the open order unless a real count, plural or shop metric is named."""
    if _has_any_phrase(q_tokens, _SHOP_TOPIC_PHRASES):
        return False
    if _has_any_phrase(q_tokens, _WEAK_ORDER_PHRASES):
        return True
    if names_time:
        # "đơn chưa khớp tháng này" lists orders; "đơn về hôm nay chưa" asks about this one
        return _is_yes_no_question(q_tokens) and _has_singular_order_predicate(q_tokens)
    return _has_singular_order_predicate(q_tokens) or _has_any_phrase(
        q_tokens, ("tiền đơn", "tổng tiền đơn", "thì sao")
    )


def _is_yes_no_question(q_tokens: tuple[str, ...]) -> bool:
    return bool(q_tokens) and q_tokens[-1] in ("chưa", "chua", "không", "khong")


def _asks_for_anomaly_list(q_tokens: tuple[str, ...], *, names_time: bool) -> bool:
    """'đơn lệch', 'đơn p1', 'anomalies' ask for the shop's list, not for the open order."""
    if any(tok.startswith(("anomal", "discrepan", "mismatches", "exceptions")) for tok in q_tokens):
        return True
    if not _has_any_phrase(q_tokens, _ANOMALY_LIST_PHRASES):
        return False
    if names_time:
        return True
    return not _is_yes_no_question(q_tokens) and not _has_any_phrase(
        q_tokens, ("sao", "gì", "bao nhiêu", "thế nào", "why")
    )


def _has_singular_order_predicate(q_tokens: tuple[str, ...]) -> bool:
    """Match singular 'đơn <predicate>' (e.g. 'đơn đã khớp chưa') while excluding plural/count forms."""
    n = len(q_tokens)
    pred_pairs = tuple((pt, _strip_diacritics(pt)) for pt in _ORDER_PREDICATE_TOKENS)
    for idx, tok in enumerate(q_tokens):
        if not _token_matches(tok, "đơn", "don"):
            continue
        if idx > 0 and q_tokens[idx - 1] in _ORDER_PLURAL_PREV_TOKENS:
            continue
        pred_idx = (
            idx + 2
            if idx + 1 < n and _token_matches(q_tokens[idx + 1], "hàng", "hang")
            else idx + 1
        )
        if pred_idx < n:
            pred_tok = q_tokens[pred_idx]
            if any(_token_matches(pred_tok, pt, ps) for pt, ps in pred_pairs):
                return True
    return False


def _has_order_pronoun(question: str, q_tokens: tuple[str, ...]) -> bool:
    """Return True when a pronoun in the question refers to the open/recent order."""
    n = len(q_tokens)
    has_vi_diacritics = bool(_VI_DIACRITIC_RE.search(question))
    is_en = detect_response_locale(question, "vi") == "en"

    for idx, tok in enumerate(q_tokens):
        prev_tok = q_tokens[idx - 1] if idx > 0 else ""
        next_tok = q_tokens[idx + 1] if idx + 1 < n else ""

        if tok == "nó":
            return True
        if tok == "no" and next_tok in _BARE_NO_VI_PREDICATE_NEXT:
            return True
        if tok == "more" and prev_tok not in _MORE_NEGATION_PREV_TOKENS:
            return True
        if (
            tok in ("this", "that")
            and prev_tok not in ("for", "like")
            and (next_tok in _THIS_THAT_VERB_NEXT or (not next_tok and prev_tok in ("", "and", "is", "about")))
        ):
            return True
        if tok == "it":
            if prev_tok in ("appreciate", "got"):
                continue
            if idx >= 2 and q_tokens[idx - 2] == "that" and prev_tok == "s":
                continue
            if next_tok in _IT_NON_ORDER_FOLLOW_TOKENS:
                continue
            return True

        if has_vi_diacritics or is_en:
            continue

        # Unaccented Vietnamese bare "no" / "do":
        # count only next to an order word or when another content word follows (excluding debt/English collocations).
        if tok == "no":
            if prev_tok in _ORDER_ADJACENT_WORDS or next_tok in _ORDER_ADJACENT_WORDS:
                return True
            if (
                next_tok
                and prev_tok not in _BARE_NO_NON_PRONOUN_PREV
                and next_tok not in _BARE_NO_NON_PRONOUN_NEXT
            ):
                return True
        if tok == "do":
            if prev_tok in _ORDER_ADJACENT_WORDS or next_tok in _ORDER_ADJACENT_WORDS:
                return True
            if idx == 0 and next_tok and next_tok not in _BARE_DO_NON_PRONOUN_NEXT:
                return True
    return False


def _is_thanks_message(question: str) -> bool:
    return _has_any_phrase(_tokenize(_prepare_question(question)), _THANKS_PHRASES)


def _asks_matched_metric(q_tokens: tuple[str, ...]) -> bool:
    return _has_any_phrase(q_tokens, _MATCHED_METRIC_PHRASES)


def _asks_in_transit_count(q_tokens: tuple[str, ...]) -> bool:
    if _has_any_phrase(q_tokens, _IN_TRANSIT_COUNT_PHRASES):
        return True
    has_transit = _has_any_phrase(q_tokens, ("đang về", "đang chờ về", "in transit"))
    has_count_cue = _has_any_phrase(
        q_tokens, ("bao nhiêu đơn", "mấy đơn", "số đơn", "how many", "count")
    )
    return has_transit and has_count_cue


def _has_which_order_phrase(q_tokens: tuple[str, ...]) -> bool:
    """Match 'đơn' or 'giao dịch' followed within 2 tokens by 'nào' (e.g. 'đơn shopee nào')."""
    n = len(q_tokens)
    for idx, tok in enumerate(q_tokens):
        end: int | None = None
        if _token_matches(tok, "đơn", "don"):
            end = idx + 1
        elif (
            _token_matches(tok, "giao", "giao")
            and idx + 1 < n
            and _token_matches(q_tokens[idx + 1], "dịch", "dich")
        ):
            end = idx + 2
        if end is not None:
            for follow in q_tokens[end : end + 2]:
                if _token_matches(follow, "nào", "nao"):
                    return True
    return False


def _has_count_or_plural_cue(q_tokens: tuple[str, ...]) -> bool:
    """Explicit shop-wide / count / plural wording that beats a weak order cue."""
    return _has_any_phrase(q_tokens, _EXPLICIT_SHOP_WIDE_PHRASES) or _has_which_order_phrase(q_tokens)


def _is_shop_wide_query(question: str, *, as_of_date: str | None = None) -> bool:
    q_tokens = _tokenize(_prepare_question(question))
    if _has_any_phrase(q_tokens, _SHOP_WIDE_QUERY_PHRASES):
        return True
    if _has_which_order_phrase(q_tokens):
        return True
    return _names_a_time(question, as_of_date=as_of_date)


def _resolve_target_order_id(query: AssistantQueryContext) -> str | None:
    if query.target_context and query.target_context.order_id:
        return query.target_context.order_id.upper()
    explicit = _ORDER_ID_RE.search(query.question)
    if explicit:
        return explicit.group(0).upper()
    if query.page_context.order_id:
        return query.page_context.order_id.upper()
    # Check most recent turn in same merchant scope only
    for turn in reversed(query.history):
        if turn.merchant_id == query.page_context.merchant_id and turn.order_id:
            return turn.order_id.upper()
    return None


_EXPLICIT_OUT_OF_SCOPE_RE = re.compile(
    r"(?:"
    r"thời\s*tiết|dự\s*báo\s*thời\s*tiết|trời\s*(?:mưa|nắng)|"
    r"hôm\s*nay\s*ăn\s*gì|tối\s*nay\s*ăn\s*gì|trưa\s*nay\s*ăn\s*gì|nấu\s*ăn|công\s*thức\s*nấu|"
    r"kể\s*chuyện\s*cười|truyện\s*cười|làm\s*thơ|viết\s*thơ|viết\s*nhạc|\bhát\s*cho|"
    r"viết\s*code|lập\s*trình|code\s*(?:python|java|javascript|c\+\+|html|css)|"
    r"bóng\s*đá|tỷ\s*số\s*trận|xem\s*phim|tử\s*vi|bói\s*toán|xổ\s*số|chứng\s*khoán|giá\s*vàng|bitcoin|crypto|"
    r"chấm\s*điểm\s*tín\s*dụng|điểm\s*tín\s*dụng|duyệt\s*vay|vay\s*tiền|vay\s*vốn|hạn\s*mức\s*vay|"
    r"weather|recipe|cook\s+|what\s+to\s+eat|tell\s+(?:me\s+)?a\s+joke|write\s+a\s+poem|"
    r"write\s+(?:python|java|javascript|code)|football|soccer|movie\s+recommend|"
    r"credit\s+score|credit\s+rating|loan\s+approval|approve\s+(?:my|a)\s+loan|personal\s+loan|bitcoin|stock\s+price"
    r")",
    re.IGNORECASE,
)

_CREDIT_OR_LOAN_OOS_RE = re.compile(
    r"(?:chấm\s*điểm\s*tín\s*dụng|điểm\s*tín\s*dụng|duyệt\s*vay|vay\s*tiền|vay\s*vốn|hạn\s*mức\s*vay|"
    r"credit\s+score|credit\s+rating|loan\s+approval|approve\s+(?:my|a)\s+loan|personal\s+loan)",
    re.IGNORECASE,
)

_DOSANA_DOMAIN_SIGNALS: tuple[str, ...] = (
    "dosana",
    "nhập dữ liệu",
    "thu trung bình",
    "báo cáo",
    "sản phẩm",
    "lãi lỗ",
    "ngân hàng",
    "report",
    "my business",
    "my cash",
    "đối soát",
    "doanh thu",
    "dòng tiền",
    "đơn hàng",
    "đơn lệch",
    "đơn này",
    "mã đơn",
    "giao dịch",
    "sai lệch",
    "bất thường",
    "ngoại lệ",
    "hồ sơ",
    "phê duyệt",
    "duyệt",
    "bản nháp",
    "khiếu nại",
    "hoàn tiền",
    "bút toán",
    "sổ sách",
    "kế toán",
    "chứng từ",
    "quyết toán",
    "tiền về",
    "đang về",
    "quá hạn",
    "phí cổng",
    "phí sàn",
    "phí thẻ",
    "phí thanh toán",
    "biểu phí",
    "kênh thu",
    "kênh thanh toán",
    "vpbank",
    "merchantqr",
    "ecompay",
    "smartpos",
    "softpos",
    "shopee",
    "tiktok",
    "lazada",
    "grab",
    "sfood",
    "cod",
    "pos",
    "mch-",
    "sc-1",
    "sc-2",
    "sc-3",
    "sc-4",
    "sc-5",
    "sc-6",
    "sc-7",
    "sc-8",
    "csv",
    "kiểm toán",
    "audit",
    "consent",
    "đồng ý",
    "chia sẻ dữ liệu",
    "danh mục",
    "cửa hàng",
    "reconcil",
    "revenue",
    "cashflow",
    "discrepan",
    "anomal",
    "mismatch",
    "exception",
    "payout",
    "settlement",
    "refund",
    "chargeback",
    "claim",
    "journal",
    "approval",
    "merchant",
    "portfolio",
    "order",
    "evidence",
    "in_transit",
    "in-transit",
    "overdue",
    "exposure",
    "gmv",
    "cs1",
    "cs2",
    "cs3",
    "cs4",
    "cs5",
)

_RM_PORTFOLIO_SIGNALS: tuple[str, ...] = (
    "danh mục",
    "cửa hàng",
    "dòng tiền",
    "tổng quan",
    "doanh thu",
    "rủi ro",
    "sai lệch",
    "bất thường",
    "phân công",
    "sc-7",
    "mch-",
    "cs1",
    "cs2",
    "cs3",
    "cs4",
    "cs5",
    "portfolio",
    "cashflow",
    "merchant",
    "overview",
    "revenue",
    "summary",
    "assigned",
    "discrepan",
    "health",
    "aggregate",
)

def _is_explicitly_out_of_scope(question: str) -> bool:
    text = (question or "").strip()
    if not text:
        return True
    if _CREDIT_OR_LOAN_OOS_RE.search(text):
        return True
    if _ORDER_ID_RE.search(text):
        return False
    return bool(_EXPLICIT_OUT_OF_SCOPE_RE.search(text))


def _has_dosana_domain_signal(query: AssistantQueryContext) -> bool:
    text = (query.question or "").strip()
    if _ORDER_ID_RE.search(text):
        return True
    q = text.lower()
    if any(sig in q for sig in _DOSANA_DOMAIN_SIGNALS):
        return True
    if any(code.lower() in q for code in _KNOWN_ROOT_CAUSE_CODES):
        return True
    return False


# Genuine shop questions the assistant cannot answer yet: ask again instead of declining them.
_CLARIFY_TOPIC_PHRASES: tuple[str, ...] = (
    "lợi nhuận",
    "bán chạy",
    "mặt hàng",
    "tồn kho",
    "hóa đơn",
    "thuế",
    "chuyển khoản",
    "quẹt thẻ",
    "mã qr",
    "thẻ bị",
    "bị trừ",
    "bị thu",
    "trả hàng",
    "phí ship",
    "đơn thứ",
    "chưa về",
    "tình hình",
    "vấn đề",
    "cần làm",
    "còn bao nhiêu",
    "tổng cộng",
    "đáng lo",
    "lỗi do",
    "hỗ trợ",
    "liên hệ",
    "mật khẩu",
    "tài khoản",
    "ứng dụng",
    "sao kê",
    "xuất file",
    "xuất excel",
    "my attention",
    "check first",
    "who should i contact",
    "how am i doing",
    "is this",
    "fix this",
    "use this app",
)


def _clarify_or_out_of_scope(
    query: AssistantQueryContext, q_tokens: tuple[str, ...], *, as_of_date: str
) -> str:
    """Ask again when the question is too short to judge or touches money, orders or a period; else decline."""
    if (
        len(q_tokens) <= 2
        or _has_dosana_domain_signal(query)
        or _has_any_phrase(q_tokens, _ORDER_TOPIC_PHRASES)
        or _has_any_phrase(q_tokens, _SHOP_TOPIC_PHRASES)
        or _has_any_phrase(q_tokens, _CLARIFY_TOPIC_PHRASES)
        or _names_a_time(query.question, as_of_date=as_of_date)
    ):
        return "clarify"
    return "out_of_scope"


def _classify_intent(query: AssistantQueryContext) -> str:
    q = query.question.lower()
    prepared_q = _prepare_question(query.question)
    q_tokens = _tokenize(prepared_q)
    if not q_tokens:
        return "clarify"
    as_of_date = _resolve_as_of_date(query)

    # Pure thanks always returns greeting (thanks reply), even when an order is open
    if _is_thanks_only(q_tokens):
        return "greeting"

    if query.actor_role == "rm_vpbank" and (
        _ORDER_ID_RE.search(query.question) or (query.target_context and query.target_context.order_id)
    ):
        return "rm_portfolio"

    if not query.explicit_reinvestigate and _is_explicitly_out_of_scope(query.question):
        return "out_of_scope"

    if query.actor_role == "rm_vpbank":
        if any(
            kw in q
            for kw in (
                "vpbank",
                "biểu phí",
                "kênh này phù hợp",
                "chấm kênh",
                "sc-5",
                "ecompay",
                "merchantqr",
                "fee schedule",
                "channel recommendation",
                "channel advisory",
            )
        ) or _has_any_phrase(q_tokens, _VPBANK_ADVISORY_PHRASES):
            return "vpbank_advisory"
        if any(
            kw in q
            for kw in (
                "tắt chia sẻ",
                "đồng ý",
                "consent",
                "rm sẽ xem được",
                "sc-6",
                "disable sharing",
                "revoke sharing",
                "what can rm see",
            )
        ) or _has_any_phrase(q_tokens, _CONSENT_GUIDE_PHRASES):
            return "consent_guide"
        if (
            q_tokens == ("help",)
            or _has_any_phrase(q_tokens, _GREETING_PHRASES)
            or _is_standalone_greeting(q_tokens)
        ):
            return "greeting"
        if (
            any(sig in q for sig in _RM_PORTFOLIO_SIGNALS)
            or _has_any_phrase(q_tokens, _RM_PORTFOLIO_SIGNALS)
            or _clarify_or_out_of_scope(query, q_tokens, as_of_date=as_of_date) == "clarify"
        ):
            return "rm_portfolio"
        return "out_of_scope"

    # High-priority workflow/policy intents (both first-pass and accent-aware normalized)
    if (
        query.explicit_reinvestigate
        or any(
            kw in q
            for kw in (
                "kiểm tra lại",
                "điều tra lại",
                "tính lại",
                "nghi ngờ",
                "ghép nhầm",
                "đã hoàn rồi",
                "chắc đã chọn đúng tuyến",
                "kiểm tra giúp",
                "reinvestigate",
                "re-investigate",
                "double check",
                "recheck",
                "re-check",
                "verify again",
                "recompute",
                "wrong card rail",
                "system 2",
            )
        )
        or _has_any_phrase(q_tokens, _REINVESTIGATE_PHRASES)
    ):
        return "reinvestigate"

    if (
        any(
            kw in q
            for kw in (
                "bao nhiêu hồ sơ",
                "hồ sơ mới",
                "đã giải quyết",
                "đã đóng",
                "còn mở",
                "how many cases",
                "new cases",
                "resolved cases",
                "closed cases",
                "open cases",
                "case stats",
                "case lifecycle",
            )
        )
        or _has_any_phrase(q_tokens, _CASE_STATS_PHRASES)
    ):
        return "case_stats"

    if (
        any(
            kw in q
            for kw in (
                "soạn nháp",
                "điền nháp",
                "bản nháp",
                "nháp hoàn",
                "nháp khiếu nại",
                "nháp bút toán",
                "prefill draft",
                "prepare draft",
                "advisory draft",
                "draft for order",
                "prepare an advisory",
                "refund draft",
                "claim draft",
                "journal draft",
                "draft a ",
                "create draft",
            )
        )
        or _has_any_phrase(q_tokens, _PREFILL_DRAFT_PHRASES)
    ):
        return "prefill_draft"

    if (
        any(
            kw in q
            for kw in (
                "vpbank",
                "biểu phí",
                "kênh này phù hợp",
                "chấm kênh",
                "sc-5",
                "ecompay",
                "merchantqr",
                "fee schedule",
                "channel recommendation",
                "channel advisory",
            )
        )
        or _has_any_phrase(q_tokens, _VPBANK_ADVISORY_PHRASES)
    ):
        return "vpbank_advisory"

    if (
        any(
            kw in q
            for kw in (
                "tắt chia sẻ",
                "đồng ý",
                "consent",
                "rm sẽ xem được",
                "sc-6",
                "disable sharing",
                "revoke sharing",
                "what can rm see",
            )
        )
        or _has_any_phrase(q_tokens, _CONSENT_GUIDE_PHRASES)
    ):
        return "consent_guide"

    asks_period_overview = (
        any(
            kw in q
            for kw in (
                "tổng quan",
                "doanh thu",
                "đang về",
                "bên nào đang giữ",
                "overview",
                "revenue",
                "in transit",
                "in-transit",
            )
        )
        or _has_any_phrase(q_tokens, _PERIOD_OVERVIEW_GUARD_PHRASES)
    )
    is_anomaly_query = (
        any(
            kw in q
            for kw in (
                "bất thường",
                "rủi ro cao",
                "đơn lệch",
                "giao dịch lệch",
                "sai lệch",
                "ngoại lệ",
                "đơn p1",
                "đơn p2",
                "đơn p3",
                "ưu tiên p1",
                "anomal",
                "high risk",
                "high-risk",
                "discrepan",
                "exception",
                "mismatch",
                "p1 orders",
                "p2 orders",
                "p3 orders",
            )
        )
        or _has_any_phrase(_tokenize(q), _EN_EXTRA_ANOMALY_PHRASES)
        or _has_any_phrase(q_tokens, _ANOMALY_QUERY_PHRASES)
    )
    is_approval_query = (
        any(
            kw in q
            for kw in (
                "cấp duyệt",
                "hai người",
                "2 người",
                "hàng chờ duyệt",
                "phê duyệt",
                "approval level",
                "two approvers",
                "approval queue",
                "approval status",
            )
        )
        or _has_any_phrase(q_tokens, _APPROVAL_STATUS_PHRASES)
    )
    is_period_metrics = (
        any(
            kw in q
            for kw in (
                "quá hạn",
                "tổng quan",
                "doanh thu",
                "kỳ này",
                "tháng này",
                "bên nào đang giữ",
                "overdue",
                "overview",
                "revenue",
                "this period",
                "this month",
                "summary",
            )
        )
        or _has_any_phrase(q_tokens, _PERIOD_METRICS_PHRASES)
        or _matches_money_where(q_tokens)
        or bool(_PREPARED_MONTH_NUM_RE.search(prepared_q))
    )
    is_order_explain_kw = (
        any(
            kw in q
            for kw in (
                "đơn này",
                "vì sao",
                "tại sao",
                "thiếu tiền",
                "hoàn",
                "phí",
                "this order",
                "why",
                "explain",
                "shortfall",
                "missing money",
                "refund",
                "fee",
            )
        )
        or _has_any_phrase(q_tokens, _ORDER_EXPLAIN_PHRASES)
    )
    is_greeting = (
        q_tokens == ("help",)
        or _has_any_phrase(q_tokens, _GREETING_PHRASES)
        or _is_standalone_greeting(q_tokens)
    )

    has_explicit_order_id = bool(
        (query.target_context and query.target_context.order_id)
        or _ORDER_ID_RE.search(query.question)
    )
    has_open_order = _resolve_target_order_id(query) is not None

    # Rule 1a: explicit order id in question or target_context -> that order
    if has_explicit_order_id:
        if is_approval_query and not is_anomaly_query:
            return "approval_status"
        return "order_explain"

    # When an order is open (page_context or history): strong cue -> count/plural -> weak cue -> shop metric or time
    if has_open_order:
        names_time = _names_a_time(query.question, as_of_date=as_of_date)
        has_strong_cue = _has_strong_order_cue(query.question)
        if not has_strong_cue and _asks_for_anomaly_list(q_tokens, names_time=names_time):
            return "anomaly_query"
        has_weak_cue = _has_weak_order_cue(query.question, q_tokens, names_time=names_time)
        if (
            is_greeting
            and not is_anomaly_query
            and not is_period_metrics
            and not is_order_explain_kw
            and not has_strong_cue
            and not has_weak_cue
        ):
            return "greeting"

        # Rule 1b: "đơn này", "nó", "this order" always mean the open order
        if has_strong_cue:
            if is_approval_query and not is_anomaly_query:
                return "approval_status"
            return "order_explain"

        # Rule 1c: count/plural wording, or a time without an order cue -> shop-wide
        if _has_count_or_plural_cue(q_tokens) or (names_time and not has_weak_cue):
            if is_anomaly_query and not asks_period_overview:
                return "anomaly_query"
            if is_approval_query and not is_anomaly_query:
                return "approval_status"
            if is_period_metrics:
                return "period_metrics"
            if is_anomaly_query:
                return "anomaly_query"
            if names_time and _has_any_phrase(q_tokens, ("đơn", "đơn hàng", "orders")):
                return "period_metrics"

        if has_weak_cue:
            if is_approval_query and not is_anomaly_query:
                return "approval_status"
            return "order_explain"

        # Rule 1d: otherwise shop-wide phrases stay shop-wide; non-shop-wide follow-ups explain the order
        if is_approval_query and not is_anomaly_query:
            return "approval_status"
        if is_order_explain_kw:
            return "order_explain"
        if is_anomaly_query or is_period_metrics:
            if _is_shop_wide_query(query.question, as_of_date=as_of_date):
                if is_anomaly_query and not asks_period_overview:
                    return "anomaly_query"
                if is_period_metrics:
                    return "period_metrics"
                return "anomaly_query"
            return "order_explain"
        if _has_any_phrase(q_tokens, _ORDER_TOPIC_PHRASES) and not _has_any_phrase(
            q_tokens, _SHOP_TOPIC_PHRASES
        ):
            return "order_explain"
        return _clarify_or_out_of_scope(query, q_tokens, as_of_date=as_of_date)

    # No open order: standard shop-wide / general classification
    has_explicit_single_order = _has_any_phrase(q_tokens, _SINGLE_ORDER_PHRASES)
    if not has_explicit_single_order and not asks_period_overview and is_anomaly_query:
        return "anomaly_query"
    if is_approval_query:
        return "approval_status"
    if _has_any_phrase(q_tokens, _IDENTITY_GREETING_PHRASES):
        return "greeting"
    if not has_explicit_single_order and is_period_metrics:
        return "period_metrics"
    if is_order_explain_kw:
        return "order_explain"
    if is_greeting:
        return "greeting"
    return _clarify_or_out_of_scope(query, q_tokens, as_of_date=as_of_date)


def _detect_draft_type(question: str, exposure_vnd: int, changes_books: bool) -> DraftType:
    q = question.lower()
    if "hoàn" in q or "refund" in q:
        return "refund"
    if "bút toán" in q or "sổ" in q or "journal" in q:
        return "journal"
    if "khiếu nại" in q or "claim" in q:
        return "claim"
    q_tokens = _tokenize(_prepare_question(question))
    if _has_any_phrase(q_tokens, _DRAFT_REFUND_PHRASES):
        return "refund"
    if _has_any_phrase(q_tokens, _DRAFT_JOURNAL_PHRASES):
        return "journal"
    if _has_any_phrase(q_tokens, _DRAFT_CLAIM_PHRASES):
        return "claim"
    if exposure_vnd < 0:
        return "refund"
    if changes_books:
        return "journal"
    return "claim"


class AssistantService:
    """V2 Contextual AI Assistant with safe UI actions, RBAC/Consent scope checks & Agent Harness."""

    def __init__(
        self,
        *,
        harness: FastSlowHarness,
        tool_gateway: ToolGatewayPort,
        investigation_runtime: InvestigationRuntimePort,
        order_advisor: OrderAdvisorService,
        vpbank_advisor: VpbankAdvisorService,
        knowledge_retriever: KnowledgeRetrieverPort,
        sandbox_runner: SandboxRunnerPort | None = None,
        faq_matcher: FaqMatcher | None = None,
    ) -> None:
        self._harness = harness
        self._tools = tool_gateway
        self._investigator = investigation_runtime
        self._order_advisor = order_advisor
        self._vpbank_advisor = vpbank_advisor
        self._rag = knowledge_retriever
        self._sandbox = sandbox_runner
        self._faq_matcher = faq_matcher or FaqMatcher()
        self._investigations: OrderedDict[str, tuple[str, InvestigationReport]] = OrderedDict()
        self._thread_merchants: OrderedDict[str, str] = OrderedDict()
        self._max_cached_threads = 512

    def _record_thread_merchant(self, thread_id: str, merchant_id: str) -> None:
        self._thread_merchants[thread_id] = merchant_id
        self._thread_merchants.move_to_end(thread_id)
        while len(self._thread_merchants) > self._max_cached_threads:
            self._thread_merchants.popitem(last=False)

    def _record_investigation(self, investigation_id: str, merchant_id: str, report: InvestigationReport) -> None:
        self._investigations[investigation_id] = (merchant_id, report)
        self._investigations.move_to_end(investigation_id)
        while len(self._investigations) > self._max_cached_threads:
            self._investigations.popitem(last=False)

    def get_investigation(
        self, investigation_id: str, *, merchant_id: str
    ) -> InvestigationReport | None:
        record = self._investigations.get(investigation_id)
        if record is None:
            return None
        owner_merchant_id, report = record
        if owner_merchant_id != merchant_id:
            return None
        return report

    def _finalize_answer(
        self,
        answer: str,
        *,
        locale: Locale,
        fallback_answer: str,
        allowlist: tuple[str, ...] = (),
        approval_level: int | None = None,
        fallback_used: bool = False,
    ) -> tuple[str, bool]:
        masked = mask_output_text(answer, allowlist=allowlist)
        report = validate_assistant_output([masked], approval_level=approval_level)
        if not report.passed:
            return mask_output_text(fallback_answer, allowlist=allowlist), True
        return masked, fallback_used

    def query(self, ctx: AssistantQueryContext) -> AssistantResponse:
        t0 = time.monotonic()
        merchant_id = ctx.page_context.merchant_id
        loc = detect_response_locale(ctx.question, ctx.locale)
        disclaimer = _disclaimer(loc)
        events: list[ProgressEvent] = []

        def _push(step: str, stage: str, detail: str) -> None:
            events.append(
                ProgressEvent(
                    step=step,
                    stage=stage,
                    detail=detail,
                    elapsed_ms=int((time.monotonic() - t0) * 1000),
                )
            )

        # 1. Fail-closed Consent & RBAC scope checks (V2 §4.1 & §7.1)
        if ctx.actor_role == "rm_vpbank":
            if not resolve_bank_consent(ctx.consent):
                raise ConsentRequiredError(
                    "RM requires dual consent (ai_explanation=true and vpbank_sharing=true) before querying."
                    if loc == "en"
                    else "RM cần đồng ý kép (ai_explanation=true và vpbank_sharing=true) để truy vấn."
                )
        else:
            if not resolve_ai_consent(ctx.consent):
                raise ConsentRequiredError(
                    "AI explanation consent is required before using the DOSANA Assistant."
                    if loc == "en"
                    else "Cần bật đồng ý AI trước khi sử dụng Trợ lý DOSANA."
                )

        if ctx.authorized_merchant_ids and merchant_id not in ctx.authorized_merchant_ids:
            return AssistantResponse(
                thread_id=ctx.thread_id,
                status="denied",
                answer=(
                    f"The current session is not authorized to access data for merchant {merchant_id}."
                    if loc == "en"
                    else f"Phiên hiện tại không có quyền truy cập dữ liệu của cửa hàng {merchant_id}."
                ),
                filters_used={"merchant_id": merchant_id},
                disclaimer=disclaimer,
                model="deterministic-fast-path",
                fallback_used=False,
            )

        # Reset thread memory scope if merchant changed mid-conversation
        prev_merchant = self._thread_merchants.get(ctx.thread_id)
        scope_reset_note = ""
        merchant_switched = prev_merchant is not None and prev_merchant != merchant_id
        if merchant_switched:
            prev_visible = (
                not ctx.authorized_merchant_ids
                or prev_merchant in ctx.authorized_merchant_ids
            )
            if prev_visible:
                scope_reset_note = (
                    f"(Conversation context reset after switching from {prev_merchant} to {merchant_id}.) "
                    if loc == "en"
                    else f"(Đã làm mới ngữ cảnh hội thoại khi chuyển từ {prev_merchant} sang {merchant_id}.) "
                )
            else:
                scope_reset_note = (
                    f"(Conversation context started fresh for {merchant_id}.) "
                    if loc == "en"
                    else f"(Đã khởi tạo ngữ cảnh hội thoại mới cho {merchant_id}.) "
                )
        self._record_thread_merchant(ctx.thread_id, merchant_id)

        # Sanitize history fail-closed: keep at most 20 recent turns with explicit matching merchant_id, PII-masked
        is_rm = ctx.actor_role == "rm_vpbank"
        sanitized_history: tuple[ConversationTurn, ...] = ()
        if not merchant_switched:
            same_merchant_turns = [
                ConversationTurn(
                    role=turn.role,
                    content=mask_output_text(turn.content, allowlist=(merchant_id,)),
                    merchant_id=merchant_id,
                    order_id=None if is_rm else turn.order_id,
                )
                for turn in ctx.history
                if turn.merchant_id is not None and turn.merchant_id.strip() == merchant_id
            ]
            sanitized_history = tuple(same_merchant_turns[-MAX_AGENT_HISTORY_TURNS:])
        scoped_ctx = replace(ctx, history=sanitized_history)

        # Fail-closed RM order-level block before FAQ or Agent
        if is_rm and (
            scoped_ctx.explicit_reinvestigate
            or _ORDER_ID_RE.search(scoped_ctx.question)
            or scoped_ctx.page_context.order_id
            or (scoped_ctx.target_context and scoped_ctx.target_context.order_id)
        ):
            return self._handle_rm_portfolio(scoped_ctx, events, scope_reset_note, t0, loc)

        # Prompt injection gate (screens both question and sanitized history; tag-escaped)
        deadline = self._harness.start_deadline()
        combined_untrusted = "\n".join(
            [scoped_ctx.question, *(turn.content for turn in sanitized_history)]
        )
        if has_deterministic_prompt_injection(combined_untrusted):
            return AssistantResponse(
                thread_id=scoped_ctx.thread_id,
                status="denied",
                answer=(
                    "Your request appears to contain system instruction override attempts and cannot be processed. "
                    "Please ask a standard revenue reconciliation question."
                    if loc == "en"
                    else "Yêu cầu có dấu hiệu can thiệp chỉ thị hệ thống nên không thể xử lý. "
                    "Vui lòng đặt câu hỏi đối soát doanh thu thông thường."
                ),
                filters_used={"merchant_id": merchant_id, "guard": "prompt_injection"},
                progress_events=tuple(events),
                telemetry=HarnessTelemetry(elapsed_ms=int((time.monotonic() - t0) * 1000)),
                disclaimer=disclaimer,
                model="guardrail-fast-path",
                fallback_used=False,
                suggested_questions=default_suggested_questions(
                    actor_role=scoped_ctx.actor_role,
                    locale=loc,
                ),
            )
        if not self._harness.is_mock and self._harness.remaining(deadline) > 0.5:
            try:
                safe_screen_body = sanitize_untrusted_text(
                    combined_untrusted, allowlist=(merchant_id,)
                )
                is_injection = self._harness.screen_injection(
                    f"<reconciliation_data>\n{safe_screen_body}\n</reconciliation_data>",
                    remaining_seconds=min(3.0, self._harness.remaining(deadline)),
                )
            except (ProviderCallError, KeyError, TypeError, ValueError):
                is_injection = False
            if is_injection:
                return AssistantResponse(
                    thread_id=scoped_ctx.thread_id,
                    status="denied",
                    answer=(
                        "Your request was flagged by the prompt safety screen and cannot be processed."
                        if loc == "en"
                        else "Yêu cầu bị chặn bởi bộ lọc an toàn prompt và không thể xử lý."
                    ),
                    filters_used={"merchant_id": merchant_id, "guard": "prompt_injection_noul"},
                    progress_events=tuple(events),
                    telemetry=HarnessTelemetry(elapsed_ms=int((time.monotonic() - t0) * 1000)),
                    disclaimer=disclaimer,
                    model=self._harness.effective_fast_model(),
                    fallback_used=False,
                    suggested_questions=default_suggested_questions(
                        actor_role=scoped_ctx.actor_role,
                        locale=loc,
                    ),
                )

        # Explicit System 2 reinvestigation button runs reinvestigate_order directly (no LLM tool choice)
        if scoped_ctx.explicit_reinvestigate:
            _push(
                "step-reinvestigate",
                "reinvestigate",
                "Explicit System 2 reinvestigation flag set; running reinvestigate_order directly."
                if loc == "en"
                else "Cờ yêu cầu điều tra lại (System 2) đang bật; chạy trực tiếp reinvestigate_order.",
            )
            reinv_response = self._handle_reinvestigate(
                scoped_ctx,
                events,
                scope_reset_note,
                t0,
                loc,
                deadline=deadline,
            )
            reinv_suggestions = reinv_response.suggested_questions or default_suggested_questions(
                actor_role=scoped_ctx.actor_role,
                locale=loc,
                order_id=_resolve_target_order_id(scoped_ctx),
            )
            return replace(
                reinv_response,
                filters_used={**reinv_response.filters_used, "route": "explicit_reinvestigate"},
                suggested_questions=reinv_suggestions,
            )

        # Step 1: Static bilingual FAQ check (PII-masked before embedding; no LLM call; zero live numbers)
        if not scoped_ctx.explicit_reinvestigate:
            masked_faq_question = mask_output_text(
                scoped_ctx.question, allowlist=(merchant_id,)
            )
            faq_hit = self._faq_matcher.match(
                masked_faq_question,
                remaining_seconds=min(3.0, self._harness.remaining(deadline)),
            )
            if faq_hit is not None:
                _push(
                    "step-1",
                    "faq",
                    f"Matched static FAQ '{faq_hit.faq_id}' without calling LLM."
                    if loc == "en"
                    else f"Khớp FAQ cố định '{faq_hit.faq_id}', trả lời trực tiếp không gọi LLM.",
                )
                faq_actions: list[UiAction] = []
                if faq_hit.faq_id == "faq-app-usage":
                    faq_actions.extend(
                        default_system_feature_actions(
                            actor_role=scoped_ctx.actor_role,
                            merchant_id=merchant_id,
                            locale=loc,
                        )
                    )
                elif faq_hit.screen_hint and (
                    not is_rm or faq_hit.screen_hint in ("SC-5", "SC-6", "SC-7")
                ):
                    faq_actions.append(
                        UiAction(
                            type="navigate",
                            label=(
                                f"Open screen {faq_hit.screen_hint}"
                                if loc == "en"
                                else f"Mở màn hình {faq_hit.screen_hint}"
                            ),
                            params={"screen_id": faq_hit.screen_hint, "merchant_id": merchant_id},
                            requires_confirm=(faq_hit.category == "app_guide"),
                        )
                    )
                faq_suggestions = (
                    default_suggested_questions(actor_role="rm_vpbank", locale=loc)
                    if is_rm
                    else faq_suggestions_for_locale(faq_hit, loc)
                )
                return AssistantResponse(
                    thread_id=scoped_ctx.thread_id,
                    status="answered",
                    answer=mask_output_text(
                        f"{scope_reset_note}{faq_answer_for_role(faq_hit, loc, scoped_ctx.actor_role)}",
                        allowlist=(merchant_id,),
                    ),
                    facts={"faq_id": faq_hit.faq_id, "category": faq_hit.category},
                    filters_used={"merchant_id": merchant_id, "route": "faq"},
                    ui_actions=self._safe_actions(faq_actions),
                    data_version={"as_of_date": _resolve_as_of_date(scoped_ctx), "rule_version": "b1-v1"},
                    progress_events=tuple(events),
                    telemetry=HarnessTelemetry(elapsed_ms=int((time.monotonic() - t0) * 1000)),
                    disclaimer=disclaimer,
                    model="faq-fast-path",
                    fallback_used=False,
                    suggested_questions=faq_suggestions,
                )

        # Step 2: General Tool-Calling Agent in live mode (mock mode uses deterministic fallback directly)
        if not self._harness.is_mock:
            return self._run_agent_loop(
                scoped_ctx,
                events=events,
                prefix=scope_reset_note,
                t0=t0,
                deadline=deadline,
                loc=loc,
            )

        return self._run_deterministic_fallback(
            scoped_ctx,
            events=events,
            prefix=scope_reset_note,
            t0=t0,
            deadline=deadline,
            loc=loc,
            fallback_used=False,
        )

    def _run_deterministic_fallback(
        self,
        ctx: AssistantQueryContext,
        *,
        events: list[ProgressEvent],
        prefix: str,
        t0: float,
        deadline: float | None = None,
        loc: Locale,
        fallback_used: bool,
        prior_model_turns: int = 0,
        prior_tool_calls: int = 0,
    ) -> AssistantResponse:
        disclaimer = _disclaimer(loc)
        merchant_id = ctx.page_context.merchant_id
        intent = _classify_intent(ctx)
        events.append(
            ProgressEvent(
                step="step-0",
                stage="route",
                detail=(
                    f"Detected screen {ctx.page_context.screen_id} and intent '{intent}'."
                    if loc == "en"
                    else f"Đã nhận diện ngữ cảnh {ctx.page_context.screen_id} và ý định '{intent}'."
                ),
                elapsed_ms=int((time.monotonic() - t0) * 1000),
            )
        )

        # Dispatch across structured internal tools / V1 services / V2 Harness
        response: AssistantResponse
        if intent == "out_of_scope":
            response = self._handle_out_of_scope(
                ctx,
                events=events,
                prefix=prefix,
                t0=t0,
                loc=loc,
                route="deterministic_out_of_scope",
                model="deterministic-fast-path",
                fallback_used=fallback_used,
            )
        elif intent == "rm_portfolio":
            response = self._handle_rm_portfolio(ctx, events, prefix, t0, loc)
        elif intent == "reinvestigate":
            response = self._handle_reinvestigate(ctx, events, prefix, t0, loc, deadline=deadline)
        elif intent == "case_stats":
            response = self._handle_case_stats(ctx, events, prefix, t0, loc)
        elif intent == "approval_status":
            response = self._handle_approval_status(ctx, events, prefix, t0, loc)
        elif intent == "prefill_draft":
            response = self._handle_prefill_draft(ctx, events, prefix, t0, loc)
        elif intent == "vpbank_advisory":
            response = self._handle_vpbank_advisory(ctx, events, prefix, t0, loc)
        elif intent == "consent_guide":
            response = self._handle_consent_guide(ctx, events, prefix, t0, loc)
        elif intent == "anomaly_query":
            response = self._handle_anomaly_query(ctx, events, prefix, t0, loc)
        elif intent == "period_metrics":
            response = self._handle_period_metrics(ctx, events, prefix, t0, loc)
        elif intent == "order_explain":
            response = self._handle_order_explain(ctx, events, prefix, t0, loc)
        elif intent == "greeting":
            response = self._handle_greeting(ctx, events, prefix, t0, loc)
        else:
            active_ord = None if ctx.actor_role == "rm_vpbank" else _resolve_target_order_id(ctx)
            response = AssistantResponse(
                thread_id=ctx.thread_id,
                status="needs_clarification",
                answer=(
                    f"{prefix}Sorry, I didn't understand your request for merchant {merchant_id}. "
                    "You can click 'User guide' below for a walkthrough of DOSANA features, or try one of these AI prompts:\n"
                    '- "How many anomalous transactions are there?"\n'
                    '- "Show revenue overview for this merchant"\n'
                    '- "Recommend VPBank channels and fee schedule"'
                    if loc == "en"
                    else (
                        f"{prefix}Xin lỗi, mình chưa hiểu rõ yêu cầu của bạn cho cửa hàng {merchant_id}. "
                        "Bạn có thể bấm 'Hướng dẫn sử dụng' bên dưới để xem hướng dẫn chi tiết các chức năng dự án, hoặc thử hỏi AI:\n"
                        '- "Có bao nhiêu giao dịch bất thường?"\n'
                        '- "Tổng quan doanh thu kỳ này ra sao?"\n'
                        '- "Đề xuất kênh thu và biểu phí VPBank"'
                    )
                ),
                filters_used={"merchant_id": merchant_id, "screen_id": ctx.page_context.screen_id},
                ui_actions=self._safe_actions(
                    list(
                        default_system_feature_actions(
                            actor_role=ctx.actor_role,
                            merchant_id=merchant_id,
                            locale=loc,
                        )
                    )
                ),
                data_version={"as_of_date": _resolve_as_of_date(ctx), "rule_version": "b1-v1"},
                progress_events=tuple(events),
                disclaimer=disclaimer,
                model="deterministic-fast-path",
                fallback_used=fallback_used,
                suggested_questions=ensure_fallback_suggestions(
                    (),
                    actor_role=ctx.actor_role,
                    locale=loc,
                    order_id=active_ord,
                ),
            )

        effective_fallback = response.fallback_used or fallback_used
        target_ord = None if ctx.actor_role == "rm_vpbank" else _resolve_target_order_id(ctx)
        if effective_fallback or response.status == "needs_clarification":
            suggestions = ensure_fallback_suggestions(
                response.suggested_questions,
                actor_role=ctx.actor_role,
                locale=loc,
                order_id=target_ord,
            )
        else:
            suggestions = response.suggested_questions or default_suggested_questions(
                actor_role=ctx.actor_role,
                locale=loc,
                order_id=target_ord,
            )
        merged_telemetry = replace(
            response.telemetry,
            model_turns=response.telemetry.model_turns + prior_model_turns,
            tool_calls=response.telemetry.tool_calls + prior_tool_calls,
            elapsed_ms=int((time.monotonic() - t0) * 1000),
        )
        return replace(
            response,
            telemetry=merged_telemetry,
            fallback_used=effective_fallback,
            suggested_questions=suggestions,
        )

    @staticmethod
    def _sanitize_suggested_questions(
        raw_items: Any,
        *,
        merchant_id: str,
        actor_role: Any,
        max_items: int = 4,
    ) -> list[str]:
        cleaned: list[str] = []
        seen: set[str] = set()
        for item in raw_items or ():
            if not isinstance(item, str):
                continue
            masked = mask_output_text(item.strip(), allowlist=(merchant_id,))
            if not masked or masked in seen:
                continue
            if actor_role == "rm_vpbank" and _ORDER_ID_RE.search(masked):
                continue
            if not validate_assistant_output([masked]).passed:
                continue
            seen.add(masked)
            cleaned.append(masked)
            if len(cleaned) >= max_items:
                break
        return cleaned

    def _handle_out_of_scope(
        self,
        ctx: AssistantQueryContext,
        *,
        events: list[ProgressEvent],
        prefix: str,
        t0: float,
        loc: Locale,
        route: str,
        model: str,
        fallback_used: bool,
        custom_refusal: str | None = None,
        llm_suggestions: list[str] | None = None,
        model_turns: int = 0,
        tool_calls: int = 0,
    ) -> AssistantResponse:
        disclaimer = _disclaimer(loc)
        merchant_id = ctx.page_context.merchant_id
        active_order = (
            None
            if ctx.actor_role == "rm_vpbank"
            else (ctx.page_context.order_id.upper() if ctx.page_context.order_id else None)
        )
        merged_suggestions = ensure_fallback_suggestions(
            llm_suggestions or (),
            actor_role=ctx.actor_role,
            locale=loc,
            order_id=active_order,
            max_total=5,
        )

        raw_answer = build_out_of_scope_answer(
            actor_role=ctx.actor_role,
            locale=loc,
            custom_refusal=custom_refusal,
        )
        fallback_refusal = build_out_of_scope_answer(
            actor_role=ctx.actor_role,
            locale=loc,
            custom_refusal=None,
        )
        final_answer, guard_fb = self._finalize_answer(
            f"{prefix}{raw_answer}",
            locale=loc,
            fallback_answer=f"{prefix}{fallback_refusal}",
            allowlist=(merchant_id,),
            fallback_used=fallback_used,
        )
        system_actions = self._safe_actions(
            list(
                default_system_feature_actions(
                    actor_role=ctx.actor_role,
                    merchant_id=merchant_id,
                    locale=loc,
                )
            )
        )
        events.append(
            ProgressEvent(
                step="step-out-of-scope",
                stage="out_of_scope",
                detail=(
                    "Declined out-of-scope request and suggested DOSANA AI & system features."
                    if loc == "en"
                    else "Từ chối yêu cầu ngoài luồng và gợi ý các chức năng AI cùng màn hình hệ thống DOSANA."
                ),
                elapsed_ms=int((time.monotonic() - t0) * 1000),
            )
        )
        return AssistantResponse(
            thread_id=ctx.thread_id,
            status="answered",
            answer=final_answer,
            facts={"merchant_id": merchant_id, "out_of_scope": True},
            filters_used={"merchant_id": merchant_id, "route": route},
            ui_actions=system_actions,
            data_version={"as_of_date": _resolve_as_of_date(ctx), "rule_version": "b1-v1"},
            progress_events=tuple(events),
            telemetry=HarnessTelemetry(
                model_turns=model_turns,
                tool_calls=tool_calls,
                elapsed_ms=int((time.monotonic() - t0) * 1000),
            ),
            disclaimer=disclaimer,
            model=model,
            fallback_used=guard_fb,
            suggested_questions=tuple(merged_suggestions),
        )

    def _run_agent_loop(
        self,
        ctx: AssistantQueryContext,
        *,
        events: list[ProgressEvent],
        prefix: str,
        t0: float,
        deadline: float,
        loc: Locale,
    ) -> AssistantResponse:
        """Step 2: General JSON Agent with 3 modes (answer / tool_call max 3 loops / out_of_scope)."""
        disclaimer = _disclaimer(loc)
        merchant_id = ctx.page_context.merchant_id
        allowed_tools = allowed_tool_names_for_role(ctx.actor_role)

        tool_trace: list[dict[str, Any]] = []
        collected_ui_actions: list[UiAction] = []
        collected_evidence: list[str] = []
        collected_facts: dict[str, Any] = {"merchant_id": merchant_id}
        latest_investigation_id: str | None = None
        latest_investigation_report: InvestigationReport | None = None
        latest_handler_answer: str | None = None
        observed_approval_level: int | None = None
        observed_needs_review = False
        observed_denied = False
        tool_calls_made = 0
        model_turns = 0
        fallback_reason: str | None = None

        try:
            for turn_idx in range(MAX_AGENT_TOOL_LOOPS + 1):
                remaining = self._harness.remaining(deadline)
                if remaining <= 0.25:
                    raise ProviderCallError("Agent budget exhausted (>25s).", reason="timeout")

                remaining_tool_calls = MAX_AGENT_TOOL_LOOPS - tool_calls_made
                system_prompt = build_agent_system_prompt(
                    actor_role=ctx.actor_role,
                    locale=loc,
                    remaining_tool_calls=remaining_tool_calls,
                )
                user_prompt = build_agent_user_prompt(
                    ctx,
                    sanitized_history=ctx.history,
                    tool_trace=tool_trace,
                )
                llm_out = self._harness.run_slow_json(
                    system_prompt=system_prompt,
                    user_prompt=user_prompt,
                    json_schema=AGENT_TURN_JSON_SCHEMA,
                    schema_name="dosana_agent_turn",
                    remaining_seconds=remaining,
                )
                model_turns += 1
                resp_type = str(llm_out.get("response_type") or "").strip()
                raw_suggestions = self._sanitize_suggested_questions(
                    llm_out.get("suggested_questions"),
                    merchant_id=merchant_id,
                    actor_role=ctx.actor_role,
                )

                if resp_type == "out_of_scope":
                    raw_answer = str(llm_out.get("answer") or "").strip()
                    return self._handle_out_of_scope(
                        ctx,
                        events=events,
                        prefix=prefix,
                        t0=t0,
                        loc=loc,
                        route="agent_out_of_scope",
                        model=self._harness.effective_slow_model(),
                        fallback_used=False,
                        custom_refusal=raw_answer or None,
                        llm_suggestions=raw_suggestions,
                        model_turns=model_turns,
                        tool_calls=tool_calls_made,
                    )

                if resp_type == "tool_call":
                    tool_name = str(llm_out.get("tool_name") or "").strip()
                    if tool_calls_made >= MAX_AGENT_TOOL_LOOPS:
                        # Hard cap reached; do not execute a 4th tool
                        break

                    tool_calls_made += 1
                    raw_args_val = llm_out.get("tool_args_json")
                    if isinstance(raw_args_val, dict):
                        parsed_args: dict[str, Any] = dict(raw_args_val)
                    else:
                        raw_args_str = str(raw_args_val or "{}").strip()
                        try:
                            loaded = json.loads(raw_args_str) if raw_args_str else {}
                            parsed_args = loaded if isinstance(loaded, dict) else {}
                        except ValueError:
                            parsed_args = {}

                    # Never allow LLM to override tenant scope
                    parsed_args.pop("merchant_id", None)
                    parsed_args.pop("authorized_merchant_ids", None)

                    if tool_name not in allowed_tools:
                        events.append(
                            ProgressEvent(
                                step=f"step-tool-{tool_calls_made}",
                                stage="tool_denied",
                                detail=f"Blocked tool '{tool_name}' for role '{ctx.actor_role}'.",
                                elapsed_ms=int((time.monotonic() - t0) * 1000),
                            )
                        )
                        tool_trace.append(
                            {
                                "tool": tool_name,
                                "error": f"Tool '{tool_name}' is not permitted for role '{ctx.actor_role}'.",
                            }
                        )
                        continue

                    events.append(
                        ProgressEvent(
                            step=f"step-tool-{tool_calls_made}",
                            stage="tool_call",
                            detail=f"Executed tool '{tool_name}' in merchant scope {merchant_id}.",
                            elapsed_ms=int((time.monotonic() - t0) * 1000),
                        )
                    )
                    tool_out = self._execute_agent_tool(
                        tool_name,
                        parsed_args,
                        ctx=ctx,
                        events=events,
                        t0=t0,
                        deadline=deadline,
                        loc=loc,
                    )
                    tool_trace.append({"tool": tool_name, "result": tool_out["observation"]})
                    collected_ui_actions.extend(tool_out.get("ui_actions", ()))
                    collected_evidence.extend(tool_out.get("evidence_refs", ()))
                    collected_facts.update(tool_out.get("facts", {}))
                    if tool_out.get("investigation_id"):
                        latest_investigation_id = tool_out["investigation_id"]
                    if tool_out.get("investigation_report"):
                        latest_investigation_report = tool_out["investigation_report"]
                    if tool_out.get("handler_answer"):
                        latest_handler_answer = tool_out["handler_answer"]
                    if tool_out.get("approval_level") is not None:
                        observed_approval_level = int(tool_out["approval_level"])
                    if tool_out.get("needs_review"):
                        observed_needs_review = True
                    if tool_out.get("denied"):
                        observed_denied = True
                    continue

                if resp_type == "answer":
                    raw_answer = str(llm_out.get("answer") or "").strip()
                    if not raw_answer:
                        raise ProviderCallError("Agent returned empty answer.", reason="invalid_json")

                    tool_outputs_blob = json.dumps(tool_trace, ensure_ascii=False, default=str)
                    ctx_orders = (
                        ()
                        if ctx.actor_role == "rm_vpbank"
                        else tuple(
                            o
                            for o in (
                                ctx.page_context.order_id,
                                ctx.target_context.order_id if ctx.target_context else None,
                            )
                            if o
                        )
                    )
                    ctx_dates = (
                        (ctx.page_context.as_of_date,)
                        if ctx.page_context.as_of_date
                        else ()
                    )
                    grounding = validate_agent_grounding(
                        raw_answer,
                        tool_outputs_text=tool_outputs_blob,
                        tool_trace=tool_trace,
                        context_order_ids=ctx_orders,
                        context_dates=ctx_dates,
                        approval_level=observed_approval_level,
                    )
                    allowlist = (
                        merchant_id,
                        *collected_evidence,
                        *(
                            [str(collected_facts["order_id"])]
                            if collected_facts.get("order_id")
                            else []
                        ),
                    )
                    suggestions = (
                        tuple(raw_suggestions)
                        if raw_suggestions
                        else default_suggested_questions(
                            actor_role=ctx.actor_role,
                            locale=loc,
                            order_id=(
                                None
                                if ctx.actor_role == "rm_vpbank"
                                else (
                                    str(collected_facts["order_id"])
                                    if collected_facts.get("order_id")
                                    else _resolve_target_order_id(ctx)
                                )
                            ),
                        )
                    )
                    resolved_status: Any = (
                        "denied"
                        if observed_denied
                        else ("needs_review" if observed_needs_review else "answered")
                    )

                    if not grounding.passed:
                        self._harness.emit_trace(
                            endpoint="/v1/assistant/query",
                            merchant_id=merchant_id,
                            route_taken="agent_grounding_fallback",
                            total_latency_ms=int((time.monotonic() - t0) * 1000),
                            guardrail_failures=grounding.failures,
                            fallback_used=True,
                            fallback_reason="grounding_failed",
                        )
                        if latest_handler_answer:
                            safe_text = mask_output_text(
                                f"{prefix}{latest_handler_answer}",
                                allowlist=allowlist,
                            )
                        else:
                            safe_text = (
                                f"{prefix}Unable to verify all figures against tool outputs for merchant {merchant_id}. "
                                "Please inspect the reconciliation screen directly before taking action."
                                if loc == "en"
                                else f"{prefix}Không thể đối khớp đầy đủ số liệu từ kết quả tra cứu của cửa hàng {merchant_id}. "
                                "Vui lòng kiểm tra trực tiếp trên màn hình đối soát trước khi thao tác."
                            )
                        fallback_suggestions = ensure_fallback_suggestions(
                            suggestions,
                            actor_role=ctx.actor_role,
                            locale=loc,
                            order_id=(
                                None
                                if ctx.actor_role == "rm_vpbank"
                                else (
                                    str(collected_facts["order_id"])
                                    if collected_facts.get("order_id")
                                    else _resolve_target_order_id(ctx)
                                )
                            ),
                        )
                        return AssistantResponse(
                            thread_id=ctx.thread_id,
                            status=resolved_status,
                            answer=safe_text,
                            facts=collected_facts,
                            filters_used={"merchant_id": merchant_id, "route": "agent_grounding_fallback"},
                            evidence_refs=tuple(dict.fromkeys(collected_evidence)),
                            ui_actions=self._safe_actions(collected_ui_actions),
                            data_version={"as_of_date": _resolve_as_of_date(ctx), "rule_version": "b1-v1"},
                            investigation_id=latest_investigation_id,
                            investigation_report=latest_investigation_report,
                            progress_events=tuple(events),
                            telemetry=HarnessTelemetry(
                                model_turns=model_turns,
                                tool_calls=tool_calls_made,
                                elapsed_ms=int((time.monotonic() - t0) * 1000),
                            ),
                            disclaimer=disclaimer,
                            model=self._harness.effective_slow_model(),
                            fallback_used=True,
                            suggested_questions=fallback_suggestions,
                        )

                    final_text = mask_output_text(f"{prefix}{raw_answer}", allowlist=allowlist)
                    return AssistantResponse(
                        thread_id=ctx.thread_id,
                        status=resolved_status,
                        answer=final_text,
                        facts=collected_facts,
                        filters_used={"merchant_id": merchant_id, "route": "agent"},
                        evidence_refs=tuple(dict.fromkeys(collected_evidence)),
                        ui_actions=self._safe_actions(collected_ui_actions),
                        data_version={"as_of_date": _resolve_as_of_date(ctx), "rule_version": "b1-v1"},
                        investigation_id=latest_investigation_id,
                        investigation_report=latest_investigation_report,
                        progress_events=tuple(events),
                        telemetry=HarnessTelemetry(
                            model_turns=model_turns,
                            tool_calls=tool_calls_made,
                            elapsed_ms=int((time.monotonic() - t0) * 1000),
                        ),
                        disclaimer=disclaimer,
                        model=self._harness.effective_slow_model(),
                        fallback_used=False,
                        suggested_questions=suggestions,
                    )

                raise ProviderCallError(
                    f"Unsupported agent response_type: {resp_type!r}",
                    reason="invalid_json",
                )

            # Loop ended after reaching MAX_AGENT_TOOL_LOOPS without a final answer -> return grounded handler summary
            if latest_handler_answer:
                allowlist = (merchant_id, *collected_evidence)
                resolved_status = (
                    "denied"
                    if observed_denied
                    else ("needs_review" if observed_needs_review else "answered")
                )
                return AssistantResponse(
                    thread_id=ctx.thread_id,
                    status=resolved_status,
                    answer=mask_output_text(f"{prefix}{latest_handler_answer}", allowlist=allowlist),
                    facts=collected_facts,
                    filters_used={"merchant_id": merchant_id, "route": "agent_loop_cap_fallback"},
                    evidence_refs=tuple(dict.fromkeys(collected_evidence)),
                    ui_actions=self._safe_actions(collected_ui_actions),
                    data_version={"as_of_date": _resolve_as_of_date(ctx), "rule_version": "b1-v1"},
                    investigation_id=latest_investigation_id,
                    investigation_report=latest_investigation_report,
                    progress_events=tuple(events),
                    telemetry=HarnessTelemetry(
                        model_turns=model_turns,
                        tool_calls=tool_calls_made,
                        elapsed_ms=int((time.monotonic() - t0) * 1000),
                    ),
                    disclaimer=disclaimer,
                    model=self._harness.effective_slow_model(),
                    fallback_used=True,
                    suggested_questions=ensure_fallback_suggestions(
                        (),
                        actor_role=ctx.actor_role,
                        locale=loc,
                        order_id=None if ctx.actor_role == "rm_vpbank" else _resolve_target_order_id(ctx),
                    ),
                )

        except ConsentRequiredError:
            raise
        except ProviderCallError as exc:
            fallback_reason = exc.reason
        except Exception as exc:
            fallback_reason = type(exc).__name__

        events.append(
            ProgressEvent(
                step="step-fallback",
                stage="fallback",
                detail=(
                    f"Agent fell back to deterministic route ({fallback_reason or 'loop_cap'})."
                    if loc == "en"
                    else f"Chuyển về luồng dự phòng xác định ({fallback_reason or 'loop_cap'})."
                ),
                elapsed_ms=int((time.monotonic() - t0) * 1000),
            )
        )
        self._harness.emit_trace(
            endpoint="/v1/assistant/query",
            merchant_id=merchant_id,
            route_taken="agent_fallback",
            total_latency_ms=int((time.monotonic() - t0) * 1000),
            fallback_used=True,
            fallback_reason=fallback_reason or "loop_cap",
        )
        return self._run_deterministic_fallback(
            ctx,
            events=events,
            prefix=prefix,
            t0=t0,
            deadline=deadline,
            loc=loc,
            fallback_used=True,
            prior_model_turns=model_turns,
            prior_tool_calls=tool_calls_made,
        )

    def _execute_agent_tool(
        self,
        tool_name: str,
        args: Mapping[str, Any],
        *,
        ctx: AssistantQueryContext,
        events: list[ProgressEvent],
        t0: float,
        deadline: float,
        loc: Locale,
    ) -> dict[str, Any]:
        """Execute an authorized read-only tool with session-bound merchant_id."""
        merchant_id = ctx.page_context.merchant_id

        def _opt_str(val: Any, fallback: str | None) -> str | None:
            if isinstance(val, str) and val.strip():
                return val.strip()
            return fallback

        def _ctx_with_target(**overrides: Any) -> AssistantQueryContext:
            base_tc = ctx.target_context
            tc = TargetContext(
                screen_id=_opt_str(overrides.get("screen_id"), base_tc.screen_id if base_tc else None),
                order_id=_opt_str(overrides.get("order_id"), base_tc.order_id if base_tc else None),
                case_id=_opt_str(overrides.get("case_id"), base_tc.case_id if base_tc else None),
                period_from=_opt_str(overrides.get("period_from"), base_tc.period_from if base_tc else None),
                period_to=_opt_str(overrides.get("period_to"), base_tc.period_to if base_tc else None),
                channel_code=_opt_str(overrides.get("channel_code"), base_tc.channel_code if base_tc else None),
                root_cause_code=_opt_str(overrides.get("root_cause_code"), base_tc.root_cause_code if base_tc else None),
                owner_team=_opt_str(overrides.get("owner_team"), base_tc.owner_team if base_tc else None),
            )
            return replace(ctx, target_context=tc)

        def _wrap_handler(res: AssistantResponse) -> dict[str, Any]:
            return {
                "observation": {
                    "status": res.status,
                    "summary": res.answer,
                    "facts": res.facts,
                    "evidence_refs": list(res.evidence_refs),
                    "data_version": res.data_version,
                },
                "ui_actions": list(res.ui_actions),
                "evidence_refs": list(res.evidence_refs),
                "facts": dict(res.facts),
                "investigation_id": res.investigation_id,
                "investigation_report": res.investigation_report,
                "handler_answer": res.answer,
                "approval_level": res.facts.get("approval_level"),
                "needs_review": res.status == "needs_review",
                "denied": res.status == "denied",
            }

        if tool_name == "get_rm_portfolio_summary":
            return _wrap_handler(self._handle_rm_portfolio(ctx, events, "", t0, loc))

        if tool_name == "get_period_metrics":
            sub_ctx = _ctx_with_target(
                period_from=args.get("period_from"),
                period_to=args.get("period_to"),
                channel_code=args.get("channel_code"),
            )
            return _wrap_handler(self._handle_period_metrics(sub_ctx, events, "", t0, loc))

        if tool_name == "get_anomaly_summary":
            sub_ctx = _ctx_with_target(
                channel_code=args.get("channel_code"),
                root_cause_code=args.get("root_cause_code"),
                period_from=args.get("period_from"),
                period_to=args.get("period_to"),
            )
            return _wrap_handler(
                self._handle_anomaly_query(
                    sub_ctx,
                    events,
                    "",
                    t0,
                    loc,
                    priority_override=_opt_str(args.get("priority"), None),
                    approval_status_override=_opt_str(args.get("approval_status"), None),
                )
            )

        if tool_name == "get_case_stats":
            sub_ctx = _ctx_with_target(
                period_from=args.get("period_from"),
                period_to=args.get("period_to"),
                channel_code=args.get("channel_code"),
                root_cause_code=args.get("root_cause_code"),
                owner_team=args.get("owner_team"),
            )
            return _wrap_handler(self._handle_case_stats(sub_ctx, events, "", t0, loc))

        if tool_name == "explain_order":
            sub_ctx = _ctx_with_target(order_id=args.get("order_id"))
            return _wrap_handler(self._handle_order_explain(sub_ctx, events, "", t0, loc))

        if tool_name == "get_order_details":
            order_id = _opt_str(args.get("order_id"), _resolve_target_order_id(ctx))
            order_id = order_id.upper() if order_id else ""
            if not order_id:
                return {"observation": {"error": "Missing order_id"}, "facts": {}}
            order = self._tools.get_order_context(merchant_id, order_id)
            if order is None:
                return {
                    "observation": {"error": f"Order {order_id} not found in merchant {merchant_id}"},
                    "facts": {},
                    "needs_review": True,
                }
            ev_ids = list(_unique_evidence_ids(order))
            return {
                "observation": asdict(order),
                "ui_actions": [
                    UiAction(
                        type="open_order",
                        label=f"Open order {order_id}" if loc == "en" else f"Mở chi tiết đơn {order_id}",
                        params={"screen_id": "SC-3", "merchant_id": merchant_id, "order_id": order_id},
                    )
                ],
                "evidence_refs": ev_ids,
                "facts": {
                    "order_id": order.order_id,
                    "root_cause_code": order.root_cause_code,
                    "open_exposure_vnd": order.open_exposure_vnd,
                    "approval_level": order.approval_level,
                },
                "approval_level": order.approval_level,
                "handler_answer": (
                    f"Order {order.order_id} ({order.channel_code}): {_rc_label(order.root_cause_code, 'en')}, "
                    f"open exposure {format_vnd(order.open_exposure_vnd)}."
                    if loc == "en"
                    else f"Đơn {order.order_id} ({order.channel_code}): {_rc_label(order.root_cause_code, 'vi')}, "
                    f"sai lệch mở {format_vnd(order.open_exposure_vnd)}."
                ),
            }

        if tool_name == "get_approval_status":
            sub_ctx = _ctx_with_target(order_id=args.get("order_id"))
            return _wrap_handler(self._handle_approval_status(sub_ctx, events, "", t0, loc))

        if tool_name == "prefill_draft":
            sub_ctx = _ctx_with_target(order_id=args.get("order_id"))
            raw_dt = _opt_str(args.get("draft_type"), None)
            dt_override: DraftType | None = (
                raw_dt.lower()  # type: ignore[assignment]
                if raw_dt and raw_dt.lower() in ("claim", "refund", "journal")
                else None
            )
            return _wrap_handler(
                self._handle_prefill_draft(
                    sub_ctx, events, "", t0, loc, draft_type_override=dt_override
                )
            )

        if tool_name == "reinvestigate_order":
            sub_ctx = _ctx_with_target(order_id=args.get("order_id"))
            q_override = _opt_str(args.get("question"), None)
            if q_override:
                sub_ctx = replace(sub_ctx, question=q_override)
            return _wrap_handler(
                self._handle_reinvestigate(sub_ctx, events, "", t0, loc, deadline=deadline)
            )

        if tool_name == "get_vpbank_advisory":
            return _wrap_handler(self._handle_vpbank_advisory(ctx, events, "", t0, loc))

        if tool_name == "get_consent_guide":
            return _wrap_handler(self._handle_consent_guide(ctx, events, "", t0, loc))

        if tool_name == "run_readonly_sql":
            if self._sandbox is None:
                return {"observation": {"error": "Read-only SQL sandbox is not configured."}, "facts": {}}
            sql = str(args.get("sql") or "").strip()
            order_id = _opt_str(args.get("order_id"), None)
            order_id = order_id.upper() if order_id else None
            snapshot = self._tools.create_snapshot(
                merchant_id,
                order_id=order_id,
                as_of_date=ctx.page_context.as_of_date,
            )
            if snapshot is None:
                return {"observation": {"error": f"No snapshot available for merchant {merchant_id}."}, "facts": {}}
            try:
                sql_timeout = min(2.0, max(0.1, self._harness.remaining(deadline)))
                qres = self._sandbox.execute_readonly_sql(
                    snapshot,
                    sql,
                    max_rows=50,
                    timeout_seconds=sql_timeout,
                )
            except Exception as exc:
                return {"observation": {"error": f"SQL rejected: {exc}"}, "facts": {}}
            missing_vnd_cols = find_missing_vnd_sql_aliases(qres.sql, qres.columns)
            if missing_vnd_cols:
                return {
                    "observation": {
                        "error": (
                            f"SQL monetary column alias missing '_vnd' suffix for column(s): {', '.join(missing_vnd_cols)}. "
                            "Rewrite the SQL query so every monetary/VND output column uses an explicit alias ending with '_vnd' "
                            "(for example: SUM(customer_payable_vnd) AS total_vnd) and re-run run_readonly_sql."
                        ),
                        "invalid_columns": missing_vnd_cols,
                        "retry_required": True,
                    },
                    "facts": {},
                }
            obs: dict[str, Any] = {
                "snapshot_id": qres.snapshot_id,
                "sql": qres.sql,
                "columns": list(qres.columns),
                "rows": [list(r) for r in qres.rows],
                "row_count": qres.row_count,
                "snapshot_orders_capped": False,
            }
            return {
                "observation": obs,
                "evidence_refs": list(snapshot.evidence_ids[:8]),
                "facts": {"snapshot_id": qres.snapshot_id, "sql_row_count": qres.row_count},
            }

        if tool_name == "search_knowledge":
            shelf_raw = str(args.get("shelf") or "reconciliation_playbook").strip()
            shelf: Any = (
                "vpbank_official"
                if shelf_raw == "vpbank_official"
                else "reconciliation_playbook"
            )
            keys: dict[str, str] = {}
            if isinstance(args.get("root_cause_code"), str) and args["root_cause_code"].strip():
                keys["root_cause_code"] = args["root_cause_code"].strip()
            if isinstance(args.get("service_name"), str) and args["service_name"].strip():
                keys["service_name"] = args["service_name"].strip()
            chunks = self._rag.retrieve(
                shelf,
                keys=keys or None,
                query=_opt_str(args.get("query"), ctx.question) or ctx.question,
                top_k=3,
            )
            return {
                "observation": [
                    {
                        "doc_id": c.doc_id,
                        "shelf": c.shelf,
                        "effective_date": c.effective_date,
                        "content": c.content,
                        "scope_constraints": c.scope_constraints,
                    }
                    for c in chunks
                ],
                "evidence_refs": [c.doc_id for c in chunks],
                "facts": {"rag_doc_ids": [c.doc_id for c in chunks]},
            }

        if tool_name == "get_user_guide":
            topic = _opt_str(args.get("topic"), None) or ctx.question
            entry = resolve_user_guide_entry(topic)
            guide_text = faq_answer_for_role(entry, loc, ctx.actor_role)
            is_rm_role = ctx.actor_role == "rm_vpbank"
            guide_actions: list[UiAction] = []
            if entry.faq_id == "faq-app-usage":
                guide_actions.extend(
                    default_system_feature_actions(
                        actor_role=ctx.actor_role,
                        merchant_id=merchant_id,
                        locale=loc,
                    )
                )
            elif entry.screen_hint and (
                not is_rm_role or entry.screen_hint in ("SC-5", "SC-6", "SC-7")
            ):
                guide_actions.append(
                    UiAction(
                        type="navigate",
                        label=(
                            f"Open screen {entry.screen_hint}"
                            if loc == "en"
                            else f"Mở màn hình {entry.screen_hint}"
                        ),
                        params={"screen_id": entry.screen_hint, "merchant_id": merchant_id},
                        requires_confirm=True,
                    )
                )
            return {
                "observation": {
                    "guide_id": entry.faq_id,
                    "topic": topic,
                    "guide": guide_text,
                    "screen_hint": entry.screen_hint,
                },
                "ui_actions": guide_actions,
                "evidence_refs": [],
                "facts": {"guide_id": entry.faq_id, "category": entry.category},
                "handler_answer": guide_text,
            }

        return {"observation": {"error": f"Unknown tool: {tool_name}"}, "facts": {}}

    def _safe_actions(self, actions: list[UiAction]) -> tuple[UiAction, ...]:
        report = validate_ui_actions(actions)
        if not report.passed:
            return ()
        return tuple(actions)

    def _handle_greeting(
        self,
        ctx: AssistantQueryContext,
        events: list[ProgressEvent],
        prefix: str,
        t0: float,
        loc: Locale,
    ) -> AssistantResponse:
        disclaimer = _disclaimer(loc)
        merchant_id = ctx.page_context.merchant_id
        if _is_thanks_message(ctx.question):
            if loc == "en":
                answer = (
                    f"{prefix}You're welcome! Let me know anytime if you need help checking "
                    "orders, anomalies, or cashflow."
                )
            else:
                answer = (
                    f"{prefix}Không có gì ạ! Khi nào bạn cần kiểm tra thêm đơn hàng, "
                    "giao dịch bất thường hay dòng tiền thì cứ nhắn mình nhé."
                )
        elif loc == "en":
            answer = (
                f"{prefix}Hello! I am the DOSANA Assistant for revenue reconciliation and cashflow assurance. "
                "I can help you check anomalous or discrepant transactions, review period revenue and "
                "in-transit cashflow, explain order discrepancies with evidence, prefill advisory action drafts "
                "for human review, and provide VPBank payment channel and fee schedule guidance."
            )
        else:
            answer = (
                f"{prefix}Xin chào! Mình là Trợ lý DOSANA hỗ trợ đối soát doanh thu và dòng tiền. "
                "Mình có thể giúp bạn: kiểm tra giao dịch bất thường và đơn lệch, xem tổng quan doanh thu "
                "và tiền đang về theo kỳ, giải thích nguyên nhân sai lệch kèm chứng từ, "
                "điền sẵn bản nháp xử lý để bạn duyệt, và tư vấn kênh thanh toán cùng biểu phí VPBank."
            )
        return AssistantResponse(
            thread_id=ctx.thread_id,
            status="answered",
            answer=answer,
            facts={"intent": "greeting"},
            filters_used={"merchant_id": merchant_id, "screen_id": ctx.page_context.screen_id},
            data_version={"as_of_date": _resolve_as_of_date(ctx), "rule_version": "b1-v1"},
            progress_events=tuple(events),
            telemetry=HarnessTelemetry(elapsed_ms=int((time.monotonic() - t0) * 1000)),
            disclaimer=disclaimer,
            model="deterministic-fast-path",
            fallback_used=False,
            suggested_questions=default_suggested_questions(
                actor_role=ctx.actor_role,
                locale=loc,
            ),
        )

    def _handle_rm_portfolio(
        self,
        ctx: AssistantQueryContext,
        events: list[ProgressEvent],
        prefix: str,
        t0: float,
        loc: Locale,
    ) -> AssistantResponse:
        disclaimer = _disclaimer(loc)
        # Strict aggregate-only RM guard: reject requests targeting an individual order detail
        if (
            ctx.explicit_reinvestigate
            or _ORDER_ID_RE.search(ctx.question)
            or ctx.page_context.order_id
            or (ctx.target_context and ctx.target_context.order_id)
        ):
            return AssistantResponse(
                thread_id=ctx.thread_id,
                status="denied",
                answer=(
                    "The RM perspective (SC-7) only allows aggregate metrics for assigned merchants "
                    "with vpbank_sharing enabled and does not expose order-level details."
                    if loc == "en"
                    else (
                        "Góc nhìn RM (SC-7) chỉ được xem chỉ số tổng hợp của các cửa hàng được phân công "
                        "và đã bật chia sẻ vpbank_sharing, không truy xuất chi tiết từng đơn hàng."
                    )
                ),
                filters_used={"actor_role": "rm_vpbank", "screen_id": "SC-7"},
                progress_events=tuple(events),
                disclaimer=disclaimer,
                model="deterministic-fast-path",
                fallback_used=False,
            )

        scope_ids = ctx.authorized_merchant_ids or (ctx.page_context.merchant_id,)
        portfolio = self._tools.get_rm_portfolio_summary(scope_ids)
        if loc == "en":
            summary_lines = [
                f"{m['merchant_id']}: {m['open_discrepancies']} open discrepancies, open exposure {format_vnd(m['open_exposure_vnd'])}"
                for m in portfolio[:5]
            ]
            answer = (
                f"{prefix}Authorized RM portfolio summary across {len(portfolio)} merchants: "
                + ("; ".join(summary_lines) if summary_lines else "no aggregate metrics available yet.")
            )
            nav_label = "Open RM Cashflow View (SC-7)"
        else:
            summary_lines = [
                f"{m['merchant_id']}: {m['open_discrepancies']} đơn lệch, sai lệch mở {format_vnd(m['open_exposure_vnd'])}"
                for m in portfolio[:5]
            ]
            answer = (
                f"{prefix}Tổng hợp danh mục {len(portfolio)} cửa hàng trong phạm vi RM được cấp quyền: "
                + ("; ".join(summary_lines) if summary_lines else "chưa có dữ liệu tổng hợp.")
            )
            nav_label = "Mở góc nhìn RM (SC-7)"

        ui_actions = self._safe_actions(
            [UiAction(type="navigate", label=nav_label, params={"screen_id": "SC-7"})]
        )
        return AssistantResponse(
            thread_id=ctx.thread_id,
            status="answered",
            answer=mask_output_text(answer, allowlist=scope_ids),
            facts={"portfolio": portfolio, "merchant_count": len(portfolio)},
            filters_used={"actor_role": "rm_vpbank", "authorized_merchants": list(scope_ids)},
            ui_actions=ui_actions,
            data_version={"as_of_date": _resolve_as_of_date(ctx), "rule_version": "b1-v1"},
            progress_events=tuple(events),
            telemetry=HarnessTelemetry(tool_calls=1, elapsed_ms=int((time.monotonic() - t0) * 1000)),
            disclaimer=disclaimer,
            model="deterministic-fast-path",
            fallback_used=False,
        )

    def _handle_reinvestigate(
        self,
        ctx: AssistantQueryContext,
        events: list[ProgressEvent],
        prefix: str,
        t0: float,
        loc: Locale,
        *,
        deadline: float | None = None,
    ) -> AssistantResponse:
        disclaimer = _disclaimer(loc)
        merchant_id = ctx.page_context.merchant_id
        order_id = _resolve_target_order_id(ctx)
        if not order_id:
            return AssistantResponse(
                thread_id=ctx.thread_id,
                status="needs_clarification",
                answer=(
                    "Which order ID should System 2 Multi-Agent reinvestigate?"
                    if loc == "en"
                    else "Bạn muốn chạy phiên điều tra lại (System 2 Multi-Agent) cho mã đơn hàng nào?"
                ),
                filters_used={"merchant_id": merchant_id},
                progress_events=tuple(events),
                disclaimer=disclaimer,
                model="deterministic-fast-path",
            )

        effective_deadline = deadline if deadline is not None else self._harness.start_deadline()
        remaining = min(max(self._harness.remaining(effective_deadline), 0.5), 25.0)
        report = self._investigator.investigate(
            merchant_id=merchant_id,
            order_id=order_id,
            question=ctx.question,
            as_of_date=ctx.page_context.as_of_date,
            timeout_seconds=remaining,
        )
        self._record_investigation(report.investigation_id, merchant_id, report)

        status: Any = "needs_review" if report.status in ("needs_review", "discrepancy_found") else "answered"
        all_events = tuple([*events, *report.progress_events])
        ev_refs = tuple(dict.fromkeys(eid for eid in report.evidence_refs if eid))
        ui_actions = self._safe_actions(
            [
                UiAction(
                    type="open_order",
                    label=f"Open order {order_id}" if loc == "en" else f"Mở chi tiết đơn {order_id}",
                    params={"screen_id": "SC-3", "merchant_id": merchant_id, "order_id": order_id},
                ),
                UiAction(
                    type="highlight_evidence",
                    label="Highlight investigation evidence" if loc == "en" else "Đánh dấu chứng từ điều tra",
                    params={"order_id": order_id, "evidence_ids": list(ev_refs[:8])},
                ),
            ]
        )

        proof_facts = [
            {
                "metric_name": p.metric_name,
                "backend_value_vnd": p.backend_value_vnd,
                "recomputed_value_vnd": p.recomputed_value_vnd,
                "delta_vnd": p.delta_vnd,
                "snapshot_id": p.snapshot_id,
                "evidence_ids": list(p.evidence_ids),
                "verified_by_code": p.verified_by_code,
                "note": p.note,
            }
            for p in report.proofs
        ]

        if loc == "en":
            raw_answer = (
                f"{prefix}System 2 reinvestigation result for {order_id} (consensus {report.consensus_ratio}, "
                f"status: {report.status}): verified across {len(report.evidence_refs)} evidence records "
                f"on read-only snapshot {report.snapshot_id}. "
                + (
                    f"Missing evidence ({len(report.missing_evidence)}): please attach provider confirmation before human approval."
                    if report.missing_evidence
                    else "Next step: review the Shadow-Ledger proofs and submit for human approval."
                )
            )
            fallback_answer = (
                f"{prefix}System 2 reinvestigation for {order_id} completed ({report.consensus_ratio}). "
                "Please review evidence records manually before any approval."
            )
        else:
            raw_answer = (
                f"{prefix}Kết quả điều tra System 2 cho {order_id} ({report.consensus_ratio}): "
                f"{report.summary} Bước tiếp theo: {report.recommended_next_step}"
            )
            fallback_answer = (
                f"{prefix}Phiên điều tra System 2 cho {order_id} đã hoàn tất ({report.consensus_ratio}). "
                "Vui lòng kiểm tra chứng từ đối soát trước khi trình người phụ trách phê duyệt."
            )

        final_answer, fb_used = self._finalize_answer(
            raw_answer,
            locale=loc,
            fallback_answer=fallback_answer,
            allowlist=(merchant_id, order_id, *ev_refs),
        )
        return AssistantResponse(
            thread_id=ctx.thread_id,
            status=status,
            answer=final_answer,
            facts={
                "order_id": order_id,
                "investigation_status": report.status,
                "consensus_ratio": report.consensus_ratio,
                "proofs": proof_facts,
                "missing_evidence": list(report.missing_evidence),
            },
            filters_used={"merchant_id": merchant_id, "order_id": order_id, "mode": ctx.page_context.mode},
            evidence_refs=ev_refs,
            ui_actions=ui_actions,
            data_version={
                "snapshot_id": report.snapshot_id,
                "as_of_date": report.as_of_date,
                "rule_version": report.rule_version,
            },
            investigation_id=report.investigation_id,
            investigation_report=report,
            progress_events=all_events,
            telemetry=report.telemetry,
            disclaimer=disclaimer,
            model=self._harness.effective_slow_model(),
            fallback_used=fb_used,
        )

    def _handle_case_stats(
        self,
        ctx: AssistantQueryContext,
        events: list[ProgressEvent],
        prefix: str,
        t0: float,
        loc: Locale,
    ) -> AssistantResponse:
        disclaimer = _disclaimer(loc)
        merchant_id = ctx.page_context.merchant_id
        as_of_date = _resolve_as_of_date(ctx)
        p_from, p_to = _extract_period(ctx, as_of_date=as_of_date)
        if (not p_from or not p_to) and _has_period_attempt(ctx):
            return AssistantResponse(
                thread_id=ctx.thread_id,
                status="needs_clarification",
                answer=(
                    f"{prefix}Invalid date range provided. Please specify valid calendar dates with start date <= end date."
                    if loc == "en"
                    else f"{prefix}Khoảng thời gian không hợp lệ (ngày không tồn tại hoặc ngày bắt đầu lớn hơn ngày kết thúc). Vui lòng nhập lại."
                ),
                filters_used={"merchant_id": merchant_id},
                data_version={"as_of_date": as_of_date, "rule_version": "b1-v1"},
                progress_events=tuple(events),
                disclaimer=disclaimer,
                model="deterministic-fast-path",
            )
        unresolved_range = (not p_from or not p_to) and _has_unresolved_time_range(
            ctx.question, as_of_date=as_of_date
        )
        if not p_from or not p_to:
            p_from, p_to = "2026-11-01", "2026-11-30"
        period_text = _format_period_range(p_from, p_to)
        unresolved_note = (
            _unresolved_range_note(
                loc,
                f"default period {period_text}" if loc == "en" else f"kỳ mặc định {period_text}",
            )
            if unresolved_range
            else ""
        )

        tc = ctx.target_context
        stats = self._tools.get_case_stats(
            merchant_id,
            period_from=p_from,
            period_to=p_to,
            channel_code=tc.channel_code if tc else None,
            root_cause_code=tc.root_cause_code if tc else None,
            owner_team=tc.owner_team if tc else None,
            mode=ctx.page_context.mode,
        )

        ui_actions = self._safe_actions(
            [
                UiAction(
                    type="navigate",
                    label="Open Discrepancy Orders (SC-2)" if loc == "en" else "Mở Danh sách đơn lệch (SC-2)",
                    params={"screen_id": "SC-2", "merchant_id": merchant_id},
                ),
                UiAction(
                    type="apply_filter",
                    label=f"Filter period {period_text}" if loc == "en" else f"Lọc kỳ {period_text}",
                    params={"screen_id": "SC-2", "period_from": p_from, "period_to": p_to},
                ),
            ]
        )

        if not stats.coverage_sufficient:
            return AssistantResponse(
                thread_id=ctx.thread_id,
                status="needs_review",
                answer=(
                    f"{prefix}{unresolved_note}Insufficient case lifecycle history for merchant {merchant_id} "
                    f"(period {period_text}, timezone +07:00)."
                    if loc == "en"
                    else f"{prefix}{unresolved_note}{stats.coverage_note} (Kỳ {period_text}, múi giờ +07:00)."
                ),
                facts={
                    "period_from": p_from,
                    "period_to": p_to,
                    "timezone": stats.timezone,
                    "coverage_sufficient": False,
                    "new_created": None,
                    "resolved": None,
                    "open_at_end": None,
                },
                filters_used=stats.filters_applied,
                ui_actions=ui_actions,
                data_version={"as_of_date": _resolve_as_of_date(ctx), "rule_version": "b1-v1"},
                progress_events=tuple(events),
                telemetry=HarnessTelemetry(tool_calls=1, elapsed_ms=int((time.monotonic() - t0) * 1000)),
                disclaimer=disclaimer,
                model="deterministic-fast-path",
            )

        if loc == "en":
            answer = (
                f"{prefix}{unresolved_note}Case lifecycle stats for merchant {merchant_id} (period {period_text}, +07:00): "
                f"{stats.new_created} newly created, {stats.resolved} resolved (Closed), "
                f"and {stats.open_at_end} still open at period end."
            )
        else:
            answer = (
                f"{prefix}{unresolved_note}Thống kê vòng đời hồ sơ cửa hàng {merchant_id} (kỳ {period_text}, +07:00): "
                f"{stats.new_created} hồ sơ mới tạo, {stats.resolved} hồ sơ đã giải quyết (Đã đóng), "
                f"và {stats.open_at_end} hồ sơ còn mở cuối kỳ."
            )
        return AssistantResponse(
            thread_id=ctx.thread_id,
            status="answered",
            answer=answer,
            facts={
                "period_from": p_from,
                "period_to": p_to,
                "timezone": stats.timezone,
                "coverage_sufficient": True,
                "new_created": stats.new_created,
                "resolved": stats.resolved,
                "open_at_end": stats.open_at_end,
            },
            filters_used=stats.filters_applied,
            ui_actions=ui_actions,
            data_version={"as_of_date": _resolve_as_of_date(ctx), "rule_version": "b1-v1"},
            progress_events=tuple(events),
            telemetry=HarnessTelemetry(tool_calls=1, elapsed_ms=int((time.monotonic() - t0) * 1000)),
            disclaimer=disclaimer,
            model="deterministic-fast-path",
        )

    def _handle_approval_status(
        self,
        ctx: AssistantQueryContext,
        events: list[ProgressEvent],
        prefix: str,
        t0: float,
        loc: Locale,
    ) -> AssistantResponse:
        disclaimer = _disclaimer(loc)
        merchant_id = ctx.page_context.merchant_id
        order_id = _resolve_target_order_id(ctx)
        if not order_id:
            return AssistantResponse(
                thread_id=ctx.thread_id,
                status="needs_clarification",
                answer=(
                    "Which order ID would you like to check approval status for?"
                    if loc == "en"
                    else "Bạn muốn kiểm tra trạng thái phê duyệt cho mã đơn hàng nào?"
                ),
                filters_used={"merchant_id": merchant_id},
                progress_events=tuple(events),
                disclaimer=disclaimer,
                model="deterministic-fast-path",
            )
        info = self._tools.get_approval_status(merchant_id, order_id)
        if info is None:
            return AssistantResponse(
                thread_id=ctx.thread_id,
                status="needs_review",
                answer=(
                    f"Order {order_id} was not found in merchant {merchant_id}."
                    if loc == "en"
                    else f"Không tìm thấy đơn {order_id} trong phạm vi cửa hàng {merchant_id}."
                ),
                filters_used={"merchant_id": merchant_id, "order_id": order_id},
                progress_events=tuple(events),
                disclaimer=disclaimer,
                model="deterministic-fast-path",
            )
        level = info["approval_level"]
        reasons_str = "; ".join(info["reasons"])
        if loc == "en":
            answer = (
                f"{prefix}Order {order_id} requires approval level {level} "
                f"(status: {_approval_label(str(info.get('approval_status', 'NONE')), 'en')})."
                if level > 0
                else f"{prefix}Order {order_id} does not require approval."
            )
            nav_label = "Open Approval Queue (SC-4)"
        else:
            answer = (
                f"{prefix}Đơn {order_id} yêu cầu duyệt cấp {level} ({reasons_str})."
                if level > 0
                else f"{prefix}Đơn {order_id} không cần phê duyệt ({reasons_str})."
            )
            nav_label = "Mở Hàng chờ duyệt (SC-4)"
        ui_actions = self._safe_actions(
            [
                UiAction(
                    type="navigate",
                    label=nav_label,
                    params={"screen_id": "SC-4", "merchant_id": merchant_id, "order_id": order_id},
                )
            ]
        )
        return AssistantResponse(
            thread_id=ctx.thread_id,
            status="answered",
            answer=answer,
            facts=info,
            filters_used={"merchant_id": merchant_id, "order_id": order_id},
            ui_actions=ui_actions,
            progress_events=tuple(events),
            telemetry=HarnessTelemetry(tool_calls=1, elapsed_ms=int((time.monotonic() - t0) * 1000)),
            disclaimer=disclaimer,
            model="deterministic-fast-path",
        )

    def _handle_prefill_draft(
        self,
        ctx: AssistantQueryContext,
        events: list[ProgressEvent],
        prefix: str,
        t0: float,
        loc: Locale,
        *,
        draft_type_override: DraftType | None = None,
    ) -> AssistantResponse:
        disclaimer = _disclaimer(loc)
        merchant_id = ctx.page_context.merchant_id
        order_id = _resolve_target_order_id(ctx)
        if not order_id:
            return AssistantResponse(
                thread_id=ctx.thread_id,
                status="needs_clarification",
                answer=(
                    "Which order ID would you like to prefill an advisory draft for?"
                    if loc == "en"
                    else "Bạn muốn điền sẵn bản nháp xử lý cho mã đơn hàng nào?"
                ),
                filters_used={"merchant_id": merchant_id},
                progress_events=tuple(events),
                disclaimer=disclaimer,
                model="deterministic-fast-path",
            )
        order = self._tools.get_order_context(merchant_id, order_id)
        if order is None:
            return AssistantResponse(
                thread_id=ctx.thread_id,
                status="needs_review",
                answer=(
                    f"Order {order_id} was not found under merchant {merchant_id}."
                    if loc == "en"
                    else f"Không tìm thấy đơn {order_id} thuộc cửa hàng {merchant_id}."
                ),
                filters_used={"merchant_id": merchant_id, "order_id": order_id},
                progress_events=tuple(events),
                disclaimer=disclaimer,
                model="deterministic-fast-path",
            )

        draft_type = (
            draft_type_override
            if draft_type_override is not None
            else _detect_draft_type(ctx.question, order.open_exposure_vnd, order.changes_books)
        )
        lock_reason = check_draft_allowed(order, draft_type)
        if lock_reason is not None:
            loc_reason = (
                _lock_reason_en(
                    order.root_cause_code,
                    draft_type,
                    order.open_exposure_vnd,
                    order.changes_books,
                )
                if loc == "en"
                else lock_reason
            )
            return AssistantResponse(
                thread_id=ctx.thread_id,
                status="denied",
                answer=(
                    f"{prefix}Cannot create '{draft_type}' draft for {order_id}: {loc_reason}"
                    if loc == "en"
                    else f"{prefix}Không thể tạo bản nháp '{draft_type}' cho {order_id}: {lock_reason}"
                ),
                facts={"order_id": order_id, "draft_type": draft_type, "lock_reason": loc_reason},
                filters_used={"merchant_id": merchant_id, "order_id": order_id},
                progress_events=tuple(events),
                disclaimer=disclaimer,
                model="deterministic-fast-path",
            )

        draft = self._order_advisor.generate_draft(order, draft_type)
        ev_ids = _unique_evidence_ids(order)
        draft_content = _dedupe_evidence_list_in_text(draft.content, order)
        ui_actions = self._safe_actions(
            [
                UiAction(
                    type="open_order",
                    label=f"Open order {order_id}" if loc == "en" else f"Mở đơn {order_id}",
                    params={"screen_id": "SC-3", "merchant_id": merchant_id, "order_id": order_id},
                ),
                UiAction(
                    type="prefill_draft",
                    label=(
                        f"Prefill {draft_type} draft (for human review)"
                        if loc == "en"
                        else f"Điền sẵn bản nháp {draft_type} (chờ duyệt)"
                    ),
                    params={
                        "order_id": order_id,
                        "draft_type": draft_type,
                        "content": draft_content,
                    },
                    requires_confirm=True,
                ),
            ]
        )
        answer = (
            f"{prefix}Prepared an advisory '{draft_type}' draft for {order_id} ready for your review "
            "before manual submission (DOSANA never executes refunds, claims, or ledger entries automatically)."
            if loc == "en"
            else (
                f"{prefix}Đã chuẩn bị bản nháp '{draft_type}' cho {order_id} và sẵn sàng điền vào biểu mẫu "
                "để bạn kiểm tra trước khi trình duyệt (hệ thống không tự gửi/hoàn tiền)."
            )
        )
        return AssistantResponse(
            thread_id=ctx.thread_id,
            status="answered",
            answer=answer,
            facts={
                "order_id": order_id,
                "draft_type": draft_type,
                "draft_content": draft_content,
                "approval_level": order.approval_level,
            },
            filters_used={"merchant_id": merchant_id, "order_id": order_id},
            evidence_refs=ev_ids,
            ui_actions=ui_actions,
            progress_events=tuple(events),
            telemetry=HarnessTelemetry(tool_calls=2, elapsed_ms=int((time.monotonic() - t0) * 1000)),
            disclaimer=disclaimer,
            model=draft.model,
            fallback_used=draft.fallback_used,
        )

    def _handle_vpbank_advisory(
        self,
        ctx: AssistantQueryContext,
        events: list[ProgressEvent],
        prefix: str,
        t0: float,
        loc: Locale,
    ) -> AssistantResponse:
        disclaimer = _disclaimer(loc)
        merchant_id = ctx.page_context.merchant_id
        evals = self._tools.get_channel_evaluations(merchant_id)
        if not evals:
            chunks = self._rag.retrieve("vpbank_official", query=ctx.question, top_k=2)
            answer = (
                f"{prefix}VPBank official fee schedule effective 01/08/2026 (excl. VAT) — see SC-5 for channel breakdown and published fee notes."
                if loc == "en"
                else (
                    f"{prefix}Thông tin biểu phí VPBank hiệu lực 01/08/2026 (chưa VAT): "
                    + " | ".join(c.content for c in chunks)
                )
            )
            return AssistantResponse(
                thread_id=ctx.thread_id,
                status="answered",
                answer=answer,
                facts={"effective_date": "2026-08-01", "criteria_count": 7},
                filters_used={"merchant_id": merchant_id, "screen_id": "SC-5"},
                evidence_refs=tuple(c.doc_id for c in chunks),
                ui_actions=self._safe_actions(
                    [
                        UiAction(
                            type="navigate",
                            label=(
                                "Open Channel & VPBank Advisory (SC-5)"
                                if loc == "en"
                                else "Mở Đề xuất kênh & VPBank (SC-5)"
                            ),
                            params={"screen_id": "SC-5", "merchant_id": merchant_id},
                        )
                    ]
                ),
                progress_events=tuple(events),
                disclaimer=disclaimer,
                model="deterministic-fast-path",
            )

        adv = self._vpbank_advisor.advise_merchant_channels(
            VpbankAdvisoryRequestContext(
                merchant_id=merchant_id,
                business_type="sme",
                channels=tuple(evals),
                consent=ctx.consent,
            )
        )
        if loc == "en":
            lines = [
                f"{r.channel_code}: {r.recommended_service or 'Evidence-only support'}"
                for r in adv.recommendations
            ]
            raw_answer = (
                f"{prefix}7-criteria BRD v1.1 channel assessment (VPBank fee schedule effective 01/08/2026, excl. VAT): "
                + "; ".join(lines)
                + ". Open SC-5 to inspect detailed fee terms and scope notes."
            )
            fallback_answer = (
                f"{prefix}Channel advisory for {merchant_id} is ready in SC-5 based on the VPBank fee schedule effective 01/08/2026 (excl. VAT)."
            )
            nav_label = "Open Channel & VPBank Advisory (SC-5)"
        else:
            lines = [
                f"{r.channel_code}: {r.recommended_service or 'Chỉ hỗ trợ gói bằng chứng'} — {r.reason}"
                for r in adv.recommendations
            ]
            raw_answer = (
                f"{prefix}Đánh giá theo 7 tiêu chí BRD v1.1 (biểu phí VPBank hiệu lực 01/08/2026, chưa VAT): "
                + " ".join(lines)
            )
            fallback_answer = (
                f"{prefix}Đánh giá kênh thanh toán cho {merchant_id} đã sẵn sàng tại màn hình SC-5 theo biểu phí VPBank hiệu lực 01/08/2026 (chưa VAT)."
            )
            nav_label = "Mở màn hình Đề xuất kênh & VPBank (SC-5)"

        final_answer, fb_used = self._finalize_answer(
            raw_answer,
            locale=loc,
            fallback_answer=fallback_answer,
            allowlist=(merchant_id,),
            fallback_used=adv.fallback_used,
        )
        ui_actions = self._safe_actions(
            [
                UiAction(
                    type="navigate",
                    label=nav_label,
                    params={"screen_id": "SC-5", "merchant_id": merchant_id},
                )
            ]
        )
        return AssistantResponse(
            thread_id=ctx.thread_id,
            status="answered",
            answer=final_answer,
            facts={
                "merchant_id": merchant_id,
                "criteria_count": 7,
                "effective_date": "2026-08-01",
                "recommendations": [
                    {
                        "channel_code": r.channel_code,
                        "recommendation_mode": r.recommendation_mode,
                        "recommended_service": r.recommended_service,
                        "fee_text": r.fee_text,
                        "settlement_time_text": r.settlement_time_text,
                    }
                    for r in adv.recommendations
                ],
            },
            filters_used={"merchant_id": merchant_id, "screen_id": "SC-5"},
            ui_actions=ui_actions,
            progress_events=tuple(events),
            telemetry=HarnessTelemetry(tool_calls=2, elapsed_ms=int((time.monotonic() - t0) * 1000)),
            disclaimer=disclaimer,
            model=adv.model,
            fallback_used=fb_used,
        )

    def _handle_consent_guide(
        self,
        ctx: AssistantQueryContext,
        events: list[ProgressEvent],
        prefix: str,
        t0: float,
        loc: Locale,
    ) -> AssistantResponse:
        disclaimer = _disclaimer(loc)
        merchant_id = ctx.page_context.merchant_id
        if loc == "en":
            answer = (
                f"{prefix}If VPBank data sharing (vpbank_sharing=false) is disabled, VPBank RMs cannot view "
                "your cashflow health summary or aggregate metrics (the backend enforces HTTP 403 fail-closed). "
                "You can still enable ai_explanation separately for internal reconciliation assistance."
            )
            nav_label = "Open Consent & Audit Management (SC-6)"
        else:
            answer = (
                f"{prefix}Nếu tắt chia sẻ dữ liệu (vpbank_sharing=false), RM VPBank sẽ không xem được "
                "báo cáo sức khỏe dòng tiền hay chỉ số tổng hợp của cửa hàng (hệ thống chặn 403 fail-closed). "
                "Bạn vẫn có thể bật riêng ai_explanation để dùng trợ lý đối soát nội bộ."
            )
            nav_label = "Mở quản lý Đồng ý chia sẻ (SC-6)"
        ui_actions = self._safe_actions(
            [
                UiAction(
                    type="navigate",
                    label=nav_label,
                    params={"screen_id": "SC-6", "merchant_id": merchant_id},
                )
            ]
        )
        return AssistantResponse(
            thread_id=ctx.thread_id,
            status="answered",
            answer=answer,
            facts={
                "consent_ai_granted": resolve_ai_consent(ctx.consent),
                "consent_vpbank_granted": resolve_bank_consent(ctx.consent),
            },
            filters_used={"merchant_id": merchant_id, "screen_id": "SC-6"},
            ui_actions=ui_actions,
            progress_events=tuple(events),
            telemetry=HarnessTelemetry(elapsed_ms=int((time.monotonic() - t0) * 1000)),
            disclaimer=disclaimer,
            model="deterministic-fast-path",
        )

    def _handle_anomaly_query(
        self,
        ctx: AssistantQueryContext,
        events: list[ProgressEvent],
        prefix: str,
        t0: float,
        loc: Locale,
        *,
        priority_override: str | None = None,
        approval_status_override: str | None = None,
    ) -> AssistantResponse:
        disclaimer = _disclaimer(loc)
        merchant_id = ctx.page_context.merchant_id
        ctx_as_of_date = _resolve_as_of_date(ctx)
        p_from, p_to = _extract_period(ctx, as_of_date=ctx_as_of_date)
        if (not p_from or not p_to) and _has_period_attempt(ctx):
            return AssistantResponse(
                thread_id=ctx.thread_id,
                status="needs_clarification",
                answer=(
                    f"{prefix}Invalid date range provided. Please specify valid calendar dates with start date <= end date."
                    if loc == "en"
                    else f"{prefix}Khoảng thời gian không hợp lệ (ngày không tồn tại hoặc ngày bắt đầu lớn hơn ngày kết thúc). Vui lòng nhập lại."
                ),
                filters_used={"merchant_id": merchant_id, "only_anomalies": True},
                data_version={"as_of_date": ctx_as_of_date, "rule_version": "b1-v1"},
                progress_events=tuple(events),
                disclaimer=disclaimer,
                model="deterministic-fast-path",
            )
        extracted = _extract_anomaly_filters(ctx)
        channel_code = extracted["channel_code"]
        root_cause_code = extracted["root_cause_code"]
        norm_prio = priority_override.strip().upper() if priority_override else None
        priority = norm_prio if norm_prio in ("P1", "P2", "P3") else extracted["priority"]
        norm_ap = approval_status_override.strip().upper() if approval_status_override else None
        approval_status = (
            norm_ap
            if norm_ap in ("PROPOSED", "PENDING_APPROVAL", "APPROVED", "REJECTED")
            else extracted["approval_status"]
        )

        unresolved_range = (not p_from or not p_to) and _has_unresolved_time_range(
            ctx.question, as_of_date=ctx_as_of_date
        )
        period_text = _format_period_range(p_from, p_to) if (p_from and p_to) else ""

        summary = self._tools.get_anomaly_summary(
            merchant_id,
            channel_code=channel_code,
            root_cause_code=root_cause_code,
            priority=priority,
            approval_status=approval_status,
            period_from=p_from,
            period_to=p_to,
        )
        as_of_date = _resolve_as_of_date(ctx, summary)
        unresolved_note = (
            _unresolved_range_note(
                loc,
                f"the full available period (as of {_format_vn_date(as_of_date)})"
                if loc == "en"
                else f"toàn kỳ dữ liệu (tính đến {_format_vn_date(as_of_date)})",
            )
            if unresolved_range
            else ""
        )
        if summary is None:
            period_suffix = (
                (f" for period {period_text}" if loc == "en" else f" trong kỳ {period_text}")
                if period_text
                else ""
            )
            return AssistantResponse(
                thread_id=ctx.thread_id,
                status="needs_review",
                answer=(
                    f"{prefix}{unresolved_note}No reconciliation data is available to summarize anomalies for merchant {merchant_id}{period_suffix}."
                    if loc == "en"
                    else (
                        f"{prefix}{unresolved_note}Chưa có dữ liệu đối soát để thống kê giao dịch bất thường "
                        f"cho cửa hàng {merchant_id}{period_suffix}."
                    )
                ),
                filters_used={"merchant_id": merchant_id, "only_anomalies": True},
                data_version={"as_of_date": as_of_date, "rule_version": "b1-v1"},
                progress_events=tuple(events),
                telemetry=HarnessTelemetry(tool_calls=1, elapsed_ms=int((time.monotonic() - t0) * 1000)),
                disclaimer=disclaimer,
                model="deterministic-fast-path",
            )

        total_anomalies = int(summary["total_anomalies"])
        total_orders = int(summary["total_orders"])
        in_transit_excluded = int(summary["in_transit_excluded"])
        total_exposure = int(summary["total_open_exposure_vnd"])
        by_priority: dict[str, dict[str, int]] = summary["by_priority"]
        by_root_cause: list[dict[str, Any]] = summary["by_root_cause"]

        filter_desc_parts: list[str] = []
        if priority:
            filter_desc_parts.append(f"priority {priority}" if loc == "en" else f"mức ưu tiên {priority}")
        if channel_code:
            filter_desc_parts.append(f"channel {channel_code}" if loc == "en" else f"kênh {channel_code}")
        if root_cause_code:
            rc_label = _rc_label(root_cause_code, loc)
            filter_desc_parts.append(f"root cause {rc_label}" if loc == "en" else f"nguyên nhân {rc_label}")
        if approval_status:
            ap_label = _approval_label(approval_status, loc)
            filter_desc_parts.append(
                f"approval status {ap_label}" if loc == "en" else f"trạng thái duyệt {ap_label}"
            )
        if period_text:
            filter_desc_parts.append(f"period {period_text}" if loc == "en" else f"kỳ {period_text}")
        elif not unresolved_note:
            filter_desc_parts.append(_whole_period_label(loc, as_of_date))
        scope_desc = f" ({', '.join(filter_desc_parts)})" if filter_desc_parts else ""

        if loc == "en":
            if total_anomalies == 0:
                answer = (
                    f"{prefix}{unresolved_note}Merchant {merchant_id} currently has 0 anomalous transactions{scope_desc} "
                    f"out of {total_orders} orders (excluding matched orders and "
                    f"{in_transit_excluded} in-transit orders within SLA)."
                )
            else:
                priority_bits = [
                    f"{prio}: {info['count']} orders ({format_vnd(int(info['open_exposure_vnd']))})"
                    for prio, info in by_priority.items()
                ]
                top_rc_bits = [
                    f"{_rc_label(str(item['root_cause_code']), 'en')} "
                    f"({item['count']} orders, {format_vnd(int(item['open_exposure_vnd']))})"
                    for item in by_root_cause[:3]
                ]
                answer = (
                    f"{prefix}{unresolved_note}Merchant {merchant_id} has {total_anomalies} anomalous transactions{scope_desc} "
                    f"out of {total_orders} orders (excluding matched orders and {in_transit_excluded} in-transit orders), "
                    f"with net open exposure of {format_vnd(total_exposure)}."
                )
                if priority_bits:
                    answer += f" By priority: {'; '.join(priority_bits)}."
                if top_rc_bits:
                    answer += f" Top root causes: {', '.join(top_rc_bits)}."
        else:
            if total_anomalies == 0:
                answer = (
                    f"{prefix}{unresolved_note}Cửa hàng {merchant_id} hiện ghi nhận 0 giao dịch bất thường{scope_desc} "
                    f"trong tổng số {total_orders} đơn (đã loại trừ đơn khớp và "
                    f"{in_transit_excluded} đơn đang trong hạn quyết toán)."
                )
            else:
                priority_bits = [
                    f"{prio}: {info['count']} đơn ({format_vnd(int(info['open_exposure_vnd']))})"
                    for prio, info in by_priority.items()
                ]
                top_rc_bits = [
                    f"{_rc_label(str(item['root_cause_code']), 'vi')} "
                    f"({item['count']} đơn, {format_vnd(int(item['open_exposure_vnd']))})"
                    for item in by_root_cause[:3]
                ]
                answer = (
                    f"{prefix}{unresolved_note}Cửa hàng {merchant_id} có {total_anomalies} giao dịch bất thường{scope_desc} "
                    f"trên tổng {total_orders} đơn (không tính đơn khớp và {in_transit_excluded} đơn đang trong hạn quyết toán), "
                    f"tổng sai lệch mở ròng {format_vnd(total_exposure)}."
                )
                if priority_bits:
                    answer += f" Phân theo ưu tiên: {'; '.join(priority_bits)}."
                if top_rc_bits:
                    answer += f" Nguyên nhân nổi bật: {', '.join(top_rc_bits)}."

        filter_params: dict[str, Any] = {
            "screen_id": "SC-2",
            "merchant_id": merchant_id,
            "only_anomalies": True,
        }
        if channel_code:
            filter_params["channel_code"] = channel_code
        if root_cause_code:
            filter_params["root_cause_code"] = root_cause_code
        if priority:
            filter_params["priority"] = priority
        if approval_status:
            filter_params["approval_status"] = approval_status
        if p_from and p_to:
            filter_params["period_from"] = p_from
            filter_params["period_to"] = p_to

        filter_label_parts = ["Anomalies only" if loc == "en" else "Chỉ đơn bất thường"]
        if priority:
            filter_label_parts.append(priority)
        if channel_code:
            filter_label_parts.append(channel_code)
        if root_cause_code:
            filter_label_parts.append(_rc_label(root_cause_code, loc))
        if approval_status:
            filter_label_parts.append(_approval_label(approval_status, loc))
        if period_text:
            filter_label_parts.append(period_text)

        ui_actions = self._safe_actions(
            [
                UiAction(
                    type="apply_filter",
                    label=(
                        f"Filter orders: {' · '.join(filter_label_parts)}"
                        if loc == "en"
                        else f"Lọc đơn: {' · '.join(filter_label_parts)}"
                    ),
                    params=filter_params,
                ),
            ]
        )

        return AssistantResponse(
            thread_id=ctx.thread_id,
            status="answered",
            answer=mask_output_text(answer, allowlist=[merchant_id]),
            facts={
                "merchant_id": merchant_id,
                "total_orders": total_orders,
                "total_anomalies": total_anomalies,
                "in_transit_excluded": in_transit_excluded,
                "total_open_exposure_vnd": total_exposure,
                "total_abs_exposure_vnd": int(summary["total_abs_exposure_vnd"]),
                "overpaid_count": int(summary["overpaid_count"]),
                "underpaid_count": int(summary["underpaid_count"]),
                "by_priority": by_priority,
                "by_root_cause": by_root_cause,
                "by_channel": summary["by_channel"],
            },
            filters_used={
                k: v
                for k, v in {
                    "merchant_id": merchant_id,
                    "channel_code": channel_code,
                    "root_cause_code": root_cause_code,
                    "priority": priority,
                    "approval_status": approval_status,
                    "only_anomalies": True,
                    "period_from": p_from,
                    "period_to": p_to,
                }.items()
                if v is not None
            },
            ui_actions=ui_actions,
            data_version={
                "as_of_date": _resolve_as_of_date(ctx, summary),
                "rule_version": str(summary.get("rule_version") or "b1-v1"),
            },
            progress_events=tuple(events),
            telemetry=HarnessTelemetry(tool_calls=1, elapsed_ms=int((time.monotonic() - t0) * 1000)),
            disclaimer=disclaimer,
            model="deterministic-fast-path",
            fallback_used=False,
        )

    def _handle_period_metrics(
        self,
        ctx: AssistantQueryContext,
        events: list[ProgressEvent],
        prefix: str,
        t0: float,
        loc: Locale,
    ) -> AssistantResponse:
        disclaimer = _disclaimer(loc)
        merchant_id = ctx.page_context.merchant_id
        as_of_date = _resolve_as_of_date(ctx)
        p_from, p_to = _extract_period(ctx, as_of_date=as_of_date)
        if (not p_from or not p_to) and _has_period_attempt(ctx):
            return AssistantResponse(
                thread_id=ctx.thread_id,
                status="needs_clarification",
                answer=(
                    f"{prefix}Invalid date range provided. Please specify valid calendar dates with start date <= end date."
                    if loc == "en"
                    else f"{prefix}Khoảng thời gian không hợp lệ (ngày không tồn tại hoặc ngày bắt đầu lớn hơn ngày kết thúc). Vui lòng nhập lại."
                ),
                filters_used={"merchant_id": merchant_id},
                data_version={"as_of_date": as_of_date, "rule_version": "b1-v1"},
                progress_events=tuple(events),
                disclaimer=disclaimer,
                model="deterministic-fast-path",
            )
        unresolved_range = (not p_from or not p_to) and _has_unresolved_time_range(
            ctx.question, as_of_date=as_of_date
        )
        period_text = _format_period_range(p_from, p_to) if (p_from and p_to) else ""

        channel = _extract_channel_code(ctx)
        metrics = self._tools.get_period_metrics(
            merchant_id, period_from=p_from, period_to=p_to, channel_code=channel
        )
        extra_summary = self._tools.get_anomaly_summary(
            merchant_id,
            channel_code=channel,
            period_from=p_from,
            period_to=p_to,
        )
        tool_calls = 2
        matched_vnd: int | None = None
        matched_orders: int | None = None
        in_transit_orders: int | None = None
        if isinstance(extra_summary, Mapping):
            as_of_date = _resolve_as_of_date(ctx, extra_summary)
            raw_matched_vnd = extra_summary.get("matched_vnd")
            if isinstance(raw_matched_vnd, int) and not isinstance(raw_matched_vnd, bool):
                matched_vnd = raw_matched_vnd
            raw_matched_orders = extra_summary.get("matched_orders")
            if isinstance(raw_matched_orders, int) and not isinstance(raw_matched_orders, bool):
                matched_orders = raw_matched_orders
            raw_transit_orders = extra_summary.get("in_transit_excluded")
            if isinstance(raw_transit_orders, int) and not isinstance(raw_transit_orders, bool):
                in_transit_orders = raw_transit_orders

        unresolved_note = (
            _unresolved_range_note(
                loc,
                f"the full available period (as of {_format_vn_date(as_of_date)})"
                if loc == "en"
                else f"toàn kỳ dữ liệu (tính đến {_format_vn_date(as_of_date)})",
            )
            if unresolved_range
            else ""
        )

        resolved_from = p_from if (p_from and p_to) else None
        resolved_to = p_to if (p_from and p_to) else None

        if metrics is None:
            scope_parts: list[str] = []
            if channel:
                scope_parts.append(f"channel {channel}" if loc == "en" else f"kênh {channel}")
            if period_text:
                scope_parts.append(f"period {period_text}" if loc == "en" else f"kỳ {period_text}")
            if loc == "en":
                scope_suffix = f" for {', '.join(scope_parts)}" if scope_parts else " in the requested scope"
                empty_answer = (
                    f"{prefix}{unresolved_note}No aggregate metrics are available for merchant "
                    f"{merchant_id}{scope_suffix}."
                )
            else:
                scope_suffix = f" cho {', '.join(scope_parts)}" if scope_parts else " trong phạm vi truy vấn"
                empty_answer = (
                    f"{prefix}{unresolved_note}Chưa có số liệu tổng hợp cho cửa hàng "
                    f"{merchant_id}{scope_suffix}."
                )
            return AssistantResponse(
                thread_id=ctx.thread_id,
                status="needs_review",
                answer=empty_answer,
                facts={
                    "matched_vnd": matched_vnd,
                    "matched_orders": matched_orders,
                    "in_transit_orders": in_transit_orders,
                    "period_from": resolved_from,
                    "period_to": resolved_to,
                    "channel_code": channel,
                },
                filters_used={"merchant_id": merchant_id, "period_from": p_from, "period_to": p_to, "channel_code": channel},
                data_version={"as_of_date": as_of_date, "rule_version": "b1-v1"},
                progress_events=tuple(events),
                telemetry=HarnessTelemetry(tool_calls=tool_calls, elapsed_ms=int((time.monotonic() - t0) * 1000)),
                disclaimer=disclaimer,
                model="deterministic-fast-path",
            )

        q_tokens = _tokenize(_prepare_question(ctx.question))
        asks_matched = _asks_matched_metric(q_tokens)
        asks_transit_count = _asks_in_transit_count(q_tokens)

        scope_bits: list[str] = []
        if channel:
            scope_bits.append(f"channel {channel}" if loc == "en" else f"kênh {channel}")
        if period_text:
            scope_bits.append(f"period {period_text}" if loc == "en" else f"kỳ {period_text}")
        elif not unresolved_note:
            scope_bits.append(_whole_period_label(loc, as_of_date))
        scope_clause = f" ({', '.join(scope_bits)})" if scope_bits else ""

        target_screen = "SC-7" if ctx.actor_role == "rm_vpbank" else "SC-1"
        if loc == "en":
            transit_clause = (
                f"in-transit {format_vnd(metrics.in_transit_vnd)} ({in_transit_orders} orders)"
                if asks_transit_count and in_transit_orders is not None
                else f"in-transit {format_vnd(metrics.in_transit_vnd)}"
            )
            matched_clause = ""
            if asks_matched and matched_vnd is not None:
                matched_order_bit = (
                    f" ({matched_orders} matched orders)" if matched_orders is not None else ""
                )
                matched_clause = f", matched amount {format_vnd(matched_vnd)}{matched_order_bit}"
            answer = (
                f"{prefix}{unresolved_note}Overview for merchant {merchant_id}{scope_clause}: "
                f"{metrics.total_orders} orders, GMV {format_vnd(metrics.gmv_vnd)}, "
                f"match rate {metrics.match_rate * 100:.1f}%{matched_clause}, "
                f"{transit_clause}, "
                f"open exposure {format_vnd(metrics.open_exposure_vnd)} ({metrics.open_discrepancies} discrepant orders)."
            )
            nav_label = (
                "Open RM Cashflow View (SC-7)"
                if target_screen == "SC-7"
                else "Open Cashflow Overview (SC-1)"
            )
        else:
            transit_clause = (
                f"tiền đang về {format_vnd(metrics.in_transit_vnd)} ({in_transit_orders} đơn đang về)"
                if asks_transit_count and in_transit_orders is not None
                else f"tiền đang về {format_vnd(metrics.in_transit_vnd)}"
            )
            matched_clause = ""
            if asks_matched and matched_vnd is not None:
                matched_order_bit = (
                    f" ({matched_orders} đơn khớp)" if matched_orders is not None else ""
                )
                matched_clause = f", tiền đã khớp {format_vnd(matched_vnd)}{matched_order_bit}"
            answer = (
                f"{prefix}{unresolved_note}Tổng quan cửa hàng {merchant_id}{scope_clause}: "
                f"{metrics.total_orders} đơn, GMV {format_vnd(metrics.gmv_vnd)}, "
                f"tỷ lệ khớp {metrics.match_rate * 100:.1f}%{matched_clause}, "
                f"{transit_clause}, "
                f"sai lệch mở {format_vnd(metrics.open_exposure_vnd)} ({metrics.open_discrepancies} đơn lệch)."
            )
            nav_label = (
                "Mở góc nhìn dòng tiền RM (SC-7)"
                if target_screen == "SC-7"
                else "Mở Tổng quan dòng tiền (SC-1)"
            )

        ui_actions = self._safe_actions(
            [
                UiAction(
                    type="navigate",
                    label=nav_label,
                    params={"screen_id": target_screen, "merchant_id": merchant_id},
                )
            ]
        )
        facts: dict[str, Any] = {
            "total_orders": metrics.total_orders,
            "gmv_vnd": metrics.gmv_vnd,
            "match_rate": metrics.match_rate,
            "open_exposure_vnd": metrics.open_exposure_vnd,
            "in_transit_vnd": metrics.in_transit_vnd,
            "open_discrepancies": metrics.open_discrepancies,
            "matched_vnd": matched_vnd,
            "matched_orders": matched_orders,
            "in_transit_orders": in_transit_orders,
            "period_from": resolved_from,
            "period_to": resolved_to,
            "channel_code": channel,
        }
        return AssistantResponse(
            thread_id=ctx.thread_id,
            status="answered",
            answer=answer,
            facts=facts,
            filters_used={"merchant_id": merchant_id, "period_from": p_from, "period_to": p_to, "channel_code": channel},
            ui_actions=ui_actions,
            data_version={"as_of_date": as_of_date, "rule_version": "b1-v1"},
            progress_events=tuple(events),
            telemetry=HarnessTelemetry(tool_calls=tool_calls, elapsed_ms=int((time.monotonic() - t0) * 1000)),
            disclaimer=disclaimer,
            model="deterministic-fast-path",
        )

    def _handle_order_explain(
        self,
        ctx: AssistantQueryContext,
        events: list[ProgressEvent],
        prefix: str,
        t0: float,
        loc: Locale,
    ) -> AssistantResponse:
        disclaimer = _disclaimer(loc)
        merchant_id = ctx.page_context.merchant_id
        order_id = _resolve_target_order_id(ctx)
        if not order_id:
            return AssistantResponse(
                thread_id=ctx.thread_id,
                status="needs_clarification",
                answer=(
                    "Which order ID are you asking about? Please provide an order ID (e.g. ORD-00373) or open Order Detail."
                    if loc == "en"
                    else "Bạn đang hỏi về mã đơn hàng nào? Hãy nêu mã đơn (vd. ORD-00373) hoặc mở trang Chi tiết đơn."
                ),
                filters_used={"merchant_id": merchant_id},
                progress_events=tuple(events),
                disclaimer=disclaimer,
                model="deterministic-fast-path",
            )

        order = self._tools.get_order_context(merchant_id, order_id)
        if order is None:
            return AssistantResponse(
                thread_id=ctx.thread_id,
                status="needs_review",
                answer=(
                    f"Order {order_id} was not found in merchant {merchant_id}."
                    if loc == "en"
                    else f"Không tìm thấy đơn {order_id} trong phạm vi cửa hàng {merchant_id}."
                ),
                filters_used={"merchant_id": merchant_id, "order_id": order_id},
                progress_events=tuple(events),
                disclaimer=disclaimer,
                model="deterministic-fast-path",
            )

        exp = self._order_advisor.explain_order(order)
        ev_ids = _unique_evidence_ids(order)
        actions = [
            UiAction(
                type="open_order",
                label=f"Open order detail {order_id}" if loc == "en" else f"Mở chi tiết đơn {order_id}",
                params={"screen_id": "SC-3", "merchant_id": merchant_id, "order_id": order_id},
            )
        ]
        if ev_ids:
            actions.append(
                UiAction(
                    type="highlight_evidence",
                    label="Inspect reconciliation evidence" if loc == "en" else "Xem chứng từ đối soát",
                    params={"order_id": order_id, "evidence_ids": list(ev_ids[:6])},
                )
            )

        rc_en = _rc_label(order.root_cause_code, "en")
        approval_note_en = (
            f"Approval level {order.approval_level} is required before execution."
            if order.approval_level > 0
            else "No approval action is required."
        )
        fallback_en = (
            f"{prefix}Order {order.order_id} ({order.channel_code}) is classified as '{rc_en}' "
            f"with open exposure {format_vnd(order.open_exposure_vnd)}. "
            f"Next step: inspect linked evidence records and submit for human review. {approval_note_en}"
        )
        fallback_vi = (
            f"{prefix}Đơn {order.order_id} ({order.channel_code}) có nguyên nhân '{_rc_label(order.root_cause_code, 'vi')}' "
            f"với sai lệch mở {format_vnd(order.open_exposure_vnd)}. "
            "Bước tiếp theo: kiểm tra chứng từ đối soát và trình người phụ trách phê duyệt."
        )

        raw_answer = (
            fallback_en
            if loc == "en"
            else _dedupe_evidence_list_in_text(
                f"{prefix}{exp.what_happened} {exp.why} Bước tiếp theo: {exp.next_step}",
                order,
            )
        )
        final_answer, fb_used = self._finalize_answer(
            raw_answer,
            locale=loc,
            fallback_answer=fallback_en if loc == "en" else fallback_vi,
            allowlist=(merchant_id, order_id, *ev_ids),
            approval_level=order.approval_level,
            fallback_used=exp.fallback_used,
        )
        return AssistantResponse(
            thread_id=ctx.thread_id,
            status="answered",
            answer=final_answer,
            facts={
                "order_id": order.order_id,
                "root_cause_code": order.root_cause_code,
                "open_exposure_vnd": order.open_exposure_vnd,
                "customer_payable_vnd": order.customer_payable_vnd,
                "approval_level": order.approval_level,
                "confidence": exp.confidence,
            },
            filters_used={"merchant_id": merchant_id, "order_id": order_id, "screen_id": ctx.page_context.screen_id},
            evidence_refs=ev_ids,
            ui_actions=self._safe_actions(actions),
            data_version={"as_of_date": _resolve_as_of_date(ctx), "rule_version": "b1-v1"},
            progress_events=tuple(events),
            telemetry=HarnessTelemetry(tool_calls=2, elapsed_ms=int((time.monotonic() - t0) * 1000)),
            disclaimer=disclaimer,
            model=exp.model,
            fallback_used=fb_used,
        )
