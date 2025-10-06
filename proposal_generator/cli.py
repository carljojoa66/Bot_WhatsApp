from __future__ import annotations

import argparse
import logging
from dataclasses import replace

from .config import AppConfig, load_config
from .logging_config import configure_logging
from .models import ClientInput
from .runner import run_generation


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Genera propuestas preliminares a partir de Excel")
    parser.add_argument("nombre_cliente", help="Nombre del cliente")
    parser.add_argument("cargo", help="Cargo del contacto")
    parser.add_argument("empresa", help="Empresa del cliente")
    parser.add_argument("consumo_promedio", help="Consumo promedio mensual (kWh)")
    parser.add_argument("costo_kwh", help="Costo del kWh (factura)")
    parser.add_argument("estrato", type=int, help="Número de opción para el estrato")
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Activa el modo detallado de logging",
    )
    parser.add_argument(
        "--close-excel",
        action="store_true",
        help="Cierra el archivo Excel al finalizar (por defecto queda abierto configurado por Windows)",
    )
    return parser


def _apply_cli_flags(config: AppConfig, args: argparse.Namespace) -> AppConfig:
    if not args.close_excel:
        return config
    return replace(config, close_workbook_on_finish=True)


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    configure_logging(level=logging.DEBUG if args.verbose else logging.INFO, force=True)
    config = _apply_cli_flags(load_config(), args)

    client_input = ClientInput(
        client_name=args.nombre_cliente,
        role=args.cargo,
        company=args.empresa,
        monthly_consumption=args.consumo_promedio,
        energy_cost=args.costo_kwh,
        stratum_option=args.estrato,
    )

    result = run_generation(client_input, config)
    print(result.best_document)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
