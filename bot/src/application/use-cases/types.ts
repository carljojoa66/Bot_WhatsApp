import type { ProposalMetrics } from '~/domain/entities/Proposal.js'

export interface GenerateProposalCommand {
    advisorName: string
    clientName: string
    position: string
    company: string
    address: string
    averageConsumption: string
    costPerKwh: string
    stratum: string
}

export interface GenerateProposalResult {
    documentPath: string
    metrics: ProposalMetrics
}

export interface ExportProposalsResult {
    filePath: string
}
