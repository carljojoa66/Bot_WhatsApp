from __future__ import annotations

import math
from typing import List, Tuple

import xlwings as xw

from proposal_service.config import settings
from proposal_service.logging_config import configure_logging


def _get_validation_options(sheet: xw.Sheet, cell: str) -> List[str]:
    validation = sheet.api.Range(cell).Validation
    options: List[str] = []
    if validation.Type == 3:
        formula = validation.Formula1
        if ',' in formula:
            options = [opt.strip() for opt in formula.split(',')]
        elif formula.startswith('=') and '$' in formula:
            range_str = formula[1:]
            values = sheet.range(range_str).value
            if isinstance(values, list):
                options = [str(opt) for opt in values if opt is not None]
            else:
                options = [str(values)]
    return options


def _resolve_table(system: str) -> Tuple[str, int]:
    if system == 'ON GRID':
        return 'DATOS!P3:Y26', 6
    if system == 'OFF GRID':
        return 'DATOS!AA31:AJ35', 7
    return 'DATOS!Tabla31', 7


def list_inverter_options() -> None:
    configure_logging()
    app = xw.App(visible=False)
    workbook = xw.Book(settings.paths.excel_template, update_links=True, app=app)

    try:
        info_sheet = workbook.sheets['INFORMACION']
        data_sheet = workbook.sheets['DATOS']

        options = _get_validation_options(info_sheet, 'G18')
        if not options:
            print('No se encontraron opciones para G18.')
            return

        print('Opciones disponibles en G18:')
        for index, option in enumerate(options, start=1):
            print(f'{index}. {option}')

        system = str(info_sheet.range('G16').value or 'ON GRID')
        table_range, column_index = _resolve_table(system)
        try:
            table = data_sheet.range(table_range).value or []
        except Exception:
            table = []

        d24_value = info_sheet.range('D24').value or 0
        valid: List[Tuple[str, float]] = []

        for option in options:
            match = next((row for row in table if row and row[0] == option), None)
            if match and len(match) > column_index and match[column_index] not in (None, ''):
                try:
                    value = float(match[column_index])
                    valid.append((option, value))
                except (TypeError, ValueError):
                    continue

        print(f'\nOpciones válidas (H18 >= {d24_value}):')
        selected = None
        min_diff = math.inf

        for option, value in valid:
            if value >= d24_value:
                diff = value - d24_value
                if diff < min_diff:
                    min_diff = diff
                    selected = (option, value)
                print(f'G18: {option} -> H18 valor: {value}')

        if selected:
            print(
                f'\nSeleccionado (más cercano por encima): '
                f'G18: {selected[0]} -> H18 valor: {selected[1]}',
            )
        else:
            print(f'\nNo se encontró opción válida con H18 >= {d24_value}')
    finally:
        workbook.close()
        app.quit()


if __name__ == '__main__':
    list_inverter_options()
