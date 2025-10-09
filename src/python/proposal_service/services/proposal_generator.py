from __future__ import annotations

import logging
from pathlib import Path

from ..config import settings
from ..domain.models import ProposalRequest, ProposalResult, ProposalDocuments
from ..exceptions import ProposalServiceError
from ..logging_config import configure_logging
from ..infrastructure.counter_gateway import CounterGateway
from ..infrastructure.excel_gateway import ExcelAutomationGateway
from ..infrastructure.word_gateway import WordAutomationGateway


class ProposalGeneratorService:
    def __init__(
        self,
        excel_gateway: ExcelAutomationGateway | None = None,
        word_gateway: WordAutomationGateway | None = None,
        counter_gateway: CounterGateway | None = None,
    ) -> None:
        configure_logging()
        self.logger = logging.getLogger(self.__class__.__name__)
        self.excel_gateway = excel_gateway or ExcelAutomationGateway()
        self.word_gateway = word_gateway or WordAutomationGateway()
        self.counter = counter_gateway or CounterGateway(settings.counter_workbook)

    def generate(self, request: ProposalRequest) -> ProposalResult:
        self.logger.info('Iniciando generación de propuesta para %s', request.client_name)
        try:
            self.counter.increment()
            artifacts = self.excel_gateway.generate(request)
            pdf_path = self.word_gateway.generate_document(
                system=artifacts.system,
                values=artifacts.values_for_word,
                cargas_table=artifacts.cargas_table,
                bancolombia_table=artifacts.bancolombia_table,
                proposal_folder=artifacts.proposal_folder,
            )
        except ProposalServiceError:
            raise
        except Exception as error:  # noqa: BLE001
            self.logger.exception('Error no controlado durante la generación de la propuesta: %s', error)
            raise ProposalServiceError('Ocurrió un error inesperado durante la generación de la propuesta.') from error

        documents = ProposalDocuments(
            pdf_path=Path(pdf_path).resolve(),
            source_word_path=Path(pdf_path).with_suffix('.docx'),
            excel_copy_path=artifacts.workbook_path,
        )

        self.logger.info('Generación de propuesta finalizada correctamente')
        return ProposalResult(
            documents=documents,
            metrics=artifacts.metrics,
            context=artifacts.values_for_word,
        )
