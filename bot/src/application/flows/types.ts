import { addKeyword } from '@builderbot/bot'
import type { JsonFileDB as Database } from '@builderbot/database-json'
import type { BaileysProvider as Provider } from '@builderbot/provider-baileys'

import type { GenerateProposalUseCase } from '~/application/use-cases/GenerateProposalUseCase.js'
import type { ExportProposalsUseCase } from '~/application/use-cases/ExportProposalsUseCase.js'

export type Flow = ReturnType<typeof addKeyword<Provider, Database>>

export interface FlowDependencies {
    readonly generateProposal: GenerateProposalUseCase
    readonly exportProposals: ExportProposalsUseCase
}

export interface ConversationState {
    advisorName?: string
    clientName?: string
    position?: string
    company?: string
    address?: string
    averageConsumption?: string
    costPerKwh?: string
    stratum?: string
}
