from __future__ import annotations

import xlwings as xw

from proposal_service.config import settings
from proposal_service.logging_config import configure_logging


def main() -> None:
    configure_logging()
    app = xw.App(visible=False)
    workbook = xw.Book(settings.paths.excel_template, update_links=True, app=app)
    try:
        print('Hojas disponibles en el archivo:')
        for sheet in workbook.sheets:
            print(f'- {sheet.name}')
    finally:
        workbook.close()
        app.quit()


if __name__ == '__main__':
    main()
