from __future__ import annotations

import logging

from .config import AppConfig
from .models import ClientInput, GenerationResult
from .services import ProposalGenerator

LOGGER = logging.getLogger(__name__)


def run_generation(client_input: ClientInput, config: AppConfig) -> GenerationResult:
    generator = ProposalGenerator(config)
    result = generator.generate(client_input)
    LOGGER.info(
        "Propuesta generada. Excel: %s | Word: %s | PDF: %s",
        result.excel_copy,
        result.word_document,
        result.pdf_document,
    )
    return result
