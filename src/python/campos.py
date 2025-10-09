from __future__ import annotations

import sys

from proposal_service.domain.models import ProposalRequest
from proposal_service.exceptions import ProposalServiceError
from proposal_service.services.proposal_generator import ProposalGeneratorService


def _print_summary(result) -> None:
    context = result.context
    metrics = result.metrics

    print('\nValores finales:')
    print(f"Nombre del Cliente (D8): {context.get('Cliente', '').strip()}")
    print(f"Cargo (H7): {context.get('Cargo', '')}")
    print(f"Empresa (H8): {context.get('Empresa', '')}")
    print(f"Consumo Promedio Mensual (D10): {context.get('consumo', '')}")
    print(f"COSTO Kw/h (FACTURA) (D11): {context.get('costo_kwh', '')}")
    print(f"Opción seleccionada (D14): {context.get('estrato', '')}")

    for label, value in metrics.items():
        print(f'{label}: {value}')


def main(argv: list[str]) -> int:
    if len(argv) < 6:
        print('Uso: python campos.py <nombre_cliente> <cargo> <empresa> <consumo_promedio> <costo_kwh> <estrato>')
        return 1

    try:
        request = ProposalRequest.from_cli(argv[:6])
    except ValueError as error:
        print(f'Error: {error}')
        return 1

    service = ProposalGeneratorService()
    try:
        result = service.generate(request)
    except ProposalServiceError as error:
        print(f'Error al generar la propuesta: {error}')
        return 1

    print(result.documents.pdf_path)
    _print_summary(result)
    return 0


if __name__ == '__main__':
    raise SystemExit(main(sys.argv[1:]))
