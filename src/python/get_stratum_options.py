from __future__ import annotations

import xlwings as xw

from proposal_service.config import settings
from proposal_service.logging_config import configure_logging


def get_stratum_options() -> list[str]:
    configure_logging()
    app = xw.App(visible=False)
    workbook = xw.Book(settings.paths.excel_template, update_links=True, app=app)

    try:
        sheet = workbook.sheets['INFORMACION']
        validation = sheet.api.Range('D14').Validation
        options: list[str] = []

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
    finally:
        workbook.close()
        app.quit()


def main() -> None:
    options = get_stratum_options()
    for index, option in enumerate(options, start=1):
        print(f'{index}: {option}')


if __name__ == '__main__':
    main()
