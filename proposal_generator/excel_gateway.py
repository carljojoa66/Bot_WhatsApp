from __future__ import annotations

import logging
from pathlib import Path
from typing import List

from .exceptions import DependencyError, ValidationError
from .excel_utils import excel_cell_text, excel_table_values
from .models import ClientInput, WorkbookDataset

try:  # pragma: no cover - runtime dependency
    import xlwings as xw
except ImportError:  # pragma: no cover
    xw = None

LOGGER = logging.getLogger(__name__)


class ExcelWorkbook:
    """Wrapper around an xlwings workbook instance."""

    def __init__(self, path: Path, *, visible: bool = False, update_links: bool = True) -> None:
        self.path = Path(path)
        self.visible = visible
        self.update_links = update_links
        self._book = None

    def open(self) -> "ExcelWorkbook":
        if xw is None:
            raise DependencyError("xlwings is required to interact with Excel workbooks")
        LOGGER.info("Opening Excel workbook at %s", self.path)
        self._book = xw.Book(str(self.path), update_links=self.update_links)
        self._book.app.visible = self.visible
        return self

    def __enter__(self) -> "ExcelWorkbook":
        return self.open()

    def __exit__(self, exc_type, exc, tb) -> None:
        if self._book is not None:
            try:
                self._book.close()
            except Exception as err:  # pragma: no cover - depends on Excel state
                LOGGER.warning("Failed to close workbook: %s", err)

    @property
    def book(self):  # type: ignore[no-untyped-def]
        if self._book is None:
            raise RuntimeError("Workbook has not been opened yet")
        return self._book

    def sheet(self, name: str):  # type: ignore[no-untyped-def]
        return self.book.sheets[name]

    def save_copy(self, destination: Path) -> Path:
        dest_path = Path(destination)
        dest_path.parent.mkdir(parents=True, exist_ok=True)
        LOGGER.info("Saving workbook copy to %s", dest_path)
        self.book.save(str(dest_path))
        return dest_path

    def close(self) -> None:
        if self._book is not None:
            self._book.close()
            self._book = None


class ProposalWorkbook:
    """Domain-specific façade to read/write proposal data in the Excel template."""

    INFO_SHEET = "INFORMACION"
    CARGAS_SHEET = "CARGAS"
    VENTA_SHEET = "VENTA"

    def __init__(self, workbook: ExcelWorkbook) -> None:
        self.workbook = workbook
        self.ws_info = workbook.sheet(self.INFO_SHEET)
        self.ws_cargas = workbook.sheet(self.CARGAS_SHEET)
        self.ws_venta = workbook.sheet(self.VENTA_SHEET)

    def update_from_client(self, client: ClientInput) -> None:
        normalized = client.normalized()
        self.ws_info.range("D8").value = normalized.client_name
        self.ws_info.range("H7").value = normalized.role
        self.ws_info.range("H8").value = normalized.company
        self.ws_info.range("D11").value = normalized.monthly_consumption
        self.ws_info.range("D10").value = normalized.energy_cost
        LOGGER.info(
            "Client data updated for %s / %s",
            normalized.client_name,
            normalized.company,
        )

    def select_stratum_option(self, option_number: int) -> str:
        options = self._stratum_options()
        if not options:
            raise ValidationError("No se encontró lista de opciones para D14 en la plantilla")
        if option_number < 1 or option_number > len(options):
            raise ValidationError(
                f"Opción inválida para el dropdown D14. Recibido {option_number}, válido 1-{len(options)}"
            )
        selected = options[option_number - 1]
        self.ws_info.range("D14").value = selected
        LOGGER.info("Selected option %s for D14", selected)
        return selected

    def list_stratum_options(self) -> List[str]:
        """Expose the raw list of options configured for the D14 dropdown."""

        return self._stratum_options()

    def read_monthly_billing(self) -> str:
        value = self.ws_info.range("D12").value
        LOGGER.info("Monthly billing (D12) is %s", value)
        return str(value)

    def extract_dataset(self, proposal_dir: Path) -> WorkbookDataset:
        ws = self.ws_info
        system = str(ws.range("G16").value).strip()
        company = excel_cell_text(ws.range("H8"))
        document_name = f"PROPUESTA {system} {company} PRELIM.docx"
        document_path = proposal_dir / document_name

        general_data = {
            "fecha": excel_cell_text(ws.range("D6")),
            "cliente": excel_cell_text(ws.range("D8")),
            "cargo": excel_cell_text(ws.range("H7")),
            "empresa": excel_cell_text(ws.range("H8")),
            "sujeto": excel_cell_text(ws.range("D7")),
            "consumo": excel_cell_text(ws.range("D10")),
            "facturacion": excel_cell_text(ws.range("D12")),
            "consecutivo": "000" + excel_cell_text(ws.range("H6")),
            "largo": f"{excel_cell_text(ws.range('C20'))} m",
            "ancho": f"{excel_cell_text(ws.range('E20'))} m",
            "potencia_panel": excel_cell_text(ws.range("D21")),
            "area": excel_cell_text(ws.range("D23")),
            "numero_paneles": excel_cell_text(ws.range("D22")),
            "potencia_total": excel_cell_text(ws.range("D24")),
            "ahorro_mensual": excel_cell_text(ws.range("D40")),
            "arboles": excel_cell_text(ws.range("G57")),
            "beneficios": excel_cell_text(ws.range("G52")),
            "emisiones": excel_cell_text(ws.range("G56")),
            "generacion": excel_cell_text(ws.range("D37")),
            "forma_pago": excel_cell_text(ws.range("D60")),
            "garantia": excel_cell_text(ws.range("D61")),
            "inversion": excel_cell_text(ws.range("A73")),
            "validez": excel_cell_text(ws.range("D62")),
            "tiempo": excel_cell_text(ws.range("D63")),
        }

        detalle_sistema = self._build_system_details(system, general_data)
        cargas_table = excel_table_values(self.ws_cargas.range("A2:G13"))
        bancolombia_table = []
        if ws.range("H12").value == "LEASING BANCARIO BANCOLOMBIA":
            bancolombia_table = excel_table_values(self.ws_venta.range("B24:G33"))

        return WorkbookDataset(
            system=system,
            document_name=document_name,
            proposal_dir=proposal_dir,
            document_path=document_path,
            general_data=general_data,
            system_details=detalle_sistema,
            cargas_detail=cargas_table,
            bancolombia_detail=bancolombia_table,
        )

    def _stratum_options(self) -> List[str]:
        options: List[str] = []
        try:
            excel_range = self.ws_info.range("D14")
            validation = excel_range.api.Validation  # type: ignore[attr-defined]
            if validation.Type == 3:  # xlValidateList
                formula = validation.Formula1
                if formula and "," in str(formula):
                    options = [opt.strip() for opt in str(formula).split(",")]
                elif formula and str(formula).startswith("=") and "$" in str(formula):
                    range_str = str(formula)[1:]
                    options_values = self.ws_info.range(range_str).value
                    if isinstance(options_values, list):
                        options = [str(opt) for opt in options_values if opt is not None]
                    else:
                        options = [str(options_values)]
        except AttributeError:
            LOGGER.debug("La validación de datos de D14 no expone atributos esperados")
        except Exception as exc:  # pragma: no cover - backend dependent
            LOGGER.warning("No se pudo obtener la validación en D14: %s", exc)
        return options

    def _build_system_details(self, system: str, general_data: dict) -> List[tuple]:
        details: List[tuple] = []
        ws = self.ws_info
        if system == "ON GRID":
            details.append(("Costo", excel_cell_text(ws.range("J7"))))
            details.append(("Factura", general_data["facturacion"]))
            details.append(("Contribución", excel_cell_text(ws.range("J6"))))
            details.append(("Ahorro", excel_cell_text(ws.range("D42"))))
        elif system in {"OFF GRID", "HIBRIDO"}:
            tipo_bat = ws.range("M16").value
            details.append(("Tipo de batería", excel_cell_text(ws.range("M16"))))
            if tipo_bat == "LITIO":
                details.extend(
                    [
                        ("Voltaje batería", excel_cell_text(self.ws_cargas.range("C21"))),
                        ("Capacidad batería", excel_cell_text(self.ws_cargas.range("C22"))),
                        ("Cantidad bloques", excel_cell_text(self.ws_cargas.range("C25"))),
                        ("Capacidad banco", excel_cell_text(self.ws_cargas.range("C26"))),
                    ]
                )
            else:
                details.extend(
                    [
                        ("Voltaje batería", excel_cell_text(self.ws_cargas.range("G21"))),
                        ("Capacidad batería", excel_cell_text(self.ws_cargas.range("G22"))),
                        ("Cantidad bloques", excel_cell_text(self.ws_cargas.range("G25"))),
                        ("Capacidad banco", excel_cell_text(self.ws_cargas.range("G26"))),
                    ]
                )
            if system == "OFF GRID":
                details.append(("Consumo", general_data["consumo"]))
            else:  # HIBRIDO
                details.extend(
                    [
                        ("Costo", excel_cell_text(ws.range("D11"))),
                        ("Factura", general_data["facturacion"]),
                        ("Ahorro", excel_cell_text(ws.range("D42"))),
                    ]
                )
        return details
