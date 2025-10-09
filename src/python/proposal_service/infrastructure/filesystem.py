from __future__ import annotations

import logging
import shutil
import tempfile
from pathlib import Path


class FileSystemGateway:
    def __init__(self) -> None:
        self.logger = logging.getLogger(self.__class__.__name__)

    def create_temp_copy(self, source: Path) -> Path:
        temp_dir = Path(tempfile.mkdtemp(prefix='proposal_', suffix='_xl'))
        destination = temp_dir / source.name
        shutil.copy(source, destination)
        self.logger.debug('Copia temporal creada en %s', destination)
        return destination

    def ensure_proposal_folder(self, base_folder: Path, system_name: str, company: str) -> Path:
        folder_name = f'PROPUESTA {system_name} {company} PRELIM'
        proposal_folder = base_folder / folder_name
        proposal_folder.mkdir(parents=True, exist_ok=True)
        self.logger.debug('Carpeta de propuesta: %s', proposal_folder)
        return proposal_folder

    def persist_workbook_copy(self, temp_file: Path, destination_folder: Path) -> Path:
        destination = destination_folder / f'{destination_folder.name}.xlsm'
        shutil.copy(temp_file, destination)
        self.logger.info('Workbook guardado en %s', destination)
        return destination

    def cleanup_temp(self, temp_file: Path) -> None:
        try:
            shutil.rmtree(temp_file.parent)
            self.logger.debug('Directorio temporal eliminado %s', temp_file.parent)
        except OSError as error:
            self.logger.warning('No se pudo eliminar el temporal %s: %s', temp_file.parent, error)
