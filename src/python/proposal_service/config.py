from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import os


@dataclass(frozen=True)
class Paths:
    project_root: Path
    python_root: Path
    templates_dir: Path
    output_dir: Path
    logs_dir: Path
    exports_dir: Path
    excel_template: Path


@dataclass(frozen=True)
class WordTemplates:
    on_grid: str
    off_grid: str
    hybrid: str
    base_path: str


@dataclass(frozen=True)
class Settings:
    paths: Paths
    word_templates: WordTemplates
    counter_workbook: str


def _resolve_project_root() -> Path:
    env_root = os.environ.get('PROJECT_ROOT')
    if env_root:
        return Path(env_root).resolve()
    return Path(__file__).resolve().parents[3]


def _ensure_directory(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path


def _build_paths() -> Paths:
    project_root = _resolve_project_root()
    python_root = project_root / 'src' / 'python'

    templates_dir = project_root / 'src' / 'templates'
    output_dir = _ensure_directory(project_root / 'output' / 'propuestas_preliminares')
    logs_dir = _ensure_directory(project_root / 'logs')
    exports_dir = _ensure_directory(project_root / 'exports')
    excel_template = templates_dir / 'PLANTILLA MEMORIAS V6.xlsm'

    return Paths(
        project_root=project_root,
        python_root=python_root,
        templates_dir=templates_dir,
        output_dir=output_dir,
        logs_dir=logs_dir,
        exports_dir=exports_dir,
        excel_template=excel_template,
    )


def _build_word_templates() -> WordTemplates:
    base_path = os.environ.get(
        'WORD_TEMPLATE_ROOT',
        'https://d.docs.live.net/90078cb288d3db7c/INTILED SAS BIC/04_dt_dirección_técnica/',
    )

    return WordTemplates(
        base_path=base_path,
        on_grid=os.environ.get('WORD_TEMPLATE_ON_GRID', 'PROPUESTA ON GRID PRE-BOT.docx'),
        off_grid=os.environ.get('WORD_TEMPLATE_OFF_GRID', 'PROPUESTA OFF GRID PRE.docx'),
        hybrid=os.environ.get('WORD_TEMPLATE_HYBRID', 'PROPUESTA HIBRIDO PRE.docx'),
    )


def _build_settings() -> Settings:
    paths = _build_paths()
    return Settings(
        paths=paths,
        word_templates=_build_word_templates(),
        counter_workbook=os.environ.get(
            'COUNTER_WORKBOOK_PATH',
            'https://d.docs.live.net/90078cb288d3db7c/INTILED SAS BIC/04_dt_dirección_técnica/Precios.xlsx',
        ),
    )


settings = _build_settings()
