from __future__ import annotations

import logging
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import xlwings as xw

from ..config import settings
from ..domain.models import ExcelArtifacts, ProposalRequest
from ..exceptions import ExcelAutomationError
from .filesystem import FileSystemGateway


@dataclass
class _WorkbookContext:
    workbook: xw.Book
    info_sheet: xw.Sheet
    sales_sheet: xw.Sheet
    loads_sheet: Optional[xw.Sheet]


class WorkbookContextBuilder:
    def __init__(self, logger: logging.Logger) -> None:
        self.logger = logger

    def build(self, workbook: xw.Book) -> _WorkbookContext:
        info_sheet = workbook.sheets['INFORMACION']
        sales_sheet = workbook.sheets['VENTA']
        loads_sheet = None
        try:
            loads_sheet = workbook.sheets['CARGAS']
        except KeyError:
            self.logger.warning("No se encontró la hoja 'CARGAS'. Algunas funciones se omitirán.")
        return _WorkbookContext(workbook, info_sheet, sales_sheet, loads_sheet)


class StratumSelector:
    STRATUM_MENU_CELL = 'D14'
    STRATUM_PERCENTAGE_CELL = 'D18'

    def __init__(self, logger: logging.Logger) -> None:
        self.logger = logger

    def select(self, sheet: xw.Sheet, stratum_index: int) -> Optional[str]:
        options = self._get_validation_options(sheet, self.STRATUM_MENU_CELL)
        if not options:
            self.logger.warning('No se encontraron opciones para D14.')
            return None

        if stratum_index < 1 or stratum_index > len(options):
            raise ValueError('Estrato fuera de rango.')

        selected = options[stratum_index - 1]
        sheet.range(self.STRATUM_MENU_CELL).value = selected
        self.logger.info('Estrato seleccionado en D14: %s', selected)

        percentage_map = {
            '1.0': '110%',
            '2.0': '120%',
            '3.0': '130%',
            '4, INDUSTRIAL': '140%',
            '5, 6, COMERCIAL': '150%',
        }
        percentage = percentage_map.get(selected)
        if percentage:
            sheet.range(self.STRATUM_PERCENTAGE_CELL).value = percentage
            self.logger.info('Porcentaje establecido en D18: %s', percentage)

        return selected

    def _get_validation_options(self, sheet: xw.Sheet, cell: str) -> List[str]:
        excel_range = sheet.api.Range(cell)
        validation = excel_range.Validation
        options: List[str] = []
        if validation.Type == 3:
            formula = validation.Formula1
            if ',' in formula:
                options = [opt.strip() for opt in formula.split(',')]
            elif formula.startswith('=') and '$' in formula:
                range_str = formula[1:]
                values = sheet.range(range_str).value
                if isinstance(values, list):
                    options = [str(opt) for opt in values if opt is not None]
                else:
                    options = [str(values)]
        return options


class InverterSelector:
    def __init__(self, logger: logging.Logger) -> None:
        self.logger = logger

    def select(self, workbook: xw.Book, sheet: xw.Sheet, system: str) -> Optional[str]:
        d24_value = sheet.range('D24').value or 0
        table_range, column_index = self._resolve_table_range(system)

        try:
            table = workbook.sheets['DATOS'].range(table_range).value
            if table is None:
                table = []
        except Exception as error:  # noqa: BLE001
            self.logger.error('Error al leer la tabla %s: %s', table_range, error)
            table = []

        options = self._get_validation_options(sheet, 'G18')
        valid_options: List[Tuple[str, float]] = []

        for option in options:
            value = self._lookup_value(table, option, column_index)
            if value is not None:
                valid_options.append((option, value))

        selected: Optional[Tuple[str, float]] = None
        min_diff = float('inf')
        for option, value in valid_options:
            if value >= d24_value:
                diff = value - d24_value
                if diff < min_diff:
                    min_diff = diff
                    selected = (option, value)

        if selected:
            sheet.range('G18').value = selected[0]
            return selected[0]

        self.logger.warning('No se encontró inversor válido para D24=%s', d24_value)
        return None

    def _resolve_table_range(self, system: str) -> Tuple[str, int]:
        if system == 'ON GRID':
            return 'DATOS!P3:Y26', 6
        if system == 'OFF GRID':
            return 'DATOS!AA31:AJ35', 7
        return 'DATOS!Tabla31', 7

    def _get_validation_options(self, sheet: xw.Sheet, cell: str) -> List[str]:
        excel_range = sheet.api.Range(cell)
        validation = excel_range.Validation
        options: List[str] = []
        if validation.Type == 3:
            formula = validation.Formula1
            if ',' in formula:
                options = [opt.strip() for opt in formula.split(',')]
            elif formula.startswith('=') and '$' in formula:
                range_str = formula[1:]
                values = sheet.range(range_str).value
                if isinstance(values, list):
                    options = [str(opt) for opt in values if opt is not None]
                else:
                    options = [str(values)]
        return options

    def _lookup_value(self, table: List[List[Optional[str]]], option: str, column_index: int) -> Optional[float]:
        for row in table:
            if row and len(row) > column_index and row[0] == option:
                value = row[column_index]
                if value not in (None, ''):
                    try:
                        return float(value)
                    except Exception:  # noqa: BLE001
                        return None
        return None


class SalesConfigurator:
    def __init__(self, logger: logging.Logger) -> None:
        self.logger = logger

    def configure(self, sales_sheet: xw.Sheet, info_sheet: xw.Sheet) -> None:
        d24_value = info_sheet.range('D24').value or 0
        if 0 <= d24_value < 10:
            c2, b9, b10 = 0.1, 0.1, 0.0
        elif 10 <= d24_value < 20:
            c2, b9, b10 = 0.2, 0.2, 0.05
        else:
            c2, b9, b10 = 0.25, 0.25, 0.05

        sales_sheet.range('C2').value = c2
        sales_sheet.range('B9').value = b9
        sales_sheet.range('B10').value = b10
        self.logger.info(
            'Porcentajes de venta configurados (C2=%.2f, B9=%.2f, B10=%.2f)',
            c2,
            b9,
            b10,
        )


class ValueExtractor:
    def extract(self, context: _WorkbookContext, system: str) -> Dict[str, Dict[str, str]]:
        info = context.info_sheet
        sales = context.sales_sheet
        loads = context.loads_sheet

        def _value(cell_ref: str) -> str:
            value = info.range(cell_ref).value
            return '' if value is None else str(value)

        metrics = {
            'FACTURACIÓN MENSUAL PROMEDIO (D12)': _value('D12'),
            'POTENCIA PICO (D24)': _value('D24'),
            'CANTIDAD DE PANELES (D22)': _value('D22'),
            'POTENCIA PANEL (D21)': _value('D21'),
            'COSTO TOTAL PROYECTO (A73)': _value('A73'),
        }

        word_values = {
            'Sistema': system,
            'fecha': str(info.range('D6').api.Text or ''),
            'Cliente': '\n' + str(info.range('D8').api.Text or ''),
            'Cargo': str(info.range('H7').api.Text or ''),
            'Empresa': str(info.range('H8').api.Text or ''),
            'sujeto': str(info.range('D7').api.Text or ''),
            'consumo': str(info.range('D10').api.Text or ''),
            'costo_kwh': str(info.range('D11').api.Text or ''),
            'largo': f"{info.range('C20').api.Text} m",
            'ancho': f"{info.range('E20').api.Text} m",
            'potenciapanel': str(info.range('D21').api.Text or ''),
            'area': str(info.range('D23').api.Text or ''),
            'numerodepaneles': str(info.range('D22').api.Text or ''),
            'potenciatotal': str(info.range('D24').api.Text or ''),
            'ahorromensual': str(info.range('D40').api.Text or ''),
            'arboles': str(info.range('G57').api.Text or ''),
            'beneficios': str(info.range('G52').api.Text or ''),
            'emisionesevitadas': str(info.range('G56').api.Text or ''),
            'generacionmensual': str(info.range('D37').api.Text or ''),
            'formadepago': str(info.range('D60').api.Text or ''),
            'garantia': str(info.range('D61').api.Text or ''),
            'inversion': str(info.range('A73').api.Text or ''),
            'validez': str(info.range('D62').api.Text or ''),
            'tiempo': str(info.range('D63').api.Text or ''),
            'consecutivo': '000' + str(info.range('H6').api.Text or ''),
            'estrato': str(info.range('D14').api.Text or ''),
            'costo': str(info.range('D11').api.Text or ''),
        }

        if system == 'ON GRID':
            word_values.update(
                {
                    'costo': str(info.range('D11').api.Text or ''),
                    'factura': str(info.range('D12').api.Text or ''),
                    'contribucion': str(info.range('J6').api.Text or ''),
                    'ahorro': str(info.range('D42').api.Text or '') + '%',
                },
            )
        else:
            if system == 'HIBRIDO':
                word_values.update(
                    {
                        'costo': str(info.range('D11').api.Text or ''),
                        'factura': str(info.range('D12').api.Text or ''),
                        'ahorro': str(info.range('D42').api.Text or '') + '%',
                    },
                )
            word_values['tipobat'] = str(info.range('M16').api.Text or '')
            if loads:
                tipo_bat = info.range('M16').value
                if tipo_bat == 'LITIO':
                    word_values['vbat'] = str(loads.range('C21').api.Text or '')
                    word_values['cbat'] = str(loads.range('C22').api.Text or '')
                    word_values['cantidadbl'] = str(loads.range('C25').api.Text or '')
                    word_values['capBanlit'] = str(loads.range('C26').api.Text or '')
                else:
                    word_values['vbat'] = str(loads.range('G21').api.Text or '')
                    word_values['cbat'] = str(loads.range('G22').api.Text or '')
                    word_values['cantidadbl'] = str(loads.range('G25').api.Text or '')
                    word_values['capBanlit'] = str(loads.range('G26').api.Text or '')

        cargas_table = None
        if system in {'OFF GRID', 'HIBRIDO'} and loads is not None:
            cargas_table = loads.range('A2:G13').value

        bancolombia_table = None
        if (
            system == 'HIBRIDO'
            and info.range('H12').value == 'LEASING BANCARIO BANCOLOMBIA'
        ):
            bancolombia_table = sales.range('B24:G33').value

        return {
            'metrics': metrics,
            'word_values': word_values,
            'cargas_table': cargas_table,
            'bancolombia_table': bancolombia_table,
        }


class ExcelAutomationGateway:
    def __init__(
        self,
        filesystem: Optional[FileSystemGateway] = None,
        context_builder: Optional[WorkbookContextBuilder] = None,
        stratum_selector: Optional[StratumSelector] = None,
        inverter_selector: Optional[InverterSelector] = None,
        sales_configurator: Optional[SalesConfigurator] = None,
        value_extractor: Optional[ValueExtractor] = None,
    ) -> None:
        self.logger = logging.getLogger(self.__class__.__name__)
        self.filesystem = filesystem or FileSystemGateway()
        self.context_builder = context_builder or WorkbookContextBuilder(self.logger)
        self.stratum_selector = stratum_selector or StratumSelector(self.logger)
        self.inverter_selector = inverter_selector or InverterSelector(self.logger)
        self.sales_configurator = sales_configurator or SalesConfigurator(self.logger)
        self.value_extractor = value_extractor or ValueExtractor()

    def generate(self, request: ProposalRequest) -> ExcelArtifacts:
        start_time = time.time()
        temp_copy = self.filesystem.create_temp_copy(settings.paths.excel_template)

        app = xw.App(visible=False)
        workbook: Optional[xw.Book] = None
        closed = False
        try:
            workbook = xw.Book(temp_copy, update_links=True, app=app)
        except Exception as error:  # noqa: BLE001
            app.quit()
            raise ExcelAutomationError('No se pudo abrir la plantilla de Excel.') from error
        self.logger.info(
            'Libro de Excel abierto en %.2f segundos',
            time.time() - start_time,
        )

        try:
            context = self.context_builder.build(workbook)
            system = str(context.info_sheet.range('G16').value or 'ON GRID')
            proposal_folder = self.filesystem.ensure_proposal_folder(
                settings.paths.output_dir,
                system,
                request.company,
            )

            self.stratum_selector.select(context.info_sheet, request.stratum)
            self._populate_client_information(context.info_sheet, request)
            self._apply_consumption(context.info_sheet, request)
            inverter = self.inverter_selector.select(workbook, context.info_sheet, system)
            self.logger.info('Inversor seleccionado: %s', inverter or 'N/A')

            self.sales_configurator.configure(context.sales_sheet, context.info_sheet)

            extracts = self.value_extractor.extract(context, system)

            workbook.close()
            app.quit()
            closed = True
            self.logger.info('Excel cerrado.')

            workbook_path = self.filesystem.persist_workbook_copy(temp_copy, proposal_folder)
            self.filesystem.cleanup_temp(temp_copy)

            return ExcelArtifacts(
                workbook_path=workbook_path,
                proposal_folder=proposal_folder,
                system=system,
                values_for_word=extracts['word_values'],
                cargas_table=extracts.get('cargas_table'),
                bancolombia_table=extracts.get('bancolombia_table'),
                metrics=extracts['metrics'],
            )
        except Exception as error:  # noqa: BLE001
            self.logger.exception('Error durante la automatización de Excel: %s', error)
            raise ExcelAutomationError('Falló la preparación de datos en Excel.') from error
        finally:
            if not closed:
                if workbook is not None:
                    try:
                        workbook.close()
                    except Exception:  # noqa: BLE001
                        pass
                try:
                    app.quit()
                except Exception:  # noqa: BLE001
                    pass

    def _populate_client_information(self, sheet: xw.Sheet, request: ProposalRequest) -> None:
        sheet.range('D8').value = request.client_name
        sheet.range('H7').value = request.position
        sheet.range('H8').value = request.company
        self.logger.info(
            'Datos del cliente escritos en D8/H7/H8: %s, %s, %s',
            request.client_name,
            request.position,
            request.company,
        )

    def _apply_consumption(self, sheet: xw.Sheet, request: ProposalRequest) -> None:
        sheet.range('D10').value = request.average_consumption

        sheet.range('D11').value = request.cost_per_kwh
        self.logger.info(
            'Valores escritos en D10 y D11: consumo=%s, costo=%s',
            request.average_consumption,
            request.cost_per_kwh,
        )
