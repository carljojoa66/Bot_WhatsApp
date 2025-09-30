import xlwings as xw

# Abrir el archivo Excel
wb = xw.Book('PLANTILLA MEMORIAS V6.xlsm')

# Listar las hojas
print("Hojas disponibles en el archivo:")
for sheet in wb.sheets:
    print(f"- {sheet.name}")

# Cerrar el libro
wb.close()