import { join } from 'path'
import { createBot, createProvider, createFlow, addKeyword, utils } from '@builderbot/bot'
import { JsonFileDB as Database } from '@builderbot/database-json'
import { BaileysProvider as Provider } from '@builderbot/provider-baileys'
import { spawn } from 'child_process'
import * as fs from 'fs'

const PORT = process.env.PORT ?? 3008

const welcomeFlow = addKeyword<Provider, Database>(['hi', 'hello', 'hola'])
    .addAnswer(`🙌 ¡Hola! Bienvenido al bot de propuestas. 🚀`)
    .addAnswer(
        [
            'Selecciona una opción:',
            '1️⃣ Generar propuesta preliminar ON GRID',
        ].join('\n'),
        { capture: true },
        async (ctx, { gotoFlow, flowDynamic }) => {
            if (ctx.body === '1') {
                return gotoFlow(proposalFlow)
            } else {
                await flowDynamic('❌ Opción no válida. Responde con 1.')
            }
        }
    )

const proposalFlow = addKeyword<Provider, Database>(utils.setEvent('PROPOSAL_FLOW'))
    .addAnswer('📝 Vamos a generar una propuesta. ¿Cuál es el nombre del cliente?', { capture: true }, async (ctx, { state }) => {
        await state.update({ nombre_cliente: ctx.body })
    })
    .addAnswer('👔 ¿Cuál es el cargo?', { capture: true }, async (ctx, { state }) => {
        await state.update({ cargo: ctx.body })
    })
    .addAnswer('🏢 ¿Cuál es la empresa?', { capture: true }, async (ctx, { state }) => {
        await state.update({ empresa: ctx.body })
    })
    .addAnswer('⚡ ¿Cuál es el consumo promedio mensual (kWh)?', { capture: true }, async (ctx, { state }) => {
        await state.update({ consumo_promedio: ctx.body })
    })
    .addAnswer('💰 ¿Cuál es el costo Kw/h (factura)?', { capture: true }, async (ctx, { state }) => {
        await state.update({ costo_kwh: ctx.body })
    })
    .addAnswer(
        [
            'Elige el estrato:',
            '1. Estrato 1',
            '2. Estrato 2',
            '3. Estrato 3',
            '4. Estrato 4',
            '5. Estrato 5',
            '6. Estrato 6'
        ].join('\n'),
        { capture: true },
        async (ctx, { state }) => {
            await state.update({ estrato: ctx.body })
        }
    )
    .addAction(async (ctx, { flowDynamic, state, provider }) => {
        const { nombre_cliente, cargo, empresa, consumo_promedio, costo_kwh, estrato } = state.getMyState()
        await flowDynamic('⏳ Generando propuesta, por favor espera...')

        await new Promise<void>((resolve, reject) => {
            const pythonProcess = spawn('python', ['campos.py', nombre_cliente, cargo, empresa, consumo_promedio, costo_kwh, estrato], { cwd: join(process.cwd(), '..', '..') })

            let output = ''
            pythonProcess.stdout.on('data', (data) => {
                output += data.toString()
            })

            pythonProcess.stderr.on('data', (data) => {
                console.error(`Error: ${data}`)
            })

            pythonProcess.on('close', async (code) => {
                console.log('Python script exit code:', code)
                console.log('Python script output:', output)
                if (code === 0) {
                    const lines = output.trim().split('\n')
                    const wordPathLine = lines.find(line => line.includes('.pdf'))
                    const wordPath = wordPathLine ? wordPathLine.trim() : null
                    console.log('Detected word path:', wordPath)
                    if (wordPath && fs.existsSync(wordPath)) {
                        await provider.sendMessage(ctx.from, '✅ Propuesta generada. Enviando archivo...', { media: wordPath })
                    } else {
                        console.log('File does not exist at path:', wordPath)
                        await flowDynamic('Error: No se encontró el archivo generado.')
                    }
                } else {
                    await flowDynamic('Error al generar la propuesta.')
                }
                resolve()
            })

            pythonProcess.on('error', (err) => {
                console.error('Failed to start Python process:', err)
                reject(err)
            })
        })
    })
    .addAnswer('🔄 ¿Quieres generar otra propuesta preliminar? (si/no)', { capture: true }, async (ctx, { gotoFlow, flowDynamic }) => {
        if (ctx.body.toLowerCase().includes('si')) {
            await flowDynamic('👍 Entendido, comenzamos de nuevo.')
            return gotoFlow(proposalFlow)
        } else {
            await flowDynamic('👋 ¡Hasta luego! Si necesitas algo más, escríbeme.')
        }
    })

const main = async () => {
    const adapterFlow = createFlow([welcomeFlow, proposalFlow])
    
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
            return res.end('sended')
        })
    )

    adapterProvider.server.post(
        '/v1/register',
        handleCtx(async (bot, req, res) => {
            const { number, name } = req.body
            await bot.dispatch('REGISTER_FLOW', { from: number, name })
            return res.end('trigger')
        })
    )

    adapterProvider.server.post(
        '/v1/samples',
        handleCtx(async (bot, req, res) => {
            const { number, name } = req.body
            await bot.dispatch('SAMPLES', { from: number, name })
            return res.end('trigger')
        })
    )

    adapterProvider.server.post(
        '/v1/blacklist',
        handleCtx(async (bot, req, res) => {
            const { number, intent } = req.body
            if (intent === 'remove') bot.blacklist.remove(number)
            if (intent === 'add') bot.blacklist.add(number)

            res.writeHead(200, { 'Content-Type': 'application/json' })
            return res.end(JSON.stringify({ status: 'ok', number, intent }))
        })
    )

    httpServer(+PORT)
}

main()
