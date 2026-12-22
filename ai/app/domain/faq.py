"""Pure static bilingual FAQ catalog (app usage, root cause definitions, consent) — ZERO live numbers."""

from __future__ import annotations

import math
import re
from collections.abc import Sequence
from dataclasses import dataclass

from app.domain.models import ActorRole, Locale

USER_GUIDE_PROMPT_VI = "Hướng dẫn sử dụng"
USER_GUIDE_PROMPT_EN = "User guide"


def user_guide_prompt_for_locale(locale: Locale) -> str:
    return USER_GUIDE_PROMPT_EN if locale == "en" else USER_GUIDE_PROMPT_VI


def is_user_guide_prompt(text: str) -> bool:
    low = (text or "").strip().lower()
    return low in {
        "hướng dẫn sử dụng",
        "hướng dẫn sử dụng dosana",
        "hướng dẫn sử dụng dự án",
        "user guide",
        "dosana user guide",
    }

_ORDER_ID_RE = re.compile(r"\bORD-\d{5}\b", re.IGNORECASE)
_ISO_DATE_RE = re.compile(r"\b20\d{2}-\d{2}-\d{2}\b")
_VN_DATE_RE = re.compile(r"\b\d{1,2}/\d{1,2}(?:/20\d{2})?\b")
_TOKEN_RE = re.compile(r"[0-9a-zA-ZÀ-ỹ_]+")

# Signals that indicate the user wants live merchant/order data rather than a static FAQ answer.
_DATA_QUERY_SIGNALS: tuple[str, ...] = (
    "bao nhiêu",
    "how many",
    "how much",
    "are there",
    "do i have",
    "có đơn nào",
    "đơn nào",
    "xem đơn",
    "show ",
    "check ",
    "kiểm tra",
    "tình trạng",
    "sai lệch",
    "exposure",
    "tổng quan",
    "doanh thu",
    "revenue",
    "overview",
    "tổng số",
    "thống kê",
    "lọc ",
    "filter ",
    "danh sách",
    "list ",
    "đơn này",
    "this order",
    "kiểm tra lại",
    "điều tra lại",
    "reinvestigate",
    "soạn nháp",
    "điền sẵn",
    "bản nháp",
    "prepare draft",
    "prefill draft",
    "kỳ này",
    "tháng ",
    "quá hạn",
    "danh mục",
    "portfolio",
    "biểu phí",
    "fee schedule",
    "đề xuất kênh",
    "recommend",
)


@dataclass(frozen=True)
class FaqEntry:
    faq_id: str
    category: str
    sample_questions: tuple[str, ...]
    keywords: tuple[str, ...]
    answer_vi: str
    answer_en: str
    suggested_vi: tuple[str, ...]
    suggested_en: tuple[str, ...]
    screen_hint: str | None = None
    answer_rm_vi: str | None = None
    answer_rm_en: str | None = None


FAQ_ENTRIES: tuple[FaqEntry, ...] = (
    FaqEntry(
        faq_id="faq-app-usage",
        category="app_guide",
        sample_questions=(
            "Hướng dẫn sử dụng",
            "Hướng dẫn sử dụng dự án DOSANA",
            "Cách sử dụng DOSANA như thế nào?",
            "Hướng dẫn sử dụng ứng dụng DOSANA",
            "DOSANA làm được những gì?",
            "User guide",
            "How do I use DOSANA?",
            "What can DOSANA do?",
        ),
        keywords=(
            "hướng dẫn sử dụng dự án",
            "hướng dẫn sử dụng ứng dụng",
            "hướng dẫn sử dụng dosana",
            "hướng dẫn sử dụng hệ thống",
            "hướng dẫn cách dùng",
            "hướng dẫn sử dụng",
            "cách sử dụng dosana",
            "cách dùng dosana",
            "dosana làm được gì",
            "các chức năng của dosana",
            "các chức năng của dự án",
            "dosana user guide",
            "user guide",
            "how to use dosana",
            "how do i use dosana",
            "what can dosana do",
        ),
        answer_vi=(
            "Hướng dẫn sử dụng DOSANA (Trợ lý đối soát doanh thu & dòng tiền đa kênh — chỉ tư vấn, không tự thực thi):\n"
            "1. Tổng quan dòng tiền (SC-1): Xem doanh thu (GMV), tỷ lệ khớp, tiền đang về trong hạn (IN_TRANSIT), sai lệch mở và Tóm tắt chủ động hằng ngày (có nút gửi tóm tắt qua Zalo).\n"
            "2. Đối soát giao dịch & Chi tiết đơn (SC-2 / SC-3): Lọc đơn bất thường theo kênh, nguyên nhân hoặc mức ưu tiên (P1 thu thừa → P2/P3). Mở từng đơn để xem chứng từ đối chiếu 5 nguồn, giải thích nguyên nhân, bấm 'Kiểm tra lại (System 2)' hoặc điền sẵn bản nháp xử lý.\n"
            "3. Yêu cầu xử lý & Duyệt 2 cấp (SC-4): Theo dõi hồ sơ chờ duyệt (Maker–Checker cho SME hoặc Chủ hộ xác nhận 2 bước cho hộ kinh doanh) và đóng thủ công có lý do.\n"
            "4. Báo cáo đối soát & Kênh VPBank (SC-5): Xem/in báo cáo theo kỳ và tham khảo gợi ý kênh thu theo biểu phí VPBank 01/08/2026 (chưa VAT).\n"
            "5. Nạp dữ liệu CSV: Bật quyền data_processing tại SC-6, sau đó kéo thả file CSV để kiểm tra định dạng trước khi đối soát.\n"
            "6. Hồ sơ & Đồng ý (SC-6) & Nhật ký kiểm toán (SC-8): Quản lý 3 quyền đồng ý độc lập (data_processing, ai_explanation, vpbank_sharing) và tra cứu toàn bộ lịch sử thao tác.\n"
            "7. Trợ lý AI & Zalo Bot: Hỏi đáp trực tiếp trong khung chat (có thể tự lọc/mở trang) hoặc chat qua Zalo bằng lệnh /help, /shops, /switch, /summary."
        ),
        answer_en=(
            "DOSANA User Guide (Advisory-only Multi-Channel Revenue Reconciliation & Cashflow Assistant):\n"
            "1. Cashflow Overview (SC-1): Track GMV, match rate, in-transit funds within SLA (IN_TRANSIT), open exposure, and the Daily Summary (with optional Zalo alert dispatch).\n"
            "2. Reconciliation & Order Detail (SC-2 / SC-3): Filter anomalies by channel, root cause, or priority (P1 customer overpayments first). Open an order to inspect multi-source evidence, run 'Reinvestigate (System 2)', or prepare an advisory draft.\n"
            "3. Action Queue & 2-Level Approval (SC-4): Review pending proposals (Maker–Checker for SMEs or Sole-Owner 2-Step for households) and record manual closures with reasons.\n"
            "4. Reports & VPBank Advisory (SC-5): Review/print period reports and compare payment channels against the VPBank 01/08/2026 fee schedule (excl. VAT).\n"
            "5. Import CSV Data: Enable data_processing consent in SC-6, then upload CSV files for validation.\n"
            "6. Consent & Privacy (SC-6) & Audit Log (SC-8): Manage 3 independent consents (data_processing, ai_explanation, vpbank_sharing) and inspect the full audit trail.\n"
            "7. AI Assistant & Zalo Bot: Ask cross-screen questions in chat or use Zalo commands (/help, /shops, /switch, /summary)."
        ),
        answer_rm_vi=(
            "Hướng dẫn sử dụng DOSANA cho góc nhìn RM VPBank (chỉ xem chỉ số tổng hợp, không truy xuất chi tiết từng đơn hay PII):\n"
            "1. Sức khỏe dòng tiền RM (SC-7): Xem chỉ số tổng hợp CS1–CS5 của các cửa hàng được phân công đã bật đồng ý kép (ai_explanation + vpbank_sharing), nhận diện ưu tiên P1 thu thừa.\n"
            "2. Báo cáo & Đề xuất kênh VPBank (SC-5): Xem đánh giá 7 tiêu chí và đối chiếu biểu phí VPBank 01/08/2026 (MerchantQR, EcomPay, POS/SmartPOS, SoftPOS — chưa VAT) để tư vấn giải pháp thanh toán.\n"
            "3. Hồ sơ & Đồng ý chia sẻ (SC-6): Kiểm tra trạng thái đồng ý chia sẻ vpbank_sharing (fail-closed nếu chưa bật hoặc đã thu hồi).\n"
            "4. Trợ lý AI DOSANA: Hỏi tóm tắt danh mục cửa hàng, tổng quan doanh thu tổng hợp hoặc tư vấn kênh VPBank."
        ),
        answer_rm_en=(
            "DOSANA User Guide for VPBank RM View (aggregate-only metrics — no individual order details or buyer PII):\n"
            "1. RM Cashflow Health (SC-7): Review aggregate CS1–CS5 indicators across assigned merchants with dual consent (ai_explanation + vpbank_sharing), highlighting P1 customer overpayments.\n"
            "2. Reports & VPBank Advisory (SC-5): Review the 7-criteria evaluation and official VPBank 01/08/2026 fee schedule (MerchantQR, EcomPay, POS/SmartPOS, SoftPOS — excl. VAT).\n"
            "3. Consent & Sharing (SC-6): Verify vpbank_sharing consent status (fail-closed when pending or revoked).\n"
            "4. DOSANA AI Assistant: Ask for assigned portfolio summaries, aggregate merchant overviews, or VPBank channel recommendations."
        ),
        suggested_vi=(
            "Hướng dẫn sử dụng chức năng đối soát giao dịch và System 2",
            "Có bao nhiêu giao dịch bất thường hiện tại?",
            "Tóm tắt tổng quan doanh thu cửa hàng này",
            "Đề xuất kênh thu và biểu phí VPBank 01/08/2026",
        ),
        suggested_en=(
            "How to use order reconciliation and System 2",
            "How many anomalous transactions are there?",
            "Show the revenue overview for this merchant",
            "Recommend VPBank channels and 01/08/2026 fee schedule",
        ),
        screen_hint="SC-1",
    ),
    FaqEntry(
        faq_id="faq-guide-reconciliation",
        category="app_guide",
        sample_questions=(
            "Hướng dẫn sử dụng chức năng đối soát giao dịch và System 2",
            "Cách lọc đơn lệch và xem chi tiết đơn hàng trên DOSANA",
            "Cách dùng nút Kiểm tra lại System 2 và soạn bản nháp xử lý",
            "How to use order reconciliation and System 2",
            "How do I inspect discrepant orders and prepare drafts?",
        ),
        keywords=(
            "hướng dẫn sử dụng chức năng đối soát",
            "hướng dẫn đối soát giao dịch",
            "hướng dẫn dùng đối soát",
            "cách sử dụng đối soát",
            "cách lọc đơn",
            "cách dùng system 2",
            "hướng dẫn system 2",
            "hướng dẫn soạn bản nháp",
            "cách tạo bản nháp",
            "how to use order reconciliation",
            "how to use system 2",
            "how to filter discrepant orders",
            "how to prepare draft",
        ),
        answer_vi=(
            "Hướng dẫn sử dụng Đối soát giao dịch (SC-2), Chi tiết đơn (SC-3) & Kiểm tra lại System 2:\n"
            "• Bước 1 — Lọc danh sách (SC-2): Vào mục Đối soát giao dịch, lọc theo Kênh bán (Shopee/TikTok/Web/POS...), Mức ưu tiên (ưu tiên xử lý P1 thu thừa trước) hoặc Nguyên nhân lệch. Bạn cũng có thể nhắn chatbot 'Lọc đơn rủi ro cao P1' để tự mở bộ lọc.\n"
            "• Bước 2 — Xem chi tiết đơn (SC-3): Bấm vào mã đơn (vd. ORD-00047) để đối chiếu GMV, phí hợp đồng, tiền ròng kỳ vọng, ngày tiền về và chứng từ 5 nguồn (OMS, Payment, Settlement, Bank, GL).\n"
            "• Bước 3 — Kiểm tra lại (System 2): Khi nghi ngờ lệch tuyến thẻ, sai phí hợp đồng hoặc trùng thanh toán, bấm nút 'Kiểm tra lại (System 2)' trong khung chat AI để hệ thống chạy kiểm chứng 2 chiều độc lập (Shadow-Ledger Proof).\n"
            "• Bước 4 — Soạn bản nháp & Trình duyệt: Chọn loại hành động (Khiếu nại / Hoàn tiền / Bút toán) để AI điền sẵn bản nháp tham khảo; kiểm tra kỹ rồi gửi lên Hàng đợi duyệt (SC-4)."
        ),
        answer_en=(
            "How to use Order Reconciliation (SC-2), Order Detail (SC-3), and System 2 Reinvestigation:\n"
            "• Step 1 — Filter Orders (SC-2): Open Reconciliation and filter by channel, priority (handle P1 customer overpayments first), or root cause — or ask the AI to filter for you.\n"
            "• Step 2 — Inspect Order Detail (SC-3): Click an order (e.g. ORD-00047) to compare GMV, contractual fees, expected payout date, and multi-source evidence.\n"
            "• Step 3 — Reinvestigate (System 2): When you suspect wrong card rail, fee overcharge, or duplicate capture, click 'Reinvestigate (System 2)' in the AI panel to run independent Shadow-Ledger verification.\n"
            "• Step 4 — Prepare Draft & Submit: Generate an advisory draft (claim, refund, or journal), review it manually, and submit to the Approval Queue (SC-4)."
        ),
        answer_rm_vi=(
            "Lưu ý cho góc nhìn RM VPBank: tài khoản RM không truy cập màn hình chi tiết từng đơn (SC-2/SC-3) hay System 2 để bảo vệ dữ liệu giao dịch và PII của cửa hàng. "
            "Bạn hãy sử dụng Sức khỏe dòng tiền RM (SC-7) để xem chỉ số tổng hợp và Báo cáo & Kênh VPBank (SC-5) để tư vấn giải pháp thanh toán."
        ),
        answer_rm_en=(
            "Note for VPBank RM view: RM accounts do not access order-level screens (SC-2/SC-3) or System 2 order checks to protect merchant order privacy. "
            "Please use RM Cashflow Health (SC-7) for aggregate indicators and Reports & VPBank Advisory (SC-5) for channel recommendations."
        ),
        suggested_vi=(
            "Có bao nhiêu giao dịch bất thường hiện tại?",
            "Lọc các đơn rủi ro cao P1",
            "Quy trình phê duyệt 2 cấp hoạt động như thế nào?",
        ),
        suggested_en=(
            "How many anomalous transactions are there?",
            "Filter high-risk P1 anomalies",
            "How does 2-level approval work?",
        ),
        screen_hint="SC-2",
    ),
    FaqEntry(
        faq_id="faq-guide-import-csv",
        category="app_guide",
        sample_questions=(
            "Hướng dẫn sử dụng chức năng nạp dữ liệu CSV",
            "Cách tải file CSV lên DOSANA như thế nào?",
            "How do I import CSV data in DOSANA?",
            "How to use Import CSV feature?",
        ),
        keywords=(
            "hướng dẫn nạp dữ liệu",
            "hướng dẫn nạp csv",
            "hướng dẫn sử dụng nạp csv",
            "hướng dẫn sử dụng chức năng nạp",
            "cách nạp csv",
            "cách tải file csv",
            "cách upload csv",
            "how to import csv",
            "how do i import csv",
            "import csv guide",
        ),
        answer_vi=(
            "Hướng dẫn sử dụng chức năng Nạp dữ liệu CSV:\n"
            "• Bước 1 — Cấp quyền xử lý dữ liệu: Vào Hồ sơ & Đồng ý (SC-6) hoặc bấm nút 'Cấp quyền xử lý CSV' ngay trên banner để bật mục đích data_processing.\n"
            "• Bước 2 — Chọn hoặc kéo thả tệp CSV: Vào mục Nạp dữ liệu / Kênh dữ liệu, chọn file CSV đơn hàng, giao dịch thanh toán hoặc sao kê đối soát.\n"
            "• Bước 3 — Kiểm tra định dạng & Quarantine: Hệ thống tự kiểm tra cột bắt buộc, định dạng số nguyên VND (không dùng số thập phân), và cô lập các dòng lỗi để bạn rà soát trước khi đối soát."
        ),
        answer_en=(
            "How to use Import CSV Data:\n"
            "• Step 1 — Enable Consent: Turn on 'data_processing' consent in Consent & Privacy (SC-6) or via the consent banner.\n"
            "• Step 2 — Select or Drop CSV: Open Import Data and choose your orders, payments, or settlement CSV file.\n"
            "• Step 3 — Validate & Review Quarantine: DOSANA validates required columns and integer VND formatting, isolating malformed rows before reconciliation."
        ),
        answer_rm_vi=(
            "Tài khoản RM VPBank chỉ xem số liệu tổng hợp (SC-7, SC-5, SC-6) và không sử dụng chức năng nạp dữ liệu CSV nội bộ của cửa hàng."
        ),
        answer_rm_en=(
            "VPBank RM accounts only view aggregate summaries (SC-7, SC-5, SC-6) and do not upload merchant CSV files."
        ),
        suggested_vi=(
            "Cơ chế đồng ý consent hoạt động như thế nào?",
            "Tổng quan doanh thu cửa hàng hiện tại ra sao?",
            "Hướng dẫn sử dụng",
        ),
        suggested_en=(
            "How does consent work in DOSANA?",
            "Show the revenue overview for this merchant",
            "User guide",
        ),
        screen_hint="SC-6",
    ),
    FaqEntry(
        faq_id="faq-guide-reports-vpbank",
        category="app_guide",
        sample_questions=(
            "Hướng dẫn sử dụng màn hình Báo cáo và Đề xuất kênh VPBank",
            "Cách xem báo cáo đối soát theo kỳ và biểu phí VPBank",
            "How to use Reports and VPBank Advisory screen?",
        ),
        keywords=(
            "hướng dẫn sử dụng báo cáo",
            "hướng dẫn xem báo cáo",
            "hướng dẫn sử dụng màn hình báo cáo",
            "hướng dẫn đề xuất kênh vpbank",
            "cách xem báo cáo đối soát",
            "how to use reports",
            "how to use vpbank advisory",
        ),
        answer_vi=(
            "Hướng dẫn sử dụng Báo cáo đối soát & Đề xuất kênh VPBank (SC-5):\n"
            "• Bước 1 — Mở màn hình Báo cáo & phân tích (SC-5) trên thanh điều hướng bên trái.\n"
            "• Bước 2 — Chọn kỳ báo cáo (toàn kỳ hoặc theo tháng) để xem tổng phải nhận, tỷ lệ khớp, tiền đang về, nhóm sai lệch còn tồn và bấm In/Xuất báo cáo khi cần lưu trữ.\n"
            "• Bước 3 — Xem mục Đề xuất kênh thu VPBank: hệ thống chấm 7 tiêu chí cho từng kênh (WEB, POS, QR...) và đối chiếu biểu phí VPBank hiệu lực 01/08/2026 (MerchantQR, EcomPay, POS/SmartPOS, SoftPOS — chưa VAT). Mọi chuyển đổi kênh đều cần con người phê duyệt và xác nhận SLA trực tiếp với VPBank."
        ),
        answer_en=(
            "How to use Period Reports & VPBank Channel Advisory (SC-5):\n"
            "• Step 1 — Open Reports & Analytics (SC-5) from the left navigation bar.\n"
            "• Step 2 — Choose a reporting period to review receivables, match rate, in-transit funds, and open discrepancies, then print/export if needed.\n"
            "• Step 3 — Review VPBank Channel Recommendations evaluated across 7 criteria against the official 01/08/2026 VPBank fee schedule (excl. VAT). Channel changes always require human approval and direct SLA confirmation with VPBank."
        ),
        suggested_vi=(
            "Đề xuất kênh thu và biểu phí VPBank 01/08/2026",
            "Tóm tắt tổng quan doanh thu cửa hàng này",
            "Hướng dẫn sử dụng",
        ),
        suggested_en=(
            "Recommend VPBank channels and 01/08/2026 fee schedule",
            "Show the revenue overview for this merchant",
            "User guide",
        ),
        screen_hint="SC-5",
    ),
    FaqEntry(
        faq_id="faq-guide-zalo-assistant",
        category="app_guide",
        sample_questions=(
            "Hướng dẫn sử dụng Trợ lý AI và Chatbot Zalo của DOSANA",
            "Các lệnh của chatbot Zalo DOSANA là gì?",
            "How to use DOSANA AI Assistant and Zalo Bot?",
        ),
        keywords=(
            "hướng dẫn sử dụng chatbot",
            "hướng dẫn dùng chatbot",
            "hướng dẫn sử dụng trợ lý ai",
            "hướng dẫn dùng trợ lý ai",
            "hướng dẫn zalo",
            "cách dùng zalo bot",
            "lệnh chatbot zalo",
            "lệnh zalo",
            "how to use ai assistant",
            "how to use zalo bot",
            "zalo bot commands",
        ),
        answer_vi=(
            "Hướng dẫn sử dụng Trợ lý AI DOSANA (Web) & Chatbot Zalo:\n"
            "• Trên Web (Hỏi AI DOSANA): Bật quyền ai_explanation tại SC-6, sau đó hỏi trực tiếp về doanh thu, đơn bất thường, nguyên nhân từng mã đơn (ORD-xxxxx), kiểm tra lại System 2, điền nháp xử lý hoặc biểu phí VPBank. Bật ô 'Tự điều hướng / lọc trang khi AI gợi ý' để AI tự mở màn hình/bộ lọc tương ứng.\n"
            "• Trên Zalo Bot DOSANA: Bạn có thể chat tự nhiên về cửa hàng đang chọn hoặc dùng các lệnh nhanh:\n"
            "  - /help: xem danh sách lệnh hỗ trợ\n"
            "  - /shops: xem các cửa hàng được cấp quyền\n"
            "  - /switch <MCH-xxx>: chuyển cửa hàng đang theo dõi\n"
            "  - /summary: nhận tóm tắt đối soát chủ động (đã ẩn PII)\n"
            "  - /reset: làm mới hội thoại\n"
            "  (Trong nhóm chat, hãy @mention bot để gọi trợ lý.)"
        ),
        answer_en=(
            "How to use DOSANA AI Assistant (Web) & Zalo Bot:\n"
            "• On Web (DOSANA AI): Enable ai_explanation consent in SC-6, then ask about revenue, anomalies, specific orders (ORD-xxxxx), System 2 reinvestigation, advisory drafts, or VPBank fees. Toggle 'Auto-navigate / filter' to let AI open matching screens/filters.\n"
            "• On Zalo Bot: Ask naturally about your active merchant or use quick commands:\n"
            "  - /help: list supported commands\n"
            "  - /shops: list authorized merchants\n"
            "  - /switch <MCH-xxx>: switch active merchant\n"
            "  - /summary: get a PII-masked daily reconciliation summary\n"
            "  - /reset: clear conversation history\n"
            "  (In group chats, @mention the bot.)"
        ),
        suggested_vi=(
            "Có bao nhiêu giao dịch bất thường hiện tại?",
            "Tóm tắt tổng quan doanh thu cửa hàng này",
            "Hướng dẫn sử dụng",
        ),
        suggested_en=(
            "How many anomalous transactions are there?",
            "Show the revenue overview for this merchant",
            "User guide",
        ),
        screen_hint="SC-1",
    ),
    FaqEntry(
        faq_id="faq-consent-rules",
        category="consent",
        sample_questions=(
            "Cơ chế đồng ý consent hoạt động như thế nào?",
            "Nếu tắt chia sẻ dữ liệu vpbank_sharing thì sao?",
            "Có mấy loại quyền đồng ý trong DOSANA?",
            "How does consent work in DOSANA?",
            "What happens if I revoke vpbank_sharing consent?",
        ),
        keywords=(
            "cơ chế đồng ý",
            "quyền đồng ý",
            "tắt chia sẻ",
            "vpbank_sharing là gì",
            "ai_explanation là gì",
            "data_processing là gì",
            "how does consent work",
            "how does vpbank_sharing",
            "revoke sharing",
            "disable sharing",
        ),
        answer_vi=(
            "DOSANA tách bạch 3 mục đích đồng ý độc lập: (1) data_processing — xử lý & kiểm tra file CSV đối soát nội bộ, "
            "(2) ai_explanation — cho phép Trợ lý AI đọc số liệu đã ẩn PII để giải thích và soạn bản nháp, "
            "(3) vpbank_sharing — chia sẻ chỉ số dòng tiền tổng hợp (SC-7) cho RM VPBank (không chia sẻ chi tiết từng đơn hay PII người mua). "
            "Mọi quyền mặc định tắt và có thể thu hồi bất kỳ lúc nào tại mục Hồ sơ & đồng ý."
        ),
        answer_en=(
            "DOSANA separates three independent consent purposes: (1) data_processing for internal CSV reconciliation checks, "
            "(2) ai_explanation so the AI Assistant can read PII-masked metrics to explain discrepancies and draft actions, and "
            "(3) vpbank_sharing to share aggregate cashflow health summaries (SC-7) with VPBank RMs without exposing order details or buyer PII. "
            "All consents default to off and can be revoked anytime under Consent & Privacy."
        ),
        suggested_vi=(
            "Tổng quan doanh thu cửa hàng hiện tại ra sao?",
            "DOSANA có tự động hoàn tiền hay ghi sổ không?",
            "Mã DUPLICATE_CAPTURE nghĩa là gì?",
        ),
        suggested_en=(
            "What is the current revenue overview?",
            "Does DOSANA execute refunds automatically?",
            "What does DUPLICATE_CAPTURE mean?",
        ),
        screen_hint="SC-6",
    ),
    FaqEntry(
        faq_id="faq-advisory-policy",
        category="app_guide",
        sample_questions=(
            "DOSANA có tự động hoàn tiền hay ghi sổ không?",
            "AI có tự duyệt đơn hoặc gửi khiếu nại không?",
            "Does DOSANA automatically refund or post journal entries?",
            "Can the AI auto-approve orders?",
        ),
        keywords=(
            "tự động hoàn tiền",
            "tự ghi sổ",
            "tự duyệt",
            "tự gửi khiếu nại",
            "automatically refund",
            "auto-approve",
            "post journal automatically",
        ),
        answer_vi=(
            "Không. DOSANA hoạt động theo nguyên tắc advisory-only: hệ thống chỉ phân tích đối soát, giải thích nguyên nhân "
            "và tạo bản nháp tham khảo. Mọi quyết định hoàn tiền, khiếu nại, ghi sổ kế toán hoặc đóng hồ sơ đều cần con người kiểm tra và phê duyệt."
        ),
        answer_en=(
            "No. DOSANA is strictly advisory-only: it analyzes reconciliation data, explains discrepancies, and prepares draft actions. "
            "Every refund, dispute claim, accounting journal entry, or manual closure requires human review and approval."
        ),
        suggested_vi=(
            "Quy trình duyệt 2 cấp hoạt động ra sao?",
            "Có bao nhiêu giao dịch bất thường cần xử lý?",
        ),
        suggested_en=(
            "How does 2-level approval work?",
            "How many anomalous orders need attention?",
        ),
        screen_hint="SC-4",
    ),
    FaqEntry(
        faq_id="faq-approval-policy",
        category="app_guide",
        sample_questions=(
            "Quy trình phê duyệt 2 cấp hoạt động như thế nào?",
            "Maker-Checker khác gì Chủ hộ xác nhận 2 bước?",
            "How does 2-level approval work?",
            "What is the difference between Maker-Checker and Sole-Owner 2-Step?",
        ),
        keywords=(
            "quy trình phê duyệt",
            "duyệt 2 cấp",
            "maker-checker",
            "chủ hộ xác nhận 2 bước",
            "sole_owner_2step",
            "dual_control",
            "2-level approval",
            "two-level approval",
        ),
        answer_vi=(
            "DOSANA hỗ trợ 2 chế độ phê duyệt cho các hồ sơ có sai lệch lớn hoặc có điều chỉnh sổ sách: "
            "(1) Maker–Checker (DUAL_CONTROL, bắt buộc với doanh nghiệp SME): cần 2 người duyệt khác nhau trong cùng cửa hàng xác nhận; "
            "(2) Chủ hộ xác nhận 2 bước (SOLE_OWNER_2STEP, cho hộ kinh doanh): chủ cửa hàng xác nhận Bước 1 rồi kiểm tra lại và xác nhận Bước 2. "
            "Mọi thao tác phê duyệt đều ghi vào Nhật ký kiểm toán."
        ),
        answer_en=(
            "DOSANA supports two approval policies for high-impact discrepancies or accounting adjustments: "
            "(1) Dual Control Maker–Checker (mandatory for SMEs): requires two distinct approvers within the same merchant tenant; "
            "(2) Sole-Owner 2-Step (available for household businesses): the owner initiates Step 1 and verifies again in Step 2. "
            "All approval steps are logged in the Audit Log."
        ),
        suggested_vi=(
            "Lọc các đơn đang chờ phê duyệt",
            "Có bao nhiêu giao dịch bất thường hiện tại?",
        ),
        suggested_en=(
            "Filter orders pending approval",
            "How many anomalous transactions are there?",
        ),
        screen_hint="SC-4",
    ),
    FaqEntry(
        faq_id="faq-rc-in-transit",
        category="root_cause_definition",
        sample_questions=(
            "Mã IN_TRANSIT nghĩa là gì?",
            "Tiền đang về trong hạn SLA có phải thất thoát không?",
            "What does IN_TRANSIT mean?",
            "Is IN_TRANSIT considered a revenue loss?",
        ),
        keywords=(
            "in_transit là gì",
            "in_transit nghĩa là gì",
            "what does in_transit mean",
            "what is in_transit",
            "is in_transit",
            "tiền đang về là gì",
            "trong hạn quyết toán là gì",
        ),
        answer_vi=(
            "IN_TRANSIT (Đang về trong hạn quyết toán) nghĩa là giao dịch vẫn đang nằm trong chu kỳ thanh toán bình thường (SLA) "
            "của sàn, cổng thanh toán hoặc đơn vị vận chuyển — KHÔNG phải thất thoát và chưa được lập khiếu nại cho đến khi quá hạn."
        ),
        answer_en=(
            "IN_TRANSIT means the order payout is still within the normal settlement SLA of the marketplace, payment gateway, or carrier. "
            "It is NOT a revenue loss, and claim drafts remain locked until the settlement deadline has passed."
        ),
        suggested_vi=(
            "Tổng quan tiền đang về của cửa hàng này",
            "Mã SETTLEMENT_LATE nghĩa là gì?",
        ),
        suggested_en=(
            "Show overview metrics for this merchant",
            "What does SETTLEMENT_LATE mean?",
        ),
    ),
    FaqEntry(
        faq_id="faq-rc-duplicate-capture",
        category="root_cause_definition",
        sample_questions=(
            "Mã DUPLICATE_CAPTURE là gì?",
            "Thu trùng khách hàng nghĩa là gì?",
            "What does DUPLICATE_CAPTURE mean?",
        ),
        keywords=(
            "duplicate_capture là gì",
            "duplicate_capture nghĩa là gì",
            "what does duplicate_capture mean",
            "what is duplicate_capture",
            "duplicate capture là gì",
            "thu trùng là gì",
            "trừ tiền hai lần là gì",
        ),
        answer_vi=(
            "DUPLICATE_CAPTURE (Bị trừ tiền hai lần) là trạng thái một đơn hàng ghi nhận nhiều hơn một giao dịch thu tiền thành công "
            "mà chưa có hoàn tiền tương ứng. Đây là nhóm ưu tiên cao nhất (P1) vì cửa hàng đang giữ thừa tiền của khách hàng và cần soát xét hoàn trả."
        ),
        answer_en=(
            "DUPLICATE_CAPTURE means a single order recorded multiple successful payment captures without a matching refund. "
            "It is classified as P1 highest priority because the merchant is holding excess customer funds that require review for refund."
        ),
        suggested_vi=(
            "Lọc các đơn rủi ro cao P1",
            "Có đơn nào bị trừ tiền hai lần không?",
        ),
        suggested_en=(
            "Filter high-risk P1 anomalies",
            "Are there any duplicate capture orders?",
        ),
    ),
    FaqEntry(
        faq_id="faq-rc-cod-not-remitted",
        category="root_cause_definition",
        sample_questions=(
            "Mã COD_NOT_REMITTED là gì?",
            "COD chưa nộp nghĩa là gì?",
            "What does COD_NOT_REMITTED mean?",
        ),
        keywords=(
            "cod_not_remitted là gì",
            "cod_not_remitted nghĩa là gì",
            "what does cod_not_remitted mean",
            "what is cod_not_remitted",
            "cod chưa nộp là gì",
        ),
        answer_vi=(
            "COD_NOT_REMITTED (COD đã thu nhưng chưa nộp về) xảy ra khi đơn vị vận chuyển đã thu tiền mặt từ khách hàng "
            "nhưng quá hạn đối soát vẫn chưa chuyển tiền về tài khoản cửa hàng. Bạn nên kiểm tra chứng từ COD và lập nháp khiếu nại đối soát với ĐVVC."
        ),
        answer_en=(
            "COD_NOT_REMITTED occurs when the shipping carrier collected cash on delivery from the buyer "
            "but has not remitted the funds past the settlement SLA. Inspect the COD evidence and prepare a carrier dispute draft."
        ),
        suggested_vi=(
            "Lọc các đơn COD chưa nộp",
            "Có bao nhiêu giao dịch bất thường?",
        ),
        suggested_en=(
            "Filter COD_NOT_REMITTED anomalies",
            "How many anomalous transactions are there?",
        ),
    ),
    FaqEntry(
        faq_id="faq-rc-fee-overcharge",
        category="root_cause_definition",
        sample_questions=(
            "Mã FEE_OVERCHARGE là gì?",
            "Phí cao hơn hợp đồng nghĩa là gì?",
            "What does FEE_OVERCHARGE mean?",
        ),
        keywords=(
            "fee_overcharge là gì",
            "fee_overcharge nghĩa là gì",
            "what does fee_overcharge mean",
            "what is fee_overcharge",
            "phí cao hơn hợp đồng là gì",
        ),
        answer_vi=(
            "FEE_OVERCHARGE (Phí cao hơn hợp đồng) xảy ra khi mức phí cổng thanh toán hoặc sàn thực thu cao hơn biểu phí hợp đồng hiệu lực. "
            "Bạn nên đối chiếu tuyến thanh toán/hợp đồng (có thể dùng Kiểm tra lại System 2) trước khi lập nháp khiếu nại phí."
        ),
        answer_en=(
            "FEE_OVERCHARGE indicates that the observed gateway or marketplace fee exceeds the contracted fee schedule. "
            "Verify the payment rail and active contract (optionally via System 2 reinvestigation) before drafting a fee dispute."
        ),
        suggested_vi=(
            "Lọc các đơn lệch phí FEE_OVERCHARGE",
            "Đề xuất kênh thu và biểu phí VPBank",
        ),
        suggested_en=(
            "Filter FEE_OVERCHARGE anomalies",
            "Recommend VPBank channels and fee schedule",
        ),
    ),
    FaqEntry(
        faq_id="faq-rc-settlement-late",
        category="root_cause_definition",
        sample_questions=(
            "Mã SETTLEMENT_LATE là gì?",
            "Payout quá hạn nghĩa là gì?",
            "What does SETTLEMENT_LATE mean?",
        ),
        keywords=(
            "settlement_late là gì",
            "settlement_late nghĩa là gì",
            "what does settlement_late mean",
            "what is settlement_late",
            "payout quá hạn là gì",
            "payout quá hạn nghĩa là gì",
        ),
        answer_vi=(
            "SETTLEMENT_LATE (Payout quá hạn) là đơn hàng đã vượt qua ngày dự kiến chi trả theo hợp đồng nhưng chưa nhận đủ báo có về tài khoản ngân hàng. "
            "Khác với IN_TRANSIT, đơn SETTLEMENT_LATE được xếp vào sai lệch mở cần theo dõi và đối chiếu với đối tác thanh toán."
        ),
        answer_en=(
            "SETTLEMENT_LATE means an order has passed its expected contractual payout date without full bank settlement credit. "
            "Unlike IN_TRANSIT, it is counted as an open discrepancy requiring follow-up with the payment provider."
        ),
        suggested_vi=(
            "Lọc các đơn payout quá hạn",
            "Tổng quan doanh thu cửa hàng này",
        ),
        suggested_en=(
            "Filter SETTLEMENT_LATE anomalies",
            "Show revenue overview for this merchant",
        ),
    ),
    FaqEntry(
        faq_id="faq-rc-other-codes",
        category="root_cause_definition",
        sample_questions=(
            "Các mã nguyên nhân lệch trong DOSANA gồm những gì?",
            "Giải thích các mã nguyên nhân gốc trong hệ thống",
            "What are the root cause codes in DOSANA?",
            "Explain TRANSFER_UNMATCHED and CHARGEBACK",
        ),
        keywords=(
            "các mã nguyên nhân",
            "mã nguyên nhân gồm",
            "root cause codes",
            "transfer_unmatched là gì",
            "chargeback là gì",
            "cancel_not_refunded là gì",
            "partial_payment là gì",
            "refund_not_synced là gì",
        ),
        answer_vi=(
            "DOSANA phân loại giao dịch theo các nhóm nguyên nhân gốc: "
            "nhóm thu thừa P1 (DUPLICATE_CAPTURE, CANCEL_NOT_REFUNDED), "
            "nhóm chậm/thiếu tiền về (SETTLEMENT_LATE, COD_NOT_REMITTED, PROVIDER_HOLD, SHIPPING_OMITTED, PARTIAL_PAYMENT), "
            "nhóm lệch phí & hạch toán (FEE_OVERCHARGE, FEE_NOT_ACCRUED, STALE_FEE_SCHEDULE, COMMISSION_NOT_ACCRUED, WITHHOLDING_NOT_ACCRUED, REFUND_NOT_SYNCED, PAYOUT_NETTING), "
            "nhóm tranh chấp/khớp mã (CHARGEBACK, TRANSFER_UNMATCHED, ORDER_MAPPING_ERROR, FALSE_PAYMENT_SUCCESS, CASH_DRAWER_SHORT), "
            "và 2 trạng thái bình thường là NONE (đã khớp) và IN_TRANSIT (đang về trong hạn)."
        ),
        answer_en=(
            "DOSANA categorizes transactions into clear root cause groups: "
            "P1 customer overpayments (DUPLICATE_CAPTURE, CANCEL_NOT_REFUNDED), "
            "missing/late payouts (SETTLEMENT_LATE, COD_NOT_REMITTED, PROVIDER_HOLD, SHIPPING_OMITTED, PARTIAL_PAYMENT), "
            "fee & ledger variances (FEE_OVERCHARGE, FEE_NOT_ACCRUED, STALE_FEE_SCHEDULE, COMMISSION_NOT_ACCRUED, WITHHOLDING_NOT_ACCRUED, REFUND_NOT_SYNCED, PAYOUT_NETTING), "
            "disputes & mapping issues (CHARGEBACK, TRANSFER_UNMATCHED, ORDER_MAPPING_ERROR, FALSE_PAYMENT_SUCCESS, CASH_DRAWER_SHORT), "
            "plus normal states NONE (matched) and IN_TRANSIT (within SLA)."
        ),
        suggested_vi=(
            "Có bao nhiêu giao dịch bất thường của cửa hàng?",
            "Mã IN_TRANSIT nghĩa là gì?",
        ),
        suggested_en=(
            "How many anomalous transactions does this merchant have?",
            "What does IN_TRANSIT mean?",
        ),
    ),
)


def is_faq_eligible_question(question: str) -> bool:
    """Return False if the question asks for live numbers, specific orders, or period/filter queries."""
    text = (question or "").strip()
    if not text:
        return False
    if _ORDER_ID_RE.search(text) or _ISO_DATE_RE.search(text) or _VN_DATE_RE.search(text):
        return False
    lower = text.lower()
    # Explicit definitional FAQ trigger phrases take priority over broad data keywords (e.g. 'payout quá hạn nghĩa là gì?')
    if any(kw in lower for entry in FAQ_ENTRIES for kw in entry.keywords):
        return True
    if any(sig in lower for sig in _DATA_QUERY_SIGNALS):
        return False
    return True


def cosine_similarity(vec_a: Sequence[float], vec_b: Sequence[float]) -> float:
    """Compute cosine similarity between two equal-length vectors (returns 0.0 on empty/zero)."""
    if not vec_a or len(vec_a) != len(vec_b):
        return 0.0
    dot = sum(a * b for a, b in zip(vec_a, vec_b))
    norm_a = math.sqrt(sum(a * a for a in vec_a))
    norm_b = math.sqrt(sum(b * b for b in vec_b))
    if norm_a <= 0.0 or norm_b <= 0.0:
        return 0.0
    return dot / (norm_a * norm_b)


def _tokenize(text: str) -> set[str]:
    return {tok.lower() for tok in _TOKEN_RE.findall(text) if len(tok) >= 2}


def lexical_faq_match(
    question: str,
    entries: Sequence[FaqEntry] = FAQ_ENTRIES,
) -> FaqEntry | None:
    """Deterministic zero-network FAQ matcher used when no embedding provider is active."""
    if not is_faq_eligible_question(question):
        return None
    lower = question.strip().lower()
    # 1. Exact phrase / keyword trigger — prefer longest/most specific matching keyword
    best_kw_entry: FaqEntry | None = None
    best_kw_len = 0
    for entry in entries:
        for kw in entry.keywords:
            if kw in lower and len(kw) > best_kw_len:
                best_kw_len = len(kw)
                best_kw_entry = entry
    if best_kw_entry is not None:
        return best_kw_entry

    # 2. High Jaccard/overlap against sample questions
    q_tokens = _tokenize(lower)
    if len(q_tokens) < 2:
        return None
    best_entry: FaqEntry | None = None
    best_score = 0.0
    for entry in entries:
        for sample in entry.sample_questions:
            s_tokens = _tokenize(sample)
            if not s_tokens:
                continue
            overlap = len(q_tokens & s_tokens)
            union = len(q_tokens | s_tokens)
            score = overlap / union if union else 0.0
            if score > best_score:
                best_score = score
                best_entry = entry
    if best_score >= 0.55:
        return best_entry
    return None


def faq_answer_for_locale(entry: FaqEntry, locale: Locale) -> str:
    return entry.answer_en if locale == "en" else entry.answer_vi


def faq_answer_for_role(
    entry: FaqEntry,
    locale: Locale,
    actor_role: ActorRole,
) -> str:
    if actor_role == "rm_vpbank":
        if locale == "en" and entry.answer_rm_en:
            return entry.answer_rm_en
        if locale != "en" and entry.answer_rm_vi:
            return entry.answer_rm_vi
    return faq_answer_for_locale(entry, locale)


def faq_suggestions_for_locale(entry: FaqEntry, locale: Locale) -> tuple[str, ...]:
    return entry.suggested_en if locale == "en" else entry.suggested_vi


_USER_GUIDE_TOPIC_TO_FAQ_ID: dict[str, str] = {
    "overview": "faq-app-usage",
    "reconciliation": "faq-guide-reconciliation",
    "orders": "faq-guide-reconciliation",
    "system2": "faq-guide-reconciliation",
    "draft": "faq-guide-reconciliation",
    "approval": "faq-approval-policy",
    "import_csv": "faq-guide-import-csv",
    "csv": "faq-guide-import-csv",
    "reports_vpbank": "faq-guide-reports-vpbank",
    "reports": "faq-guide-reports-vpbank",
    "vpbank": "faq-guide-reports-vpbank",
    "consent": "faq-consent-rules",
    "assistant_zalo": "faq-guide-zalo-assistant",
    "zalo": "faq-guide-zalo-assistant",
    "assistant": "faq-guide-zalo-assistant",
    "root_causes": "faq-rc-other-codes",
}


def resolve_user_guide_entry(topic: str | None) -> FaqEntry:
    """Resolve a user guide topic slug (or free text) to the closest static guide FaqEntry."""
    key = (topic or "overview").strip().lower().replace("-", "_").replace(" ", "_")
    target_id = _USER_GUIDE_TOPIC_TO_FAQ_ID.get(key)
    if target_id is None:
        low = (topic or "").strip().lower()
        if any(tok in low for tok in ("csv", "nạp", "import", "upload")):
            target_id = "faq-guide-import-csv"
        elif any(tok in low for tok in ("zalo", "chatbot", "trợ lý", "assistant")):
            target_id = "faq-guide-zalo-assistant"
        elif any(tok in low for tok in ("duyệt", "approv", "maker", "checker", "sc-4")):
            target_id = "faq-approval-policy"
        elif any(tok in low for tok in ("đồng ý", "consent", "chia sẻ", "vpbank_sharing", "sc-6")):
            target_id = "faq-consent-rules"
        elif any(tok in low for tok in ("báo cáo", "report", "vpbank", "biểu phí", "kênh", "sc-5")):
            target_id = "faq-guide-reports-vpbank"
        elif any(tok in low for tok in ("đối soát", "đơn", "reconcil", "system 2", "nháp", "draft", "sc-2", "sc-3")):
            target_id = "faq-guide-reconciliation"
        else:
            target_id = "faq-app-usage"

    for entry in FAQ_ENTRIES:
        if entry.faq_id == target_id:
            return entry
    return FAQ_ENTRIES[0]
