/**
 * @fileoverview Bot de WhatsApp para generación de propuestas de energía solar
 * Aplicando buenas prácticas de programación: separación de responsabilidades,
 * manejo de errores, documentación JSDoc y tipado implícito
 */

const { createBot, createProvider, createFlow, addKeyword } = require('@bot-whatsapp/bot')
const QRPortalWeb = require('@bot-whatsapp/portal')
const BaileysProvider = require('@bot-whatsapp/provider/baileys')
const JsonFileAdapter = require('@bot-whatsapp/database/json')

// Importar servicios y flujos
const PythonRunner = require('./services/pythonRunner')
const { createProposalFlow } = require('./flows/proposalFlow')
const { createHelpFlow } = require('./flows/helpFlow')
const { isProposalFlowActive } = require('./flows/proposal/flowState')

// Inicializar servicios
const pythonRunner = new PythonRunner()

// Crear instancias de los flujos con dependencias
const proposalFlow = createProposalFlow(pythonRunner)
const helpFlow = createHelpFlow()

const GREETING_REGEX = '/^\\s*(?:hola|ole|alo|buenos\\s+d[ií]as|buenas\\s+tardes|buenas\\s+noches|saludos|hey|hi|hello)\\s*$/i'

const flowPrincipal = addKeyword(GREETING_REGEX, { regex: true })
    .addAction(async (_, { state, endFlow }) => {
        try {
            if (isProposalFlowActive(state)) {
                return endFlow()
            }
        } catch (error) {
            console.error('Error validando estado antes del saludo:', error)
        }
    })
    .addAnswer('🙌 ¡Hola! Bienvenido al *Sistema de Cotizaciones*')
    .addAnswer(
        [
            '🎯 *Herramienta profesional para el área de ventas*',
            '',
            '🚀 *Funcionalidades:*',
            '• Generación automática de cotización utilizando plantillas de excel',
            '• Generación de propuestas en formato pdf',
            '',
            '👨‍💼 *Dirigido a:* Ejecutivos de ventas, asesores comerciales y equipos comerciales',
        ]
    )
    .addAnswer(
        [
            '📋 *Opciones Disponibles:*',
            '',
            '👉 *propuesta* - Para generar cotización',
            '👉 *ayuda* - Para guía de uso',
            '',
            '💡 *Consejo:* Escribe "propuesta" para comenzar con tu primera cotización profesional.',
        ],
        null,
        null,
        [proposalFlow, helpFlow]
    )

/**
 * Función principal que inicializa el bot con manejo de errores
 */
const main = async () => {
    try {
        console.log('🚀 Iniciando Bot de Energía Solar...')
        
        // Verificar disponibilidad de Python
        const isPythonAvailable = await pythonRunner.isPythonAvailable()
        if (!isPythonAvailable) {
            console.warn('⚠️  Python no está disponible. Las funcionalidades de propuesta pueden no funcionar correctamente.')
        }

        // Configurar adaptadores
        const adapterDB = new JsonFileAdapter()
        const adapterFlow = createFlow([flowPrincipal])
        const adapterProvider = createProvider(BaileysProvider)

        // Crear el bot
        createBot({
            flow: adapterFlow,
            provider: adapterProvider,
            database: adapterDB,
        })

        // Inicializar portal QR
        QRPortalWeb()
        
        console.log('✅ Bot iniciado correctamente')
        console.log('📱 Escanea el código QR para conectar WhatsApp')
        
    } catch (error) {
        console.error('❌ Error al inicializar el bot:', error)
        process.exit(1)
    }
}

// Manejo de señales para cierre graceful
process.on('SIGINT', () => {
    console.log('\n🛑 Cerrando bot...')
    process.exit(0)
})

process.on('SIGTERM', () => {
    console.log('\n🛑 Cerrando bot...')
    process.exit(0)
})

// Inicializar la aplicación
main().catch((error) => {
    console.error('❌ Error fatal:', error)
    process.exit(1)
})
