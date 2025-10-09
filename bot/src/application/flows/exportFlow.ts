import { addKeyword, utils } from '@builderbot/bot'
import type { JsonFileDB as Database } from '@builderbot/database-json'
import type { BaileysProvider as Provider } from '@builderbot/provider-baileys'

import type { FlowDependencies } from './types.js'
import { AppError } from '~/shared/errors/AppError.js'
import { logger } from '~/shared/logger.js'

export const createExportFlow = (dependencies: FlowDependencies) =>
    addKeyword<Provider, Database>(utils.setEvent('EXPORT_FLOW')).addAction(
        async (ctx, { flowDynamic, provider }) => {
            try {
                const result = await dependencies.exportProposals.execute()
                await provider.sendMessage(ctx.from, 'Exportando datos...', { media: result.filePath })
                await flowDynamic('Datos exportados exitosamente.')
            } catch (error) {
                const appError = error instanceof AppError ? error : undefined
                logger.error('Error exporting proposals', { error })
                await flowDynamic(
                    appError?.message ?? 'Error al exportar los datos. Inténtalo de nuevo más tarde.',
                )
            }
        },
    )
