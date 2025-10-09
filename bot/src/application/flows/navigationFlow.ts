import { addKeyword } from '@builderbot/bot'
import type { JsonFileDB as Database } from '@builderbot/database-json'
import type { BaileysProvider as Provider } from '@builderbot/provider-baileys'

import type { Flow } from './types.js'

interface NavigationFlowOptions {
    getWelcomeFlow: () => Flow
}

export const createNavigationFlow = (options: NavigationFlowOptions): Flow =>
    addKeyword<Provider, Database>(['cancelar', 'volver', 'menu'])
        .addAnswer('Regresando al menú principal.')
        .addAction(async (_ctx, { gotoFlow }) => {
            return gotoFlow(options.getWelcomeFlow())
        })
