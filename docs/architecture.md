# Arquitectura del proyecto

## Visión general

- **Dominio (Python)**: el paquete `proposal_generator` implementa la capa de aplicación.
  - `config.py`: obtiene rutas y preferencias desde variables de entorno.
  - `excel_gateway.py`: encapsula el acceso a Excel y normaliza los datos de la plantilla.
  - `document_builder.py`: transforma los datos en un documento Word.
  - `pdf_exporter.py`: aplica estrategias para convertir a PDFx.
  - `services.py`: orquesta el flujo completo y expone `ProposalGenerator`.
  - `cli.py`: interfaz de línea de comandos reutilizable, usada por `campos.py` y scripts auxiliares.
- **Integración (Node.js)**: módulo `PythonRunner` ejecuta el CLI y entrega los archivos al bot.
  - `config.ts`: centraliza las rutas y variables de entorno.
  - `flows/`: divide el diálogo en flujos autocontenidos (bienvenida y generación).

## Principios de diseño

- **Responsabilidad Única**: cada módulo maneja un aspecto concreto (lectura de Excel, construcción del documento, exportación, etc.).
- **Inversión de Dependencias**: `ProposalGenerator` recibe servicios personalizables (`CounterService`, `DocumentBuilder`, `PdfExporter`), lo que permite ampliar o sustituir componentes sin modificar el núcleo.
- **Aberto/Cerrado**: nuevas estrategias de exportación o pasos de negocio pueden añadirse extendiendo clases existentes sin tocar las capas superiores.
- **Segregación de interfaces**: los consumidores del paquete sólo necesitan `run_generation` o `ProposalGenerator.generate`, evitando exponer detalles internos de Excel.

## Pist a de extensiones futuras

- Inyectar servicios de almacenamiento (por ejemplo S3) implementando una interfaz que procese `GenerationResult`.
- Añadir validaciones adicionales en `ClientInput` (p.ej., convertir a números y validar rangos).
- Exponer una API HTTP ligera en Python para delegar la ejecución en un servicio propio en lugar de procesos separados.
