import { createBot, createProvider, createFlow } from '@builderbot/bot'
import { JsonFileDB as Database } from '@builderbot/database-json'
import { BaileysProvider as Provider } from '@builderbot/provider-baileys'
import { buildFlows } from '~/application/flows/index.js'
import { GenerateProposalUseCase } from '~/application/use-cases/GenerateProposalUseCase.js'
import { ExportProposalsUseCase } from '~/application/use-cases/ExportProposalsUseCase.js'
import { SqliteProposalRepository } from '~/infrastructure/database/SqliteProposalRepository.js'
import { PythonProposalGenerator } from '~/infrastructure/python/PythonProposalGenerator.js'
import { environment } from '~/config/environment.js'
import { logger } from '~/shared/logger.js'

const bootstrap = async () => {
    const repository = new SqliteProposalRepository()
    const generator = new PythonProposalGenerator()

    const generateProposal = new GenerateProposalUseCase(generator, repository)
    const exportProposals = new ExportProposalsUseCase(repository)

    const flows = buildFlows({ generateProposal, exportProposals })

    const adapterFlow = createFlow(flows)
    const adapterProvider = createProvider(Provider)
    const adapterDB = new Database({ filename: 'db.json' })

    const { handleCtx, httpServer } = await createBot({
        flow: adapterFlow,
        provider: adapterProvider,
        database: adapterDB,
    })

    adapterProvider.server.post(
        '/v1/messages',
        handleCtx(async (bot, req, res) => {
            const { number, message, urlMedia } = req.body
            await bot.sendMessage(number, message, { media: urlMedia ?? null })
            res.end('sended')
        }),
    )

    adapterProvider.server.post(
        '/v1/register',
        handleCtx(async (bot, req, res) => {
            const { number, name } = req.body
            await bot.dispatch('REGISTER_FLOW', { from: number, name })
            res.end('trigger')
        }),
    )

    adapterProvider.server.post(
        '/v1/samples',
        handleCtx(async (bot, req, res) => {
            const { number, name } = req.body
            await bot.dispatch('SAMPLES', { from: number, name })
            res.end('trigger')
        }),
    )

    adapterProvider.server.post(
        '/v1/blacklist',
        handleCtx(async (bot, req, res) => {
            const { number, intent } = req.body
            if (intent === 'remove') bot.blacklist.remove(number)
            if (intent === 'add') bot.blacklist.add(number)

            res.writeHead(200, { 'Content-Type': 'application/json' })
            res.end(JSON.stringify({ status: 'ok', number, intent }))
        }),
    )

    httpServer(environment.port)

    logger.info(`Bot server listening on port ${environment.port}`)

    const shutdown = async () => {
        logger.info('Shutting down gracefully...')
        await repository.dispose().catch((error) => {
            logger.error('Error while closing repository', { error })
        })
        process.exit(0)
    }

    process.on('SIGINT', shutdown)
    process.on('SIGTERM', shutdown)
}

bootstrap().catch((error) => {
    logger.error('Fatal error while bootstrapping the bot', { error })
    process.exit(1)
})
