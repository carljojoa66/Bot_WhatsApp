from __future__ import annotations

import logging
import os
from pathlib import Path
from typing import Dict, Iterable, List, Optional

import win32com.client as win32

from ..config import settings
from ..exceptions import WordAutomationError


class WordAutomationGateway:
    def __init__(self) -> None:
        self.logger = logging.getLogger(self.__class__.__name__)

    def generate_document(
        self,
        system: str,
        values: Dict[str, str],
        cargas_table: Optional[Iterable[Iterable[Optional[str]]]],
        bancolombia_table: Optional[Iterable[Iterable[Optional[str]]]],
        proposal_folder: Path,
    ) -> Path:
        template_name = self._resolve_template(system)
        template_path = os.path.join(settings.word_templates.base_path, template_name)

        empresa = self._sanitize_filename(values.get('Empresa', '').strip() or 'CLIENTE')
        output_doc = proposal_folder / f"PROPUESTA {system} {empresa} PRELIM.docx"
        output_pdf = output_doc.with_suffix('.pdf')

        try:
            word = win32.gencache.EnsureDispatch('Word.Application')
            word.Visible = False
            try:
                doc = word.Documents.Open(template_path)
                self._populate_bookmarks(doc, values)
                if system in {'OFF GRID', 'HIBRIDO'} and cargas_table:
                    self._populate_table(doc, 'cargas', cargas_table)
                if system == 'HIBRIDO' and bancolombia_table:
                    self._populate_table(doc, 'bancolombia', bancolombia_table)

                doc.SaveAs(str(output_doc))
                doc.SaveAs(str(output_pdf), 17)
                doc.Close(False)
                self.logger.info('Documento Word guardado en %s', output_doc)
                self.logger.info('PDF guardado en %s', output_pdf)
            finally:
                word.Quit()
        except Exception as error:  # noqa: BLE001
            self.logger.exception('Error generando documento Word: %s', error)
            raise WordAutomationError('No se pudo generar el documento de la propuesta.') from error

        return output_pdf

    def _resolve_template(self, system: str) -> str:
        if system == 'ON GRID':
            return settings.word_templates.on_grid
        if system == 'OFF GRID':
            return settings.word_templates.off_grid
        if system == 'HIBRIDO':
            return settings.word_templates.hybrid
        return settings.word_templates.on_grid

    def _populate_bookmarks(self, document, values: Dict[str, str]) -> None:
        for key, value in values.items():
            if document.Bookmarks.Exists(key):
                document.Bookmarks(key).Range.Text = value

    def _populate_table(
        self,
        document,
        bookmark_name: str,
        data: Iterable[Iterable[Optional[str]]],
    ) -> None:
        if not document.Bookmarks.Exists(bookmark_name):
            return

        data_list: List[List[str]] = [
            [str(cell or '') for cell in row] for row in data if row is not None
        ]
        if not data_list:
            return

        bookmark_range = document.Bookmarks(bookmark_name).Range
        rows = len(data_list)
        cols = len(data_list[0])
        table = document.Tables.Add(bookmark_range, rows, cols)
        for i, row in enumerate(data_list, start=1):
            for j, cell in enumerate(row, start=1):
                table.Cell(i, j).Range.Text = cell
        document.Bookmarks(bookmark_name).Delete()

    def _sanitize_filename(self, name: str) -> str:
        invalid = '<>:\"/\\|?*'
        for char in invalid:
            name = name.replace(char, '_')
        return name
