import xlwings as xw
import sys

# Abrir el archivo Excel
wb = xw.Book('PLANTILLA MEMORIAS V6.xlsm', update_links=True)
wb.app.visible = False

ws = wb.sheets['INFORMACION']

# Obtener la validación de D14
excel_range = ws.api.Range('D14')
validation = excel_range.Validation

options = []
if validation.Type == 3:  # xlValidateList
    formula = validation.Formula1
    if ',' in formula:
        options = [opt.strip() for opt in formula.split(',')]
    elif formula.startswith('=') and '$' in formula:
        range_str = formula[1:]
        options_values = ws.range(range_str).value
        if isinstance(options_values, list):
            options = [str(opt) for opt in options_values if opt is not None]
        else:
            options = [str(options_values)]

wb.close()

# Imprimir las opciones
for i, opt in enumerate(options, 1):
    print(f"{i}: {opt}")