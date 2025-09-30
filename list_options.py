import xlwings as xw
import time
import logging

# Configurar logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

start_time = time.time()

logging.info("Listando opciones del dropdown en D14.")

# Abrir el archivo Excel
wb = xw.Book('PLANTILLA MEMORIAS V6.xlsm', update_links=True)
wb.app.visible = False

logging.info(f"Archivo abierto en {time.time() - start_time:.2f} segundos.")

ws = wb.sheets['INFORMACION']

# Obtener la validación de D14 usando la API de Excel
excel_range = ws.api.Range('D14')
validation = excel_range.Validation

if validation.Type == 3:  # xlValidateList
    formula = validation.Formula1
    print(f"Fórmula de validación: {formula}")
    if ',' in formula:
        options = [opt.strip() for opt in formula.split(',')]
    elif formula.startswith('=') and '$' in formula:
        # Es una referencia como =$K$5:$K$9
        range_str = formula[1:]  # Quitar =
        options = ws.range(range_str).value
        if isinstance(options, list):
            options = [str(opt) for opt in options if opt is not None]
        else:
            options = [str(options)]
    else:
        options = []
    if options:
        print("Opciones disponibles:")
        for i, opt in enumerate(options, 1):
            print(f"{i}. {opt}")
    else:
        print("No se pudieron obtener las opciones.")
else:
    print("No hay validación de lista en D14.")

wb.close()
logging.info(f"Completado en {time.time() - start_time:.2f} segundos.")