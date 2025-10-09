import type { ProposalRecord } from '../entities/Proposal.js'

export interface ProposalRepository {
    save(record: ProposalRecord): Promise<void>
    exportAll(): Promise<string>
    dispose(): Promise<void>
}
