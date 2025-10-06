# Bot WhatsApp – Generador de propuestas

Este repositorio integra un bot de WhatsApp construido con BuilderBot/Baileys y una
suite de scripts en Python que rellenan la plantilla de Excel `PLANTILLA MEMORIAS V6.xlsm` y
generan propuestas preliminares en Word/PDF. 

Es una solucion desarrollada para el area de ventas.

## Estructura principal

- `proposal_generator/`: paquete Python modular que implementa la lógica de negocio siguiendo
  principios SOLID (configuración, acceso a Excel, construcción del documento, exportación a PDF,
  servicios de alto nivel y CLI).
- `campos.py`: punto de entrada de compatibilidad; delega en `proposal_generator.cli`.
- `builderbot/base-ts-baileys-json/`: bot en TypeScript. La carpeta `src/` se reorganizó en
  módulos (`config`, `services/pythonRunner`, `flows/*`) para mantener responsabilidades claras.
- `propuestas preliminares/`: carpeta donde se guardan los artefactos generados (Excel/Word/PDF).

## Requisitos

### Python

- Windows con Microsoft Excel y [`xlwings`](https://www.xlwings.org/).
- Dependencias opcionales:
  - `python-docx` para producir el `.docx`.
  - `docx2pdf` o LibreOffice (`soffice`) para convertir a PDF.
- Variables de entorno relevantes:
  - `COUNTER_WORKBOOK_PATH`: ruta al archivo utilizado para el contador (opcional).

Instalación de dependencias sugeridas:

```bash
pip install xlwings python-docx docx2pdf
```

### Node.js

- Node.js 18+
- Dentro de `builderbot/base-ts-baileys-json/` ejecutar `npm install`.

Variables de entorno opcionales:

- `PROJECT_ROOT`: ruta raíz del repositorio (detectado automáticamente en la mayoría de los casos).
- `PYTHON_EXECUTABLE`: ejecutable de Python a usar (`python` en Windows, `python3` en otros sistemas por defecto).
- `PORT`: puerto HTTP para el bot (3008 por defecto).

## Uso rápido

### Generar una propuesta desde la línea de comandos

```bash
python campos.py "Nombre Cliente" "Cargo" "Empresa" 500 650 3
```

El script imprimirá la ruta del archivo generado (PDF si fue posible, de lo contrario el DOCX).

También puedes usar directamente el CLI del paquete:

```bash
python -m proposal_generator.cli Nombre Cargo Empresa 500 650 3 --close-excel
```

### Ejecutar el bot de WhatsApp

```bash
cd builderbot/base-ts-baileys-json
npm install
npm run build
npm start
```

El bot invocará automáticamente el script de Python y enviará el archivo resultante al usuario.

## Flujo interno

1. `builderbot` orquesta la conversación y recopila los datos.
2. `PythonRunner` ejecuta `campos.py` con los argumentos capturados.
3. `proposal_generator` abre la plantilla, actualiza campos, genera la carpeta correspondiente,
   arma el documento Word y, si es posible, exporta el PDF.
4. La ruta del archivo se devuelve al bot, que entrega el resultado al cliente.

## Desarrollo y mantenimiento

- Lint del bot: `cd builderbot/base-ts-baileys-json && npm run lint`.
- Los módulos de Python fueron divididos por responsabilidad (`config`, `excel_gateway`,
  `document_builder`, `pdf_exporter`, `services`, etc.) y exponen una API reutilizable en otros
  scripts (`excel_automation.py`, `list_options.py`, …) que ahora comparten la misma infraestructura.
- Nuevas características pueden añadirse creando servicios adicionales en `proposal_generator`
  o extendiendo los flujos del bot en `src/flows/`.

## Documentación adicional

- `proposal_generator/config.py`: detalla la configuración disponible.
- `proposal_generator/services.py`: punto de entrada para generar propuestas desde código.
- `builderbot/base-ts-baileys-json/src/`: estructura de carpetas y responsabilidades del bot.

## Notas

- El proceso sigue dependiendo de Excel para Windows; en macOS/Linux se puede ejecutar para pruebas
  siempre que existan las dependencias, pero la generación real requiere Excel.
- Para ejecutar en entornos sin acceso al archivo remoto del contador, define
  `COUNTER_WORKBOOK_PATH` o ignora el contador (el servicio lo maneja de forma opcional).
