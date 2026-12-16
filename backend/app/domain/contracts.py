from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from app.domain.models import Contract


@dataclass(frozen=True)
class ContractBook:
    contracts: tuple[Contract, ...]

    def effective(
        self, merchant_id: str, provider_code: str, method_code: str, on_date: date
    ) -> tuple[Contract, ...]:
        rows = [
            contract
            for contract in self.contracts
            if contract.merchant_id == merchant_id
            and contract.provider_code == provider_code
            and contract.method_code == method_code
            and contract.effective_from <= on_date
            and (contract.effective_to is None or on_date <= contract.effective_to)
        ]
        return tuple(sorted(rows, key=lambda contract: (contract.effective_from, contract.contract_id)))

    def select(
        self, merchant_id: str, provider_code: str, method_code: str, on_date: date
    ) -> Contract | None:
        rows = self.effective(merchant_id, provider_code, method_code, on_date)
        return rows[-1] if rows else None
