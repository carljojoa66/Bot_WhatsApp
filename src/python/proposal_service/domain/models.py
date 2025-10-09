from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Sequence


@dataclass(frozen=True)
class ProposalRequest:
    client_name: str
    position: str
    company: str
    average_consumption: float
    cost_per_kwh: float
    stratum: int

    @classmethod
    def from_cli(cls, args: Sequence[str]) -> 'ProposalRequest':
        try:
            client_name, position, company, consumption, cost, stratum = args
        except ValueError as error:
            raise ValueError(
                'Se requieren 6 argumentos: <nombre_cliente> <cargo> <empresa> '
                '<consumo_promedio> <costo_kwh> <estrato>',
            ) from error
        return cls(
            client_name=client_name,
            position=position,
            company=company,
            average_consumption=float(consumption.replace(',', '.')),
            cost_per_kwh=float(cost.replace(',', '.')),
            stratum=int(stratum),
        )


@dataclass
class ExcelArtifacts:
    workbook_path: Path
    proposal_folder: Path
    system: str
    values_for_word: Dict[str, str]
    cargas_table: Optional[List[List[Optional[str]]]]
    bancolombia_table: Optional[List[List[Optional[str]]]]
    metrics: Dict[str, str]


@dataclass(frozen=True)
class ProposalDocuments:
    pdf_path: Path
    source_word_path: Path
    excel_copy_path: Path


@dataclass(frozen=True)
class ProposalResult:
    documents: ProposalDocuments
    metrics: Dict[str, str]
    context: Dict[str, str]
