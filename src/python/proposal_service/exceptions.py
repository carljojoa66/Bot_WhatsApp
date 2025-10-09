from __future__ import annotations


class ProposalServiceError(Exception):
    """Base class for all automation errors."""


class CounterUpdateError(ProposalServiceError):
    """Raised when the OneDrive counter workbook cannot be updated."""


class ExcelAutomationError(ProposalServiceError):
    """Raised for errors while preparing the Excel workbook."""


class WordAutomationError(ProposalServiceError):
    """Raised for errors while generating the Word/PDF output."""
