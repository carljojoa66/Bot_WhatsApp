import xlwings as xw
import time
import logging

# Configurar logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

start_time = time.time()

logging.info("Iniciando actualización del campo Nombre en Excel en segundo plano.")

# Pedir el nombre al usuario
nombre = input("Ingresa el Nombre: ")

# Abrir el archivo Excel plantilla sin mostrar interfaz, actualizando enlaces externos automáticamente
wb = xw.Book('PLANTILLA MEMORIAS V6.xlsm', update_links=True)
wb.app.visible = False  # Ejecutar en segundo plano

logging.info(f"Archivo abierto en {time.time() - start_time:.2f} segundos.")

# Ir a la hoja 'INFORMACION'
ws = wb.sheets['INFORMACION']

# Escribir el nombre en la celda combinada D8 (D E F fila 8)
ws.range('D8').value = nombre
logging.info(f"Nombre '{nombre}' escrito en D8.")

# Opcional: Leer de vuelta para confirmar
valor_confirmado = ws.range('D8').value
logging.info(f"Valor confirmado en D8: {valor_confirmado}")

print(f"El campo Nombre ha sido actualizado a: {valor_confirmado}")

# Cerrar el libro sin guardar cambios (ya que es una plantilla)
wb.close()
logging.info(f"Actualización completada. Tiempo total: {time.time() - start_time:.2f} segundos.")