"""Domain-specific exception hierarchy for the proposal generator.

Having dedicated exception types makes it easier to react to concrete
failures (por ejemplo, mostrar un mensaje legible al usuario final o
registrar un ticket de soporte).  Cada clase incluye una breve
descripción que documenta cuándo debería utilizarse.
"""

from __future__ import annotations

from typing import Iterable

__all__ = [
    "ProposalGeneratorError",
    "ConfigurationError",
    "DependencyError",
    "TemplateNotFoundError",
    "ValidationError",
    "ExcelOperationError",
    "DocumentBuildError",
    "PdfExportError",
    "CounterUpdateError",
]


class ProposalGeneratorError(Exception):
    """Base class for all domain errors raised by the generator."""


class ConfigurationError(ProposalGeneratorError):
    """Raised when runtime configuration or environment variables are invalid."""


class DependencyError(ProposalGeneratorError, RuntimeError):
    """Raised when an optional dependency required for document generation is missing."""


class TemplateNotFoundError(ProposalGeneratorError, FileNotFoundError):
    """Raised when the Excel template specified in the configuration cannot be located."""


class ValidationError(ProposalGeneratorError, ValueError):
    """Raised when the user input cannot be validated (p. ej., opción del estrato inválida)."""


class ExcelOperationError(ProposalGeneratorError):
    """Raised for unexpected failures while interacting with Excel via xlwings."""

    def __init__(self, message: str, *, cell: str | None = None) -> None:
        details = f" (celda: {cell})" if cell else ""
        super().__init__(f"{message}{details}")
        self.cell = cell


class DocumentBuildError(ProposalGeneratorError):
    """Raised when the Word document cannot be composed or saved."""

    def __init__(self, message: str, *, section: str | None = None) -> None:
        details = f" (sección: {section})" if section else ""
        super().__init__(f"{message}{details}")
        self.section = section


class PdfExportError(ProposalGeneratorError):
    """Raised when every PDF export strategy fails."""

    def __init__(self, message: str, *, strategies: Iterable[str] | None = None) -> None:
        strategies_list = ", ".join(strategies) if strategies else ""
        details = f" [estrategias intentadas: {strategies_list}]" if strategies_list else ""
        super().__init__(f"{message}{details}")
        self.strategies = list(strategies or [])


class CounterUpdateError(ProposalGeneratorError):
    """Raised when the external counter workbook cannot be updated."""

    def __init__(self, message: str, *, workbook: str | None = None) -> None:
        details = f" (workbook: {workbook})" if workbook else ""
        super().__init__(f"{message}{details}")
        self.workbook = workbook
