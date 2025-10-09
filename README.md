# Bot de Propuestas Excel

Automatiza la generación de propuestas preliminares de energía solar combinando:

- **Bot de WhatsApp** (Builderbot + Baileys) desarrollado en TypeScript (`bot/`).
- **Microservicio Python** que opera sobre Excel/Word (`src/python/proposal_service/`).

---

## Arquitectura

```
bot/
 └─ src/
    ├─ config/            # Carga de entorno TypeScript
    ├─ application/       # Casos de uso y flujos conversacionales
    ├─ domain/            # Contratos y entidades
    ├─ infrastructure/    # Adaptadores (Python runner, SQLite, etc.)
    └─ shared/            # Logger y errores reutilizables

src/python/
 ├─ proposal_service/
 │   ├─ config.py         # Resolución de rutas y plantillas
 │   ├─ logging_config.py # Logging con rotación
 │   ├─ domain/           # Modelos de datos
 │   ├─ infrastructure/   # Gateways Excel / Word / archivos
 │   ├─ services/         # Caso de uso principal
 │   └─ exceptions.py     # Jerarquía de errores
 ├─ campos.py             # CLI invocada por el bot
 └─ ...                   # Scripts utilitarios (list_options, read_cell, etc.)

config/
 └─ input*.txt            # Datos de prueba opcionales

src/templates/
 └─ PLANTILLA MEMORIAS V6.xlsm
```

---

## Requisitos

| Componente | Versión | Nota |
|------------|---------|------|
| Python     | 3.10+   | Con Excel instalado (Windows) |
| Node.js    | 18+     | Recomendado LTS |
| Excel      | Desktop | Usado por xlwings |

---

## Instalación

### 1. Dependencias Python

```bash
# Ejecuta los comandos desde la raíz del repositorio
python -m venv .venv
.venv\Scripts\activate          # Windows
# macOS/Linux: source .venv/bin/activate (válido solo para herramientas auxiliares)
pip install -r requirements.txt
```

> Todos los scripts de automatización deben ejecutarse en **Windows**: `xlwings`, `pywin32` y `comtypes` dependen del motor COM de Excel/Word y no cuentan con soporte oficial en macOS/Linux.

### 2. Dependencias Node.js

```bash
cd bot
npm install
```

---

## Configuración

### Variables de entorno principales

| Variable | Descripción | Default |
|----------|-------------|---------|
| `PROJECT_ROOT` | Directorio raíz del proyecto | `cwd` |
| `PYTHON_WORKDIR` | Carpeta donde reside el servicio Python | `<PROJECT_ROOT>/src/python` |
| `PYTHON_SCRIPT` | Script a invocar desde TypeScript | `<PYTHON_WORKDIR>/campos.py` |
| `PYTHON_EXECUTABLE` | Intérprete Python | `python3/ python` |
| `WORD_TEMPLATE_ROOT` | Ruta base de plantillas Word | OneDrive original |
| `COUNTER_WORKBOOK_PATH` | Ruta Excel con el contador | OneDrive original |
| `LOG_DIR` | Carpeta de logs | `<PROJECT_ROOT>/logs` |
| `PORT` | Puerto HTTP del bot | `3008` |
| `LOG_LEVEL` | Nivel de logs (`debug`, `info`, `warn`, `error`) | `info` |

Configúralas en tu entorno o mediante un archivo `.env` cargado antes de iniciar el bot.

> Puedes crear un archivo `.env` en la raíz del proyecto; se carga automáticamente al arrancar el bot. El proceso fallará de inmediato si las rutas configuradas (p. ej. `PYTHON_WORKDIR` o `PYTHON_SCRIPT`) no existen.

### Plantillas y datos

- Copia `PLANTILLA MEMORIAS V6.xlsm` a `src/templates/`.
- Los archivos `config/input.txt` e `input_campos.txt` contienen ejemplos de datos y puedes adaptarlos según tus pruebas.

---

## Ejecución

### Bot de WhatsApp

```bash
cd bot
npm run dev        # lint + nodemon
```

El bot levanta un servidor HTTP en `PORT` (por defecto 3008) y usa SQLite para persistir propuestas. Durante el primer arranque deberás escanear el QR mostrado en consola para vincular la cuenta de WhatsApp.

Comandos adicionales:

- `npm run build` para generar la salida en `dist/`.
- `npm run start` para ejecutar la versión compilada.

### Servicio Python desde CLI

```bash
.venv\Scripts\activate
python src/python/campos.py "<cliente>" "<cargo>" "<empresa>" "<consumo>" "<costo_kwh>" "<estrato>"
```

En caso de error, el script mostrará un mensaje amigable y registrará detalles en `logs/python-automation.log`.

Otros utilitarios:

- `python src/python/list_options.py`
- `python src/python/get_stratum_options.py`
- `python src/python/read_cell.py`

---

## Manejo de errores

- **`proposal_service.exceptions`** centraliza las excepciones (`ExcelAutomationError`, `WordAutomationError`, etc.).
- Los gateways capturan y registran cualquier fallo, envolviéndolo en excepciones específicas con contexto.
- El CLI (`campos.py`, `excel_automation.py`) muestra mensajes para el usuario y finaliza con código de error.
- Logs rotativos en `logs/python-automation.log` y `logs/application.log` (lado TypeScript) ayudan a depurar.

---

## Flujos funcionales principales

1. El bot guía al usuario por un flujo conversacional (`bot/src/application/flows`).
2. El caso de uso `GenerateProposalUseCase` valida datos y llama al servicio Python mediante `PythonProposalGenerator`.
3. Python:
   - Incrementa el contador en OneDrive.
   - Crea una copia temporal de la plantilla Excel y completa los campos.
   - Exporta tablas/valores, genera la propuesta Word/PDF y guarda una copia del Excel.
4. El bot envía el PDF al usuario y guarda métricas en SQLite (`bot/src/infrastructure/database`).

---

## Buenas prácticas y pruebas

- Ejecuta `npm run lint` en `bot/` antes de commitear.
- Usa `python -m compileall src/python` para comprobar sintaxis.
- (Opcional) Añade pruebas automatizadas con `pytest`/`unittest` y pruebas E2E del bot cuando dispongas de un entorno controlado.
- Considera crear un entorno de pruebas con copias locales de las plantillas para evitar modificar originales.
- Los archivos en `logs/`, `bot_sessions/` y `output/` están ignorados en git para mantener el repositorio limpio.

---

## FAQ

- **¿Puedo usar otra ruta para las plantillas Word?**  
  Sí, define `WORD_TEMPLATE_ROOT` y los nombres (`WORD_TEMPLATE_ON_GRID`, etc.).

- **¿Se puede ejecutar en Linux/macOS?**  
  La parte Python depende de `xlwings` + Excel para Windows. El bot Node.js sí funciona multiplataforma.

- **¿Dónde se guardan las propuestas generadas?**  
  En `output/propuestas_preliminares/<PROPUESTA ...>`, junto al PDF y el Excel resultante.

---

¡Listo! Con esto tienes documentado el flujo completo, la configuración y el manejo de errores para seguir extendiendo el bot.***
