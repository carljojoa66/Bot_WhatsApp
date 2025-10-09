import type { ProposalGenerator } from '~/domain/services/ProposalGenerator.js'
import type { ProposalRepository } from '~/domain/repositories/ProposalRepository.js'
import type { ProposalRecord } from '~/domain/entities/Proposal.js'
import { ValidationError } from '~/shared/errors/ValidationError.js'
import { logger } from '~/shared/logger.js'
import type { GenerateProposalCommand, GenerateProposalResult } from './types.js'

const REQUIRED_FIELDS: Array<keyof GenerateProposalCommand> = [
    'advisorName',
    'clientName',
    'position',
    'company',
    'address',
    'averageConsumption',
    'costPerKwh',
    'stratum',
]

const parseNumber = (value: string, field: string): number => {
    const parsed = Number.parseFloat(value.replace(',', '.'))
    if (Number.isNaN(parsed) || parsed <= 0) {
        throw new ValidationError(`El campo ${field} debe ser un número mayor que cero.`)
    }
    return parsed
}

const parseStratum = (value: string): number => {
    const parsed = Number.parseInt(value, 10)
    if (!Number.isInteger(parsed) || parsed < 1 || parsed > 6) {
        throw new ValidationError('El estrato debe estar entre 1 y 6.')
    }
    return parsed
}

export class GenerateProposalUseCase {
    constructor(
        private readonly generator: ProposalGenerator,
        private readonly repository: ProposalRepository,
    ) {}

    async execute(command: GenerateProposalCommand): Promise<GenerateProposalResult> {
        REQUIRED_FIELDS.forEach((field) => {
            if (!command[field] || command[field].trim().length === 0) {
                throw new ValidationError(`El campo ${field} es obligatorio.`)
            }
        })

        const proposalInput = {
            advisorName: command.advisorName.trim(),
            clientName: command.clientName.trim(),
            position: command.position.trim(),
            company: command.company.trim(),
            address: command.address.trim(),
            averageConsumptionKwh: parseNumber(command.averageConsumption, 'consumo promedio'),
            costPerKwh: parseNumber(command.costPerKwh, 'costo kWh'),
            stratum: parseStratum(command.stratum),
        }

        logger.info('Generating proposal', {
            context: { client: proposalInput.clientName, stratum: proposalInput.stratum },
        })

        const generated = await this.generator.generate(proposalInput)

        const record: ProposalRecord = {
            ...proposalInput,
            monthlyBilling: generated.metrics.monthlyBilling,
            peakPower: generated.metrics.peakPower,
            panelCount: generated.metrics.panelCount,
            panelPower: generated.metrics.panelPower,
            projectTotalCost: generated.metrics.projectTotalCost,
        }

        await this.repository.save(record)

        logger.info('Proposal generated successfully', {
            context: { client: record.clientName, file: generated.documentPath },
        })

        return {
            documentPath: generated.documentPath,
            metrics: generated.metrics,
        }
    }
}
