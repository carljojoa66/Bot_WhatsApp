from __future__ import annotations

import xlwings as xw

from proposal_service.config import settings
from proposal_service.logging_config import configure_logging


def update_client_name(name: str) -> str:
    configure_logging()
    app = xw.App(visible=False)
    workbook = xw.Book(settings.paths.excel_template, update_links=True, app=app)

    try:
        sheet = workbook.sheets['INFORMACION']
        sheet.range('D8').value = name
        confirmed = str(sheet.range('D8').value or '')
        return confirmed
    finally:
        workbook.close()
        app.quit()


def main() -> None:
    name = input('Ingresa el Nombre: ')
    confirmed = update_client_name(name)
    print(f'El campo Nombre ha sido actualizado a: {confirmed}')


if __name__ == '__main__':
    main()
