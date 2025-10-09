from __future__ import annotations

from proposal_service.domain.models import ProposalRequest
from proposal_service.exceptions import ProposalServiceError
from proposal_service.services.proposal_generator import ProposalGeneratorService


def prompt_float(message: str) -> float:
    while True:
        value = input(message).strip()
        try:
            return float(value.replace(',', '.'))
        except ValueError:
            print('Valor inválido, intenta nuevamente.')


def main() -> None:
    client_name = input('Nombre del cliente: ').strip()
    position = input('Cargo: ').strip()
    company = input('Empresa: ').strip()
    consumption = prompt_float('Consumo promedio mensual (kWh): ')
    cost = prompt_float('Costo kWh (factura): ')
    stratum = int(prompt_float('Estrato (1-6): '))

    request = ProposalRequest(
        client_name=client_name,
        position=position,
        company=company,
        average_consumption=consumption,
        cost_per_kwh=cost,
        stratum=stratum,
    )

    service = ProposalGeneratorService()
    try:
        result = service.generate(request)
    except ProposalServiceError as error:
        print(f'No se pudo generar la propuesta: {error}')
        return

    print('\nPropuesta generada correctamente.')
    print(f'PDF: {result.documents.pdf_path}')
    for label, value in result.metrics.items():
        print(f'{label}: {value}')


if __name__ == '__main__':
    main()
