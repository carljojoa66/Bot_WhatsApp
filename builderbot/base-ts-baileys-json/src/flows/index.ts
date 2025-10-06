import { PythonRunner } from '../services/pythonRunner.js'

import { createProposalFlow } from './proposalFlow.js'
import { createWelcomeFlow } from './welcomeFlow.js'
import type { Flow } from './types.js'

export const buildFlows = (pythonRunner: PythonRunner): Flow[] => {
    const flowRegistry: { proposal?: Flow } = {}
    const proposalFlow = createProposalFlow(pythonRunner, () => flowRegistry.proposal ?? proposalFlow)
    flowRegistry.proposal = proposalFlow
    const welcomeFlow = createWelcomeFlow(proposalFlow)
    return [welcomeFlow, proposalFlow]
}
