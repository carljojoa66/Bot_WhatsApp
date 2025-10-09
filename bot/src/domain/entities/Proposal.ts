export interface ProposalInput {
    advisorName: string
    clientName: string
    position: string
    company: string
    address: string
    averageConsumptionKwh: number
    costPerKwh: number
    stratum: number
}

export interface ProposalMetrics {
    monthlyBilling: string
    peakPower: string
    panelCount: string
    panelPower: string
    projectTotalCost: string
}

export interface ProposalRecord extends ProposalInput, ProposalMetrics {}

export interface GeneratedProposal {
    documentPath: string
    metrics: ProposalMetrics
}
