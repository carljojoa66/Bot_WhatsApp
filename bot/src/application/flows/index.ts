import type { FlowDependencies, Flow } from './types.js'
import { createProposalFlows } from './proposalFlow.js'
import { createWelcomeFlow } from './welcomeFlow.js'
import { createExportFlow } from './exportFlow.js'
import { createNavigationFlow } from './navigationFlow.js'

export const buildFlows = (dependencies: FlowDependencies): Flow[] => {
    const flowRegistry: { welcome?: Flow } = {}

    const proposalFlows = createProposalFlows(dependencies, {
        getWelcomeFlow: () => flowRegistry.welcome!,
    })

    const exportFlow = createExportFlow(dependencies)

    const welcomeFlow = createWelcomeFlow({
        getProposalEntry: () => proposalFlows.askAdvisorFlow,
        getExportFlow: () => exportFlow,
    })

    flowRegistry.welcome = welcomeFlow

    const navigationFlow = createNavigationFlow({
        getWelcomeFlow: () => flowRegistry.welcome!,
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
