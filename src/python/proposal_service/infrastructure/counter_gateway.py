from __future__ import annotations

import logging
from contextlib import contextmanager
from typing import Iterator

import xlwings as xw

from ..exceptions import CounterUpdateError


@contextmanager
def _open_workbook(path: str) -> Iterator[xw.Book]:
    app = xw.App(visible=False)
    workbook: xw.Book | None = None
    try:
        workbook = xw.Book(path, update_links=True, app=app)
        yield workbook
    finally:
        if workbook is not None:
            workbook.close(save=True)
        app.quit()


class CounterGateway:
    def __init__(self, workbook_path: str, sheet_name: str = 'DOLAR', cell: str = 'B19'):
        self.workbook_path = workbook_path
        self.sheet_name = sheet_name
        self.cell = cell
        self.logger = logging.getLogger(self.__class__.__name__)

    def increment(self) -> None:
        try:
            with _open_workbook(self.workbook_path) as workbook:
                sheet = workbook.sheets[self.sheet_name]
                value = sheet.range(self.cell).value or 0
                sheet.range(self.cell).value = value + 1
                self.logger.info('Contador incrementado en %s!%s', self.sheet_name, self.cell)
        except FileNotFoundError:
            self.logger.warning(
                'No se encontró el archivo de contador en %s. Continuando sin incrementarlo.',
                self.workbook_path,
            )
        except Exception as error:  # noqa: BLE001 - queremos registro detallado
            self.logger.exception('Error al incrementar el contador: %s', error)
            raise CounterUpdateError(f'No se pudo actualizar el contador en {self.workbook_path}') from error
