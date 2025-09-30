import xlwings as xw
import time
import logging

# Configurar logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

start_time = time.time()

logging.info("Iniciando automatización de Excel en segundo plano.")

# Pedir dos números al usuario
num1 = float(input("Ingresa el primer número: "))
num2 = float(input("Ingresa el segundo número: "))

# Abrir el archivo Excel plantilla sin mostrar interfaz, actualizando enlaces externos automáticamente
wb = xw.Book('PLANTILLA MEMORIAS V6.xlsm', update_links=True)
wb.app.visible = False  # Ejecutar en segundo plano

logging.info(f"Archivo abierto en {time.time() - start_time:.2f} segundos.")

ws = wb.sheets[0]

# Escribir los números en las celdas A1 y B1
ws.range('A1').value = num1
ws.range('B1').value = num2
logging.info("Números escritos en A1 y B1.")

# Leer el valor calculado de C1
resultado = ws.range('C1').value
logging.info(f"Resultado leído de C1: {resultado}")

# Mostrar el resultado
print(f"El resultado de la fórmula en C1 es: {resultado}")

# Cerrar el libro sin guardar cambios
wb.close()
logging.info(f"Automatización completada. Tiempo total: {time.time() - start_time:.2f} segundos.")