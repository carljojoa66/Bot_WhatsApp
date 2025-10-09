import type { ProposalRepository } from '~/domain/repositories/ProposalRepository.js'
import { logger } from '~/shared/logger.js'
import type { ExportProposalsResult } from './types.js'

export class ExportProposalsUseCase {
    constructor(private readonly repository: ProposalRepository) {}

    async execute(): Promise<ExportProposalsResult> {
        logger.info('Exporting proposals to Excel')
        const filePath = await this.repository.exportAll()
        logger.info('Proposals exported successfully', { context: { filePath } })
        return { filePath }
    }
}
