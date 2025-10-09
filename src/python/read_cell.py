from __future__ import annotations

import xlwings as xw

from proposal_service.config import settings
from proposal_service.logging_config import configure_logging


def read_cell(cell: str = 'D8') -> str:
    configure_logging()
    app = xw.App(visible=False)
    workbook = xw.Book(settings.paths.excel_template, update_links=True, app=app)
    try:
        sheet = workbook.sheets['INFORMACION']
        value = sheet.range(cell).value
        return str(value or '')
    finally:
        workbook.close()
        app.quit()


def main() -> None:
    cell = input('Ingresa la celda a consultar (por defecto D8): ').strip() or 'D8'
    value = read_cell(cell)
    print(f'El valor en la celda {cell} es: {value}')


if __name__ == '__main__':
    main()
