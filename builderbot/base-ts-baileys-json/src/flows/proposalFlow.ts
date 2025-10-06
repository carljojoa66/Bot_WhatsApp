import { addKeyword, utils } from '@builderbot/bot'
import type { JsonFileDB as Database } from '@builderbot/database-json'
import type { BaileysProvider as Provider } from '@builderbot/provider-baileys'

import { PythonRunner } from '../services/pythonRunner.js'

type Flow = ReturnType<typeof addKeyword<Provider, Database>>

interface ProposalState {
    nombre_cliente?: string
    cargo?: string
    empresa?: string
    consumo_promedio?: string
    costo_kwh?: string
    estrato?: string
}

const STRATUM_MENU = [
    'Elige el estrato:',
    '1. Estrato 1',
    '2. Estrato 2',
    '3. Estrato 3',
    '4. Estrato 4',
    '5. Estrato 5',
    '6. Estrato 6',
].join('\n')

export const createProposalFlow = (
    pythonRunner: PythonRunner,
    getSelfFlow: () => Flow,
) =>
    addKeyword<Provider, Database>(utils.setEvent('PROPOSAL_FLOW'))
        .addAnswer('📝 Vamos a generar una propuesta. ¿Cuál es el nombre del cliente?', { capture: true }, async (ctx, { state }) => {
            await state.update<ProposalState>({ nombre_cliente: ctx.body })
        })
        .addAnswer('👔 ¿Cuál es el cargo?', { capture: true }, async (ctx, { state }) => {
            await state.update<ProposalState>({ cargo: ctx.body })
        })
        .addAnswer('🏢 ¿Cuál es la empresa?', { capture: true }, async (ctx, { state }) => {
            await state.update<ProposalState>({ empresa: ctx.body })
        })
        .addAnswer('⚡ ¿Cuál es el consumo promedio mensual (kWh)?', { capture: true }, async (ctx, { state }) => {
            await state.update<ProposalState>({ consumo_promedio: ctx.body })
        })
        .addAnswer('💰 ¿Cuál es el costo Kw/h (factura)?', { capture: true }, async (ctx, { state }) => {
            await state.update<ProposalState>({ costo_kwh: ctx.body })
        })
        .addAnswer(STRATUM_MENU, { capture: true }, async (ctx, { state }) => {
            await state.update<ProposalState>({ estrato: ctx.body })
        })
        .addAction(async (ctx, { flowDynamic, state, provider }) => {
            const currentState = state.getMyState() as ProposalState
            const requiredFields: (keyof ProposalState)[] = [
                'nombre_cliente',
                'cargo',
                'empresa',
                'consumo_promedio',
                'costo_kwh',
                'estrato',
            ]

            const missing = requiredFields.filter((field) => !currentState[field])
            if (missing.length > 0) {
                await flowDynamic('❌ Faltan datos para generar la propuesta. Intenta de nuevo.')
                return
            }

            await flowDynamic('⏳ Generando propuesta, por favor espera...')

            try {
                const pythonArgs = [
                    currentState.nombre_cliente!,
                    currentState.cargo!,
                    currentState.empresa!,
                    currentState.consumo_promedio!,
                    currentState.costo_kwh!,
                    currentState.estrato!,
                ]

                const { documentPath } = await pythonRunner.generateProposal(pythonArgs)

                if (documentPath) {
                    await provider.sendMessage(ctx.from, '✅ Propuesta generada. Enviando archivo...', {
                        media: documentPath,
                    })
                } else {
                    await flowDynamic('Error: No se encontró el archivo generado.')
                }
            } catch (error) {
                console.error('Error while generating proposal:', error)
                await flowDynamic('Error al generar la propuesta.')
            }
        })
        .addAnswer('🔄 ¿Quieres generar otra propuesta preliminar? (si/no)', { capture: true }, async (ctx, { gotoFlow, flowDynamic }) => {
            if (ctx.body.toLowerCase().includes('si')) {
                await flowDynamic('👍 Entendido, comenzamos de nuevo.')
                return gotoFlow(getSelfFlow())
            }

            await flowDynamic('👋 ¡Hasta luego! Si necesitas algo más, escríbeme.')
        })
