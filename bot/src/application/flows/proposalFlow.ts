import { addKeyword, utils } from '@builderbot/bot'
import type { JsonFileDB as Database } from '@builderbot/database-json'
import type { BaileysProvider as Provider } from '@builderbot/provider-baileys'

import type { FlowDependencies, ConversationState, Flow } from './types.js'
import { ValidationError } from '~/shared/errors/ValidationError.js'
import { AppError } from '~/shared/errors/AppError.js'
import { logger } from '~/shared/logger.js'

interface ProposalFlowOptions {
    getWelcomeFlow: () => Flow
}

const ensureNonEmpty = async (
    value: string,
    errorMessage: string,
    flowDynamic: (message: string) => Promise<void>,
    gotoFlow: (flow: Flow) => Promise<void>,
    retryFlow: Flow,
): Promise<boolean> => {
    if (value.trim().length === 0) {
        await flowDynamic(errorMessage)
        await gotoFlow(retryFlow)
        return false
    }
    return true
}

export const createProposalFlows = (
    dependencies: FlowDependencies,
    options: ProposalFlowOptions,
) => {
    const askAdvisorFlow = addKeyword<Provider, Database>(utils.setEvent('ASK_ADVISOR')).addAnswer(
        'Vamos a generar una propuesta. ¿Cuál es el nombre del asesor?',
        { capture: true },
        async (ctx, { state, gotoFlow, flowDynamic }) => {
            const isValid = await ensureNonEmpty(
                ctx.body,
                'Por favor ingresa un nombre válido para el asesor.',
                flowDynamic,
                gotoFlow,
                askAdvisorFlow,
            )
            if (!isValid) return
            await state.update<ConversationState>({ advisorName: ctx.body.trim() })
            await gotoFlow(askClientFlow)
        },
    )

    const askClientFlow = addKeyword<Provider, Database>(utils.setEvent('ASK_CLIENT')).addAnswer(
        '¿Cuál es el nombre del cliente?',
        { capture: true },
        async (ctx, { state, gotoFlow, flowDynamic }) => {
            const isValid = await ensureNonEmpty(
                ctx.body,
                'Por favor ingresa un nombre válido para el cliente.',
                flowDynamic,
                gotoFlow,
                askClientFlow,
            )
            if (!isValid) return
            await state.update<ConversationState>({ clientName: ctx.body.trim() })
            await gotoFlow(askPositionFlow)
        },
    )

    const askPositionFlow = addKeyword<Provider, Database>(utils.setEvent('ASK_POSITION')).addAnswer(
        '¿Cuál es el cargo?',
        { capture: true },
        async (ctx, { state, gotoFlow, flowDynamic }) => {
            const isValid = await ensureNonEmpty(
                ctx.body,
                'Por favor ingresa un cargo válido.',
                flowDynamic,
                gotoFlow,
                askPositionFlow,
            )
            if (!isValid) return
            await state.update<ConversationState>({ position: ctx.body.trim() })
            await gotoFlow(askCompanyFlow)
        },
    )

    const askCompanyFlow = addKeyword<Provider, Database>(utils.setEvent('ASK_COMPANY')).addAnswer(
        '¿Cuál es la empresa?',
        { capture: true },
        async (ctx, { state, gotoFlow, flowDynamic }) => {
            const isValid = await ensureNonEmpty(
                ctx.body,
                'Por favor ingresa un nombre válido para la empresa.',
                flowDynamic,
                gotoFlow,
                askCompanyFlow,
            )
            if (!isValid) return
            await state.update<ConversationState>({ company: ctx.body.trim() })
            await gotoFlow(askAddressFlow)
        },
    )

    const askAddressFlow = addKeyword<Provider, Database>(utils.setEvent('ASK_ADDRESS')).addAnswer(
        '¿Cuál es la dirección?',
        { capture: true },
        async (ctx, { state, gotoFlow, flowDynamic }) => {
            const isValid = await ensureNonEmpty(
                ctx.body,
                'Por favor ingresa una dirección válida.',
                flowDynamic,
                gotoFlow,
                askAddressFlow,
            )
            if (!isValid) return
            await state.update<ConversationState>({ address: ctx.body.trim() })
            await gotoFlow(askConsumptionFlow)
        },
    )

    const askConsumptionFlow = addKeyword<Provider, Database>(
        utils.setEvent('ASK_CONSUMPTION'),
    ).addAnswer(
        '¿Cuál es el consumo promedio mensual (kWh)?',
        { capture: true },
        async (ctx, { state, gotoFlow, flowDynamic }) => {
            if (Number.isNaN(Number.parseFloat(ctx.body.replace(',', '.')))) {
                await flowDynamic(
                    'Por favor ingresa un número válido mayor a 0 para el consumo promedio mensual (kWh).',
                )
                await gotoFlow(askConsumptionFlow)
                return
            }
            await state.update<ConversationState>({ averageConsumption: ctx.body.trim() })
            await gotoFlow(askCostFlow)
        },
    )

    const askCostFlow = addKeyword<Provider, Database>(utils.setEvent('ASK_COST')).addAnswer(
        '¿Cuál es el costo kWh (factura)?',
        { capture: true },
        async (ctx, { state, gotoFlow, flowDynamic }) => {
            if (Number.isNaN(Number.parseFloat(ctx.body.replace(',', '.')))) {
                await flowDynamic('Por favor ingresa un número válido mayor a 0 para el costo kWh.')
                await gotoFlow(askCostFlow)
                return
            }
            await state.update<ConversationState>({ costPerKwh: ctx.body.trim() })
            await gotoFlow(askStratumFlow)
        },
    )

    const askStratumFlow = addKeyword<Provider, Database>(utils.setEvent('ASK_STRATUM')).addAnswer(
        [
            'Elige el estrato socioeconómico:',
            '1. Estrato 1',
            '2. Estrato 2',
            '3. Estrato 3',
            '4. Estrato 4 (Industrial)',
            '5. Estrato 5 o 6 (Comercial)',
        ].join('\n'),
        { capture: true },
        async (ctx, { state, gotoFlow, flowDynamic }) => {
            const parsed = Number.parseInt(ctx.body, 10)
            if (!Number.isInteger(parsed) || parsed < 1 || parsed > 6) {
                await flowDynamic('Por favor elige un estrato válido (1-6).')
                await gotoFlow(askStratumFlow)
                return
            }
            await state.update<ConversationState>({ stratum: ctx.body.trim() })
            await gotoFlow(processProposalFlow)
        },
    )

    const processProposalFlow = addKeyword<Provider, Database>(
        utils.setEvent('PROCESS_PROPOSAL'),
    ).addAction(async (ctx, { flowDynamic, state, provider, gotoFlow }) => {
        const currentState = state.getMyState() as ConversationState
        await flowDynamic('Generando propuesta, por favor espera...')

        try {
            const result = await dependencies.generateProposal.execute({
                advisorName: currentState.advisorName ?? '',
                clientName: currentState.clientName ?? '',
                position: currentState.position ?? '',
                company: currentState.company ?? '',
                address: currentState.address ?? '',
                averageConsumption: currentState.averageConsumption ?? '',
                costPerKwh: currentState.costPerKwh ?? '',
                stratum: currentState.stratum ?? '',
            })

            await provider.sendMessage(ctx.from, '', { media: result.documentPath })
            await flowDynamic('Propuesta generada y almacenada correctamente.')
            await gotoFlow(askAnotherFlow)
        } catch (error) {
            if (error instanceof ValidationError) {
                await flowDynamic(error.message)
                await gotoFlow(askAdvisorFlow)
                return
            }
            const appError = error instanceof AppError ? error : undefined
            logger.error('Error generating proposal', { error })
            await flowDynamic(
                appError?.message ??
                    'Ocurrió un error inesperado al procesar la propuesta. Inténtalo de nuevo.',
            )
            await gotoFlow(options.getWelcomeFlow())
        }
    })

    const askAnotherFlow = addKeyword<Provider, Database>(utils.setEvent('ASK_ANOTHER')).addAnswer(
        '¿Quieres generar otra propuesta preliminar? (si/no)',
        { capture: true },
        async (ctx, { gotoFlow, flowDynamic }) => {
            if (ctx.body.toLowerCase().includes('si')) {
                await flowDynamic('Entendido, comenzamos de nuevo.')
                await gotoFlow(askAdvisorFlow)
                return
            }
            await flowDynamic('¡Hasta luego! Si necesitas algo más, escríbeme.')
            await gotoFlow(options.getWelcomeFlow())
        },
    )

    return {
        askAdvisorFlow,
        askClientFlow,
        askPositionFlow,
        askCompanyFlow,
        askAddressFlow,
        askConsumptionFlow,
        askCostFlow,
        askStratumFlow,
        processProposalFlow,
        askAnotherFlow,
    }
}
