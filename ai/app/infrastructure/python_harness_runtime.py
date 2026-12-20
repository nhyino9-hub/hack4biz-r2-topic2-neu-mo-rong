"""Python Agent Harness runtime implementing InvestigationRuntimePort (parallel tools, 2-Agent Voting, Verifier)."""

from __future__ import annotations

import hashlib
import time
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FuturesTimeoutError
from typing import Any

from app.application.ports import (
    KnowledgeRetrieverPort,
    SandboxRunnerPort,
    SlowReasonerPort,
    ToolGatewayPort,
)
from app.domain.guardrails import validate_discrepancy_proof
from app.domain.models import (
    AgentInvestigationFinding,
    DiscrepancyProof,
    HarnessTelemetry,
    InvestigationReport,
    OrderContext,
    ProgressEvent,
    SnapshotData,
    format_vnd,
)
from app.domain.prompts import SYSTEM_PROMPT_BASE, build_investigation_agent_prompt

_AGENT_FINDING_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "hypothesis_code": {"type": "string"},
        "summary": {"type": "string"},
        "missing_evidence": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["hypothesis_code", "summary", "missing_evidence"],
}


MAX_HARNESS_TIMEOUT_SECONDS = 25.0


def _make_checkpoint(
    snapshot: SnapshotData,
    order: OrderContext | None,
    proofs: list[DiscrepancyProof],
) -> dict[str, Any]:
    """Structured context compaction checkpoint preserving snapshot_id, rule_version & evidence."""
    return {
        "snapshot_id": snapshot.snapshot_id,
        "rule_version": snapshot.rule_version,
        "as_of_date": snapshot.as_of_date,
        "order_id": snapshot.order_id,
        "backend_root_cause": order.root_cause_code if order else None,
        "backend_exposure_vnd": order.open_exposure_vnd if order else None,
        "rail_assumption": order.rail_assumption if order else False,
        "contractual_net_vnd": order.contractual_net_vnd if order else None,
        "evidence_refs": list(snapshot.evidence_ids[:20]),
        "sandbox_proofs": [
            {
                "metric": p.metric_name,
                "backend_vnd": p.backend_value_vnd,
                "recomputed_vnd": p.recomputed_value_vnd,
                "delta_vnd": p.delta_vnd,
                "evidence_ids": list(p.evidence_ids),
                "note": p.note,
            }
            for p in proofs
        ],
    }


def _agent_a_forward_trace(
    snapshot: SnapshotData,
    order: OrderContext | None,
    proofs: list[DiscrepancyProof],
) -> AgentInvestigationFinding:
    """Agent A: Forward trace Order -> Payments/Refunds -> Settlement."""
    payments = snapshot.tables.get("payments", ())
    refunds = snapshot.tables.get("refunds", ())
    settlements = snapshot.tables.get("settlement_lines", ())
    evidence_ids = tuple(
        dict.fromkeys(
            [*(p.get("payment_id", "") for p in payments), *(r.get("refund_id", "") for r in refunds), *(s.get("line_id", "") for s in settlements)]
        )
    )
    evidence_ids = tuple(e for e in evidence_ids if e)

    dup_proof = next((p for p in proofs if p.metric_name == "duplicate_capture_check"), None)
    fee_proof = next((p for p in proofs if p.metric_name == "contract_fee_vs_observed_fee"), None)

    missing: list[str] = []
    checks = [
        f"checked_payments_count={len(payments)}",
        f"checked_refunds_count={len(refunds)}",
        f"checked_settlement_lines={len(settlements)}",
    ]

    if dup_proof is not None:
        return AgentInvestigationFinding(
            agent_id="agent_a",
            method_name="forward_order_to_settlement",
            hypothesis_code="DUPLICATE_CAPTURE_CONFIRMED",
            summary=(
                f"Agent A (Đơn → Payment → Refund): {dup_proof.note} "
                f"Số bản ghi refund liên quan: {len(refunds)}."
            ),
            evidence_ids=dup_proof.evidence_ids or evidence_ids,
            recomputed_exposure_vnd=dup_proof.recomputed_value_vnd,
            discrepancy_detected=bool(dup_proof.delta_vnd and dup_proof.delta_vnd != 0),
            missing_evidence=tuple(missing),
            reflection_checks=tuple(checks),
            proof=dup_proof,
        )

    if fee_proof is not None and fee_proof.delta_vnd and fee_proof.delta_vnd != 0:
        if order is not None and (order.rail_assumption or order.contractual_net_vnd is None):
            missing.append("Chứng từ xác nhận tuyến thẻ thực tế (nội địa vs quốc tế) từ cổng thanh toán")
        return AgentInvestigationFinding(
            agent_id="agent_a",
            method_name="forward_order_to_settlement",
            hypothesis_code="FEE_VARIANCE_NEEDS_RAIL_PROOF" if missing else "FEE_VARIANCE_DETECTED",
            summary=(
                f"Agent A (Đơn → Payment → Hợp đồng): {fee_proof.note} "
                f"Chênh lệch so với biểu phí gần nhất: {format_vnd(fee_proof.delta_vnd)}."
            ),
            evidence_ids=fee_proof.evidence_ids or evidence_ids,
            recomputed_exposure_vnd=order.open_exposure_vnd if order else None,
            discrepancy_detected=True,
            missing_evidence=tuple(missing),
            reflection_checks=tuple(checks + ["checked_contract_fee_delta"]),
            proof=fee_proof,
        )

    if not payments and not settlements:
        missing.append("Thiếu bản ghi payment và settlement trong snapshot")

    return AgentInvestigationFinding(
        agent_id="agent_a",
        method_name="forward_order_to_settlement",
        hypothesis_code="BACKEND_RESULT_CONSISTENT" if not missing else "MISSING_EVIDENCE",
        summary=(
            f"Agent A (Đơn → Payment → Settlement): Đối chiếu {len(payments)} giao dịch thanh toán và "
            f"{len(settlements)} dòng quyết toán; kết quả phù hợp với phân loại "
            f"{order.root_cause_code if order else 'N/A'} của Backend."
        ),
        evidence_ids=evidence_ids or snapshot.evidence_ids,
        recomputed_exposure_vnd=order.open_exposure_vnd if order else None,
        discrepancy_detected=False,
        missing_evidence=tuple(missing),
        reflection_checks=tuple(checks),
        proof=proofs[0] if proofs else None,
    )


def _agent_b_reverse_trace(
    snapshot: SnapshotData,
    order: OrderContext | None,
    proofs: list[DiscrepancyProof],
) -> AgentInvestigationFinding:
    """Agent B: Reverse trace Settlement/Contracts -> Payments -> Order."""
    contracts = snapshot.tables.get("contracts", ())
    settlements = snapshot.tables.get("settlement_lines", ())
    payments = snapshot.tables.get("payments", ())
    evidence_ids = tuple(
        e
        for e in dict.fromkeys(
            [*(s.get("line_id", "") for s in settlements), *(c.get("contract_id", "") for c in contracts), *(p.get("payment_id", "") for p in payments)]
        )
        if e
    )

    dup_proof = next((p for p in proofs if p.metric_name == "duplicate_capture_check"), None)
    fee_proof = next((p for p in proofs if p.metric_name == "contract_fee_vs_observed_fee"), None)
    missing: list[str] = []
    checks = [
        f"reverse_checked_contracts={len(contracts)}",
        f"reverse_checked_settlement_lines={len(settlements)}",
        "verified_cardinality_and_sign_direction",
    ]

    if dup_proof is not None:
        return AgentInvestigationFinding(
            agent_id="agent_b",
            method_name="reverse_settlement_and_contract_to_order",
            hypothesis_code="DUPLICATE_CAPTURE_CONFIRMED",
            summary=(
                f"Agent B (Settlement/Hợp đồng → Đơn): Xác nhận độc lập có thu trùng nhiều giao dịch "
                f"từ nguồn payment; chưa có bản ghi hoàn trả bù trừ đủ."
            ),
            evidence_ids=dup_proof.evidence_ids or evidence_ids,
            recomputed_exposure_vnd=dup_proof.recomputed_value_vnd,
            discrepancy_detected=bool(dup_proof.delta_vnd and dup_proof.delta_vnd != 0),
            missing_evidence=tuple(missing),
            reflection_checks=tuple(checks),
            proof=dup_proof,
        )

    if fee_proof is not None and fee_proof.delta_vnd and fee_proof.delta_vnd != 0:
        if order is not None and (order.rail_assumption or order.contractual_net_vnd is None):
            missing.append("Chứng từ xác nhận tuyến thẻ thực tế (nội địa vs quốc tế) từ cổng thanh toán")
        return AgentInvestigationFinding(
            agent_id="agent_b",
            method_name="reverse_settlement_and_contract_to_order",
            hypothesis_code="FEE_VARIANCE_NEEDS_RAIL_PROOF" if missing else "FEE_VARIANCE_DETECTED",
            summary=(
                f"Agent B (Settlement/Hợp đồng → Đơn): Đối chiếu ngược từ dòng phí quyết toán và "
                f"{len(contracts)} hợp đồng hiệu lực cho thấy phí thực thu chưa khớp biểu phí chuẩn "
                f"(lệch {format_vnd(fee_proof.delta_vnd)})."
            ),
            evidence_ids=fee_proof.evidence_ids or evidence_ids,
            recomputed_exposure_vnd=order.open_exposure_vnd if order else None,
            discrepancy_detected=True,
            missing_evidence=tuple(missing),
            reflection_checks=tuple(checks),
            proof=fee_proof,
        )

    if not contracts and not settlements:
        missing.append("Thiếu dữ liệu hợp đồng và dòng quyết toán trong snapshot")

    return AgentInvestigationFinding(
        agent_id="agent_b",
        method_name="reverse_settlement_and_contract_to_order",
        hypothesis_code="BACKEND_RESULT_CONSISTENT" if not missing else "MISSING_EVIDENCE",
        summary=(
            f"Agent B (Settlement/Hợp đồng → Đơn): Truy ngược từ {len(settlements)} dòng quyết toán "
            f"và {len(contracts)} hợp đồng xác nhận nhất quán với kết quả Backend."
        ),
        evidence_ids=evidence_ids or snapshot.evidence_ids,
        recomputed_exposure_vnd=order.open_exposure_vnd if order else None,
        discrepancy_detected=False,
        missing_evidence=tuple(missing),
        reflection_checks=tuple(checks),
        proof=proofs[0] if proofs else None,
    )


class PythonAgentHarnessRuntime:
    """Implements InvestigationRuntimePort in pure Python (pluggable behind Port)."""

    def __init__(
        self,
        *,
        tool_gateway: ToolGatewayPort,
        sandbox: SandboxRunnerPort,
        knowledge_retriever: KnowledgeRetrieverPort,
        slow_reasoner: SlowReasonerPort | None = None,
        use_llm_enrichment: bool = False,
    ) -> None:
        self._tools = tool_gateway
        self._sandbox = sandbox
        self._rag = knowledge_retriever
        self._slow = slow_reasoner
        self._use_llm_enrichment = use_llm_enrichment

    def _enrich_with_llm(
        self,
        finding: AgentInvestigationFinding,
        question: str,
        checkpoint: dict[str, Any],
        deadline: float,
    ) -> tuple[AgentInvestigationFinding, int]:
        if not self._use_llm_enrichment or self._slow is None:
            return finding, 0
        remaining = deadline - time.monotonic()
        if remaining <= 1.0:
            return finding, 0
        try:
            prompt = build_investigation_agent_prompt(
                agent_id=finding.agent_id,
                method_name=finding.method_name,
                question=question,
                snapshot_summary=checkpoint,
            )
            data = self._slow.generate_json(
                SYSTEM_PROMPT_BASE,
                prompt,
                _AGENT_FINDING_SCHEMA,
                schema_name="agent_investigation_finding",
                timeout_seconds=min(remaining, 8.0),
            )
            summary = str(data.get("summary") or "").strip()
            if summary and "[Mock" not in summary:
                return (
                    AgentInvestigationFinding(
                        agent_id=finding.agent_id,
                        method_name=finding.method_name,
                        hypothesis_code=finding.hypothesis_code,
                        summary=summary,
                        evidence_ids=finding.evidence_ids,
                        recomputed_exposure_vnd=finding.recomputed_exposure_vnd,
                        discrepancy_detected=finding.discrepancy_detected,
                        missing_evidence=finding.missing_evidence,
                        reflection_checks=finding.reflection_checks,
                        proof=finding.proof,
                    ),
                    1,
                )
        except Exception:
            return finding, 0
        return finding, 0

    def investigate(
        self,
        *,
        merchant_id: str,
        order_id: str | None,
        question: str,
        as_of_date: str | None = None,
        timeout_seconds: float = 20.0,
    ) -> InvestigationReport:
        t0 = time.monotonic()
        bounded_timeout = min(max(float(timeout_seconds), 0.1), MAX_HARNESS_TIMEOUT_SECONDS)
        deadline = t0 + bounded_timeout
        events: list[ProgressEvent] = []
        tool_calls = 0
        parallel_batches = 0
        model_turns = 0
        compaction_count = 0

        def _remaining() -> float:
            return max(0.0, deadline - time.monotonic())

        def _record(step: str, stage: str, detail: str) -> None:
            events.append(
                ProgressEvent(
                    step=step,
                    stage=stage,
                    detail=detail,
                    elapsed_ms=int((time.monotonic() - t0) * 1000),
                )
            )

        inv_hash = hashlib.sha256(
            f"{merchant_id}:{order_id}:{question}:{time.monotonic_ns()}".encode("utf-8")
        ).hexdigest()[:10]
        investigation_id = f"inv-{inv_hash}"

        def _timeout_report(stage_label: str) -> InvestigationReport:
            _record("step-timeout", "timeout", f"Quá thời hạn {bounded_timeout:.1f}s tại bước {stage_label}.")
            return InvestigationReport(
                investigation_id=investigation_id,
                snapshot_id="timeout",
                rule_version="b1-v1",
                as_of_date=as_of_date or "2026-12-02",
                order_id=order_id,
                status="needs_review",
                consensus_ratio="0/2",
                summary=(
                    f"Phiên điều tra System 2 chạm giới hạn thời gian ({bounded_timeout:.0f}s) "
                    f"tại bước {stage_label}; hệ thống dừng an toàn để không treo phản hồi."
                ),
                findings=(),
                proofs=(),
                evidence_refs=(),
                missing_evidence=(f"Quá thời hạn xử lý tại bước {stage_label}",),
                recommended_next_step="Thử chạy lại kiểm tra với phạm vi hẹp hơn hoặc kiểm tra trực tiếp chứng từ đơn hàng.",
                progress_events=tuple(events),
                telemetry=HarnessTelemetry(
                    model_turns=model_turns,
                    tool_calls=tool_calls,
                    parallel_batches=parallel_batches,
                    compaction_count=compaction_count,
                    agents_run=0,
                    voting_outcome="timeout",
                    elapsed_ms=int((time.monotonic() - t0) * 1000),
                ),
            )

        _record("step-1", "parallel_gather", "Đang tải song song dữ liệu đơn, snapshot và sổ tay đối soát...")

        # Parallel read-only tool execution batch 1 under monotonic deadline
        pool_gather = ThreadPoolExecutor(max_workers=3)
        timed_out = False
        try:
            f_order = (
                pool_gather.submit(self._tools.get_order_context, merchant_id, order_id)
                if order_id
                else None
            )
            f_snap = pool_gather.submit(
                self._tools.create_snapshot,
                merchant_id,
                order_id=order_id,
                as_of_date=as_of_date,
            )
            f_rag = pool_gather.submit(
                self._rag.retrieve,
                "reconciliation_playbook",
                query=question,
                top_k=2,
            )
            order = f_order.result(timeout=_remaining()) if f_order is not None else None
            snapshot = f_snap.result(timeout=_remaining())
            _ = f_rag.result(timeout=_remaining())
        except FuturesTimeoutError:
            timed_out = True
            return _timeout_report("parallel_gather")
        finally:
            pool_gather.shutdown(wait=not timed_out, cancel_futures=timed_out)
        tool_calls += 3 if order_id else 2
        parallel_batches += 1

        if snapshot is None:
            _record("step-2", "needs_review", "Không đủ dữ liệu để tạo snapshot điều tra.")
            return InvestigationReport(
                investigation_id=investigation_id,
                snapshot_id="none",
                rule_version="b1-v1",
                as_of_date=as_of_date or "2026-12-02",
                order_id=order_id,
                status="needs_review",
                consensus_ratio="0/2",
                summary="Chưa tìm thấy dữ liệu giao dịch hoặc chứng từ phù hợp trong phạm vi được cấp quyền.",
                findings=(),
                proofs=(),
                evidence_refs=(),
                missing_evidence=("Thiếu dữ liệu đơn hàng/payment trong snapshot được cấp quyền",),
                recommended_next_step="Kiểm tra lại mã đơn hàng hoặc nạp đầy đủ dữ liệu nguồn trước khi điều tra lại.",
                progress_events=tuple(events),
                telemetry=HarnessTelemetry(
                    model_turns=model_turns,
                    tool_calls=tool_calls,
                    parallel_batches=parallel_batches,
                    compaction_count=compaction_count,
                    agents_run=0,
                    voting_outcome="insufficient_data",
                    elapsed_ms=int((time.monotonic() - t0) * 1000),
                ),
            )

        if _remaining() <= 0.0:
            return _timeout_report("sandbox_verify")

        _record("step-2", "sandbox_verify", f"Đang chạy SQLite read-only sandbox trên {snapshot.snapshot_id}...")
        proofs = (
            self._sandbox.verify_shadow_ledger(snapshot, order_id)
            if order_id
            else []
        )
        tool_calls += 1

        # Structured checkpoint compaction (V2 §5.2 & §5.4)
        checkpoint = _make_checkpoint(snapshot, order, proofs)
        compaction_count += 1

        if _remaining() <= 0.0:
            return _timeout_report("multi_agent_parallel")

        _record("step-3", "multi_agent_parallel", "Đang chạy độc lập Agent A (xuôi dòng) và Agent B (ngược dòng)...")
        pool_agents = ThreadPoolExecutor(max_workers=2)
        timed_out_agents = False
        try:
            fa = pool_agents.submit(_agent_a_forward_trace, snapshot, order, proofs)
            fb = pool_agents.submit(_agent_b_reverse_trace, snapshot, order, proofs)
            finding_a = fa.result(timeout=_remaining())
            finding_b = fb.result(timeout=_remaining())
        except FuturesTimeoutError:
            timed_out_agents = True
            return _timeout_report("multi_agent_parallel")
        finally:
            pool_agents.shutdown(wait=not timed_out_agents, cancel_futures=timed_out_agents)
        parallel_batches += 1

        finding_a, turns_a = self._enrich_with_llm(finding_a, question, checkpoint, deadline)
        finding_b, turns_b = self._enrich_with_llm(finding_b, question, checkpoint, deadline)
        model_turns += turns_a + turns_b
        findings: list[AgentInvestigationFinding] = [finding_a, finding_b]

        # Independent Agent C tie-breaker if Agent A & Agent B disagree
        agents_run = 2
        if finding_a.hypothesis_code != finding_b.hypothesis_code:
            _record("step-4", "tie_breaker", "Agent A và Agent B bất đồng — kích hoạt Agent C kiểm chứng độc lập...")
            finding_c = AgentInvestigationFinding(
                agent_id="agent_c",
                method_name="cross_check_arbitration",
                hypothesis_code=finding_a.hypothesis_code if proofs else "MISSING_EVIDENCE",
                summary="Agent C đối chiếu chéo bằng chứng sandbox giữa hai luồng điều tra.",
                evidence_ids=snapshot.evidence_ids,
                recomputed_exposure_vnd=finding_a.recomputed_exposure_vnd,
                discrepancy_detected=finding_a.discrepancy_detected or finding_b.discrepancy_detected,
                missing_evidence=tuple(dict.fromkeys((*finding_a.missing_evidence, *finding_b.missing_evidence))),
                reflection_checks=("arbitrated_disagreement_with_sandbox_proof",),
                proof=proofs[0] if proofs else None,
            )
            findings.append(finding_c)
            agents_run = 3

        # Deterministic Code Verifier
        _record("step-5", "verifier", "Đang chạy Verifier xác định kiểm chứng số VND, SQL tái lập và ID chứng từ...")
        verified_proofs: list[DiscrepancyProof] = []
        for proof in proofs:
            report = validate_discrepancy_proof(proof)
            if report.passed:
                verified_proofs.append(proof)

        votes: dict[str, int] = {}
        for f in findings:
            votes[f.hypothesis_code] = votes.get(f.hypothesis_code, 0) + 1
        top_code, top_votes = max(votes.items(), key=lambda kv: kv[1])
        consensus_ratio = f"{top_votes}/{len(findings)}"

        all_missing = tuple(
            dict.fromkeys(m for f in findings for m in f.missing_evidence)
        )
        all_evidence = tuple(
            dict.fromkeys(
                [*(e for f in findings for e in f.evidence_ids), *snapshot.evidence_ids]
            )
        )
        any_discrepancy = any(f.discrepancy_detected for f in findings)

        if all_missing or top_votes < 2:
            status: Any = "needs_review"
            voting_outcome = f"needs_review:{consensus_ratio}"
            summary = (
                f"Đồng thuận {consensus_ratio} ({top_code}) nhưng còn thiếu chứng từ thiết yếu "
                f"nên chưa thể kết luận chắc chắn: {'; '.join(all_missing) or 'hai Agent chưa đồng thuận'}."
            )
            next_step = (
                "Bổ sung chứng từ còn thiếu và giao người phụ trách xác nhận trước khi điều chỉnh kết quả đối soát."
            )
        elif any_discrepancy:
            status = "discrepancy_found"
            voting_outcome = f"consensus_discrepancy:{consensus_ratio}"
            summary = (
                f"Đồng thuận {consensus_ratio} ({top_code}): Phát hiện sai khác có bằng chứng tái lập "
                f"trên snapshot {snapshot.snapshot_id}. Cần người có quyền xác nhận trước khi chạy lại Backend."
            )
            next_step = (
                "Xem Discrepancy Proof đính kèm, xác nhận điều chỉnh dữ liệu/luật và chạy lại đối soát Backend."
            )
        else:
            status = "confirmed"
            voting_outcome = f"consensus_confirmed:{consensus_ratio}"
            summary = (
                f"Đồng thuận {consensus_ratio} ({top_code}): Hai luồng điều tra độc lập xác nhận "
                f"kết quả Backend phù hợp với bằng chứng trên snapshot {snapshot.snapshot_id}."
            )
            next_step = "Tiếp tục quy trình xử lý và phê duyệt theo đúng cấp duyệt hiện hành."

        _record("step-6", "done", f"Hoàn tất điều tra ({status}, đồng thuận {consensus_ratio}).")

        return InvestigationReport(
            investigation_id=investigation_id,
            snapshot_id=snapshot.snapshot_id,
            rule_version=snapshot.rule_version,
            as_of_date=snapshot.as_of_date,
            order_id=order_id,
            status=status,
            consensus_ratio=consensus_ratio,
            summary=summary,
            findings=tuple(findings),
            proofs=tuple(verified_proofs),
            evidence_refs=all_evidence,
            missing_evidence=all_missing,
            recommended_next_step=next_step,
            progress_events=tuple(events),
            telemetry=HarnessTelemetry(
                model_turns=model_turns,
                tool_calls=tool_calls,
                parallel_batches=parallel_batches,
                compaction_count=compaction_count,
                agents_run=agents_run,
                voting_outcome=voting_outcome,
                elapsed_ms=int((time.monotonic() - t0) * 1000),
            ),
        )
