import type { GeneratedProposal, ProposalInput } from '../entities/Proposal.js'

export interface ProposalGenerator {
    generate(payload: ProposalInput): Promise<GeneratedProposal>
}
