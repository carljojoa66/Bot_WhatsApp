from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple


@dataclass(frozen=True)
class ClientInput:
    """Data collected from the requester via the chat flow."""

    client_name: str
    role: str
    company: str
    monthly_consumption: str
    energy_cost: str
    stratum_option: int

    def normalized(self) -> "ClientInput":
        return ClientInput(
            client_name=self.client_name.strip(),
            role=self.role.strip(),
            company=self.company.strip(),
            monthly_consumption=str(self.monthly_consumption).strip(),
            energy_cost=str(self.energy_cost).strip(),
            stratum_option=int(self.stratum_option),
        )


@dataclass(frozen=True)
class WorkbookDataset:
    """Normalized data extracted from Excel to feed the document generator."""

    system: str
    document_name: str
    proposal_dir: Path
    document_path: Path
    general_data: Dict[str, str]
    system_details: Sequence[Tuple[str, str]]
    cargas_detail: List[List[str]]
    bancolombia_detail: List[List[str]]


@dataclass(frozen=True)
class GenerationResult:
    """Artifacts produced after running the generator."""

    excel_copy: Path
    word_document: Path
    pdf_document: Optional[Path]

    @property
    def best_document(self) -> Path:
        return self.pdf_document or self.word_document
