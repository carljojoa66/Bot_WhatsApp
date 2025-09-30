import xlwings as xw
import time
import logging
import os
import win32com.client as win32
import sys


def generar_propuesta(ws, ruta_guardar):
    # Incrementar contador
    try:
        wb_counter = xw.Book("https://d.docs.live.net/90078cb288d3db7c/INTILED SAS BIC/04_dt_dirección_técnica/Precios.xlsx")
        ws_counter = wb_counter.sheets["DOLAR"]
        ws_counter.range("B19").value += 1
        wb_counter.close(save=True)
        logging.info("Contador incrementado")
    except Exception as e:
        logging.error(f"Error al incrementar contador: {e}")

    sistema = ws.range("G16").value
    empresa = ws.range("H8").value
    ruta_carpeta = "https://d.docs.live.net/90078cb288d3db7c/INTILED SAS BIC/04_dt_dirección_técnica/"

    if sistema == "ON GRID":
        nombre_doc = "PROPUESTA ON GRID PRE.docx"
    elif sistema == "OFF GRID":
        nombre_doc = "PROPUESTA OFF GRID PRE.docx"
    elif sistema == "HIBRIDO":
        nombre_doc = "PROPUESTA HIBRIDO PRE.docx"
    else:
        logging.error("Sistema no reconocido")
        return

    nombre_doc2 = f"PROPUESTA {sistema} {empresa} PRELIM.docx"
    ruta_doc = os.path.join(ruta_propuesta, nombre_doc2)

    # Get other sheets
    wb = ws.book
    ws_cargas = wb.sheets["CARGAS"]
    ws_venta = wb.sheets["VENTA"]
    ws_financiero = wb.sheets["FINANCIERO"]
    ws_financiero2 = wb.sheets["FINANCIERO (2)"]

    try:
        word = win32.gencache.EnsureDispatch('Word.Application')
        word.Visible = False
        doc = word.Documents.Open(ruta_carpeta + nombre_doc)

        # Common bookmarks
        doc.Bookmarks("fecha").Range.Text = str(ws.range("D6").api.Text or "")
        doc.Bookmarks("Cliente").Range.Text = "\n" + str(ws.range("D8").api.Text or "")
        doc.Bookmarks("Cargo").Range.Text = str(ws.range("H7").api.Text or "")
        doc.Bookmarks("Empresa").Range.Text = str(ws.range("H8").api.Text or "")
        doc.Bookmarks("sujeto").Range.Text = str(ws.range("D7").api.Text or "")
        

        # Consumo
        doc.Bookmarks("consumo").Range.Text = str(ws.range("D10").api.Text)

        # Sistema
        doc.Bookmarks("largo").Range.Text = str(ws.range("C20").api.Text) + " m"
        doc.Bookmarks("ancho").Range.Text = str(ws.range("E20").api.Text) + " m"
        doc.Bookmarks("potenciapanel").Range.Text = str(ws.range("D21").api.Text)
        doc.Bookmarks("area").Range.Text = str(ws.range("D23").api.Text)
        doc.Bookmarks("numerodepaneles").Range.Text = str(ws.range("D22").api.Text)
        doc.Bookmarks("potenciatotal").Range.Text = str(ws.range("D24").api.Text)

        # Rendimiento
        doc.Bookmarks("ahorromensual").Range.Text = str(ws.range("D40").api.Text)
        doc.Bookmarks("arboles").Range.Text = str(ws.range("G57").api.Text)
        doc.Bookmarks("beneficios").Range.Text = str(ws.range("G52").api.Text)
        doc.Bookmarks("emisionesevitadas").Range.Text = str(ws.range("G56").api.Text)
        doc.Bookmarks("generacionmensual").Range.Text = str(ws.range("D37").api.Text)

        # Venta
        doc.Bookmarks("formadepago").Range.Text = str(ws.range("D60").api.Text or "")
        doc.Bookmarks("garantia").Range.Text = str(ws.range("D61").api.Text or "")
        doc.Bookmarks("inversion").Range.Text = str(ws.range("A73").api.Text)
        doc.Bookmarks("validez").Range.Text = str(ws.range("D62").api.Text or "")
        doc.Bookmarks("tiempo").Range.Text = str(ws.range("D63").api.Text or "")
        doc.Bookmarks("consecutivo").Range.Text = "000" + str(ws.range("H6").api.Text or "")

        if sistema == "ON GRID":
            doc.Bookmarks("costo").Range.Text = str(ws.range("J7").api.Text)
            doc.Bookmarks("factura").Range.Text = str(ws.range("D12").api.Text)
            doc.Bookmarks("contribucion").Range.Text = str(ws.range("J6").api.Text)
            doc.Bookmarks("ahorro").Range.Text = str(ws.range("D42").api.Text) + "%"
        elif sistema == "OFF GRID":
            doc.Bookmarks("tipobat").Range.Text = str(ws.range("M16").api.Text or "")
            tipo_bat = ws.range("M16").value
            if tipo_bat == "LITIO":
                doc.Bookmarks("vbat").Range.Text = str(ws_cargas.range("C21").api.Text)
                doc.Bookmarks("cbat").Range.Text = str(ws_cargas.range("C22").api.Text)
                doc.Bookmarks("cantidadbl").Range.Text = str(ws_cargas.range("C25").api.Text)
                doc.Bookmarks("capBanlit").Range.Text = str(ws_cargas.range("C26").api.Text)
            else:
                doc.Bookmarks("vbat").Range.Text = str(ws_cargas.range("G21").api.Text)
                doc.Bookmarks("cbat").Range.Text = str(ws_cargas.range("G22").api.Text)
                doc.Bookmarks("cantidadbl").Range.Text = str(ws_cargas.range("G25").api.Text)
                doc.Bookmarks("capBanlit").Range.Text = str(ws_cargas.range("G26").api.Text)
            # Copy cargas
            ws_cargas.range("A2:G13").api.CopyPicture(1, 2)
            doc.Bookmarks("cargas").Range.Paste()
        elif sistema == "HIBRIDO":
            doc.Bookmarks("costo").Range.Text = str(ws.range("D11").api.Text)
            doc.Bookmarks("factura").Range.Text = str(ws.range("D12").api.Text)
            doc.Bookmarks("ahorro").Range.Text = str(ws.range("D42").api.Text) + "%"
            doc.Bookmarks("tipobat").Range.Text = str(ws.range("M16").api.Text or "")
            tipo_bat = ws.range("M16").value
            if tipo_bat == "LITIO":
                doc.Bookmarks("vbat").Range.Text = str(ws_cargas.range("C21").api.Text)
                doc.Bookmarks("cbat").Range.Text = str(ws_cargas.range("C22").api.Text)
                doc.Bookmarks("cantidadbl").Range.Text = str(ws_cargas.range("C25").api.Text)
                doc.Bookmarks("capBanlit").Range.Text = str(ws_cargas.range("C26").api.Text)
            else:
                doc.Bookmarks("vbat").Range.Text = str(ws_cargas.range("G21").api.Text)
                doc.Bookmarks("cbat").Range.Text = str(ws_cargas.range("G22").api.Text)
                doc.Bookmarks("cantidadbl").Range.Text = str(ws_cargas.range("G25").api.Text)
                doc.Bookmarks("capBanlit").Range.Text = str(ws_cargas.range("G26").api.Text)
            # Copy cargas
            ws_cargas.range("A2:G13").api.CopyPicture(1, 2)
            doc.Bookmarks("cargas").Range.Paste()
            # If leasing bancolombia
            if ws.range("H12").value == "LEASING BANCARIO BANCOLOMBIA":
                ws_venta.range("B24:G33").api.CopyPicture(1, 2)
                doc.Bookmarks("bancolombia").Range.Paste()

        # Guardar como PDF directamente
        pdf_path = ruta_doc.replace('.docx', '.pdf')
        doc.SaveAs(pdf_path, 17)  # 17 es wdFormatPDF
        doc.Close(False)
        word.Quit()
        logging.info(f"Documento guardado como PDF en {pdf_path}")
        print(os.path.abspath(pdf_path))
    except Exception as e:
        logging.error(f"Error en Word: {e}")

# Configurar logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

start_time = time.time()

logging.info("Iniciando actualización de campos en Excel en segundo plano.")

# Obtener los valores desde argumentos de línea de comandos
if len(sys.argv) < 7:
    print("Uso: python campos.py <nombre_cliente> <cargo> <empresa> <consumo_promedio> <costo_kwh> <estrato>")
    sys.exit(1)

nombre_cliente = sys.argv[1]
cargo = sys.argv[2]
empresa = sys.argv[3]
consumo_promedio = sys.argv[4]
costo_kwh = sys.argv[5]
estrato = sys.argv[6]
opcion_d14_num = int(estrato)

# Abrir el archivo Excel plantilla sin mostrar interfaz, actualizando enlaces externos automáticamente
wb = xw.Book('PLANTILLA MEMORIAS V6.xlsm', update_links=True)
wb.app.visible = False  # Ejecutar en segundo plano

logging.info(f"Archivo abierto en {time.time() - start_time:.2f} segundos.")

# Crear carpeta para propuestas preliminares
ruta_guardar = os.path.join(os.getcwd(), "propuestas preliminares")
os.makedirs(ruta_guardar, exist_ok=True)
logging.info(f"Carpeta creada: {ruta_guardar}")

# Ir a la hoja 'INFORMACION'
ws = wb.sheets['INFORMACION']

# Escribir el nombre del cliente en D8
ws.range('D8').value = nombre_cliente
logging.info(f"Nombre del cliente escrito en D8: {nombre_cliente}")

# Escribir cargo en H7 y empresa en H8
ws.range('H7').value = cargo
ws.range('H8').value = empresa
logging.info(f"Cargo escrito en H7: {cargo}, Empresa en H8: {empresa}")

# Crear subcarpeta para esta propuesta
nombre_propuesta = f"PROPUESTA {ws.range('G16').value} {empresa} PRELIM"
ruta_propuesta = os.path.join(ruta_guardar, nombre_propuesta)
os.makedirs(ruta_propuesta, exist_ok=True)
logging.info(f"Subcarpeta creada: {ruta_propuesta}")

# Obtener las opciones del dropdown en D14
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
    if options:
        if 1 <= opcion_d14_num <= len(options):
            selected = options[opcion_d14_num - 1]
            ws.range('D14').value = selected  # Establecer el valor de la lista
            logging.info(f"Opción seleccionada para D14: {selected}")
        else:
            logging.error("Número de opción inválido")
            sys.exit(1)

# Escribir los valores en las celdas combinadas
ws.range('D11').value = consumo_promedio  # Consumo Promedio Mensual
ws.range('D10').value = costo_kwh  # COSTO Kw/h (FACTURA)
logging.info(f"Valores escritos: Consumo {consumo_promedio}, Costo {costo_kwh}.")

# Leer el valor calculado de FACTURACIÓN MENSUAL PROMEDIO (D12)
facturacion = ws.range('D12').value
logging.info(f"Facturación leída de D12: {facturacion}")

# Generar la propuesta en Word usando Python
logging.info("Generando propuesta en Word...")
try:
    generar_propuesta(ws, ruta_propuesta)
    logging.info("Propuesta generada exitosamente.")
except Exception as e:
    logging.error(f"Error al generar propuesta: {e}")

# Guardar el archivo Excel editado en la subcarpeta
excel_filename = f"PLANTILLA MEMORIAS {empresa} PRELIM.xlsm"
excel_path = os.path.join(ruta_propuesta, excel_filename)
wb.save(excel_path)
logging.info(f"Archivo Excel guardado en: {excel_path}")

# Ocultar Excel de nuevo
wb.app.visible = False

# Leer y mostrar los valores de los campos
print("\nValores finales:")
print(f"Nombre del Cliente (D8): {ws.range('D8').value}")
print(f"Cargo (H7): {ws.range('H7').value}")
print(f"Empresa (H8): {ws.range('H8').value}")
print(f"Consumo Promedio Mensual (D11): {ws.range('D11').value}")
print(f"COSTO Kw/h (FACTURA) (D10): {ws.range('D10').value}")
print(f"Opción seleccionada (D14): {ws.range('D14').value}")
print(f"FACTURACIÓN MENSUAL PROMEDIO (D12): {facturacion}")

# No cerrar el libro, mantener Excel ejecutándose en segundo plano
logging.info(f"Proceso completado. Excel sigue ejecutándose en segundo plano. Tiempo total: {time.time() - start_time:.2f} segundos.")