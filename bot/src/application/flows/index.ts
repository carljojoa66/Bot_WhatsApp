import type { FlowDependencies, Flow } from './types.js'
import { createProposalFlows } from './proposalFlow.js'
import { createWelcomeFlow } from './welcomeFlow.js'
import { createExportFlow } from './exportFlow.js'
import { createNavigationFlow } from './navigationFlow.js'

export const buildFlows = (dependencies: FlowDependencies): Flow[] => {
    let welcomeFlow: Flow

    const proposalFlows = createProposalFlows(dependencies, {
        getWelcomeFlow: () => welcomeFlow,
    })

    const exportFlow = createExportFlow(dependencies)

    welcomeFlow = createWelcomeFlow({
        getProposalEntry: () => proposalFlows.askAdvisorFlow,
        getExportFlow: () => exportFlow,
    })

    const navigationFlow = createNavigationFlow({
        getWelcomeFlow: () => welcomeFlow,
    })

    return [
        welcomeFlow,
        navigationFlow,
        proposalFlows.askAdvisorFlow,
        proposalFlows.askClientFlow,
        proposalFlows.askPositionFlow,
        proposalFlows.askCompanyFlow,
        proposalFlows.askAddressFlow,
        proposalFlows.askConsumptionFlow,
        proposalFlows.askCostFlow,
        proposalFlows.askStratumFlow,
        proposalFlows.processProposalFlow,
        proposalFlows.askAnotherFlow,
        exportFlow,
    ]
}
