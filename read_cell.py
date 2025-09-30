import xlwings as xw
import time
import logging

# Configurar logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

start_time = time.time()

logging.info("Iniciando la apertura del archivo Excel en segundo plano.")

# Abrir el archivo Excel sin mostrar la interfaz (en segundo plano), actualizando enlaces externos automáticamente
wb = xw.Book('PLANTILLA MEMORIAS V6.xlsm', update_links=True)
wb.app.visible = False  # Hacer Excel invisible

logging.info(f"Archivo abierto en {time.time() - start_time:.2f} segundos.")

# Ir a la hoja 'INFORMACION'
ws = wb.sheets['INFORMACION']
logging.info("Accediendo a la hoja 'INFORMACION'.")

# Leer el valor de la celda D8 (combinada con E8 y F8)
valor = ws.range('D8').value
logging.info(f"Valor leído de D8: {valor}")

# Mostrar el valor
print(f"El valor en la celda combinada D8 (columnas D E F, fila 8) es: {valor}")

# Cerrar el libro
wb.close()
logging.info(f"Libro cerrado. Tiempo total: {time.time() - start_time:.2f} segundos.")