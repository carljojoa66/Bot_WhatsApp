import { addKeyword } from '@builderbot/bot'
import type { JsonFileDB as Database } from '@builderbot/database-json'
import type { BaileysProvider as Provider } from '@builderbot/provider-baileys'

import type { Flow } from './types.js'

export const createWelcomeFlow = (proposalFlow: Flow) =>
    addKeyword<Provider, Database>(['hi', 'hello', 'hola'])
        .addAnswer('🙌 ¡Hola! Bienvenido al bot de propuestas. 🚀')
        .addAnswer(
            ['Selecciona una opción:', '1️⃣ Generar propuesta preliminar ON GRID'].join('\n'),
            { capture: true },
            async (ctx, { gotoFlow, flowDynamic }) => {
                if (ctx.body === '1') {
                    return gotoFlow(proposalFlow)
                }
                await flowDynamic('❌ Opción no válida. Responde con 1.')
            },
        )
