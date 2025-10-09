import { addKeyword } from '@builderbot/bot'
import type { JsonFileDB as Database } from '@builderbot/database-json'
import type { BaileysProvider as Provider } from '@builderbot/provider-baileys'

import type { Flow } from './types.js'

interface WelcomeFlowOptions {
    getProposalEntry: () => Flow
    getExportFlow: () => Flow
}

export const createWelcomeFlow = (options: WelcomeFlowOptions): Flow => {
    const welcomeFlow = addKeyword<Provider, Database>(['hi', 'hello', 'hola'])
        .addAnswer('¡Hola! Bienvenido al bot de propuestas.')
        .addAnswer(
            [
                'Selecciona una opción:',
                '1. Generar propuesta preliminar ON GRID',
                '2. Exportar datos a Excel',
            ].join('\n'),
            { capture: true },
            async (ctx, { gotoFlow, flowDynamic }) => {
                if (ctx.body === '1') {
                    await gotoFlow(options.getProposalEntry())
                    return
                }
                if (ctx.body === '2') {
                    await gotoFlow(options.getExportFlow())
                    return
                }
                await flowDynamic('Opción no válida. Por favor responde con 1 o 2.')
                await gotoFlow(welcomeFlow)
            },
        )

    return welcomeFlow
}
