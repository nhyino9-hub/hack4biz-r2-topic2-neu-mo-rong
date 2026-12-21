from __future__ import annotations

from app.application.errors import WriteError
from app.application.ports import MerchantReadRepository
from app.application.write_service import WriteService
from app.domain.channel_scoring import build_channel_scores_response
from app.domain.permissions import PERMISSION_RECONCILIATION_VIEW


class ChannelScoreService:
    def __init__(
        self,
        repository: MerchantReadRepository,
        write_service: WriteService,
        default_as_of: str,
    ) -> None:
        self._repository = repository
        self._write_service = write_service
        self._default_as_of = default_as_of

    def get_channel_scores(
        self, merchant_id: str, actor_id: str, role: str
    ) -> dict:
        self._repository.ensure_ready()
        actor = self._write_service.authenticate(actor_id, role)
        if actor["merchant_id"] != merchant_id:
            raise WriteError("NOT_FOUND", 404, "Không tìm thấy cửa hàng.")
        WriteService.require_permission(actor, PERMISSION_RECONCILIATION_VIEW)
        data = self._repository.channel_inputs(merchant_id)
        if data is None:
            raise WriteError("NOT_FOUND", 404, "Không tìm thấy cửa hàng.")
        as_of = data.get("as_of") or self._default_as_of
        return build_channel_scores_response(merchant_id, as_of, data)
