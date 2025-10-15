/**
 * @fileoverview Flujo de generación de propuestas comerciales.
 * Descompone responsabilidades para seguir principios SOLID y facilitar la escalabilidad.
 */

const { addKeyword } = require('@bot-whatsapp/bot')
const {
    PROPOSAL_KEYWORDS,
    STRATUM_MENU,
    ProposalStep,
} = require('./proposal/constants')
const {
    getProposalStateSnapshot,
    markProposalFlowStart,
    persistProposalData,
    updateProposalStep,
    clearProposalState,
} = require('./proposal/flowState')
const { handleCancellation, isCancellationRequest } = require('./proposal/cancellation')
const {
    validateClientName,
    validatePosition,
    validateCompany,
    validateConsumption,
    validateCost,
    validateStratum,
} = require('./proposal/validators')
const { ProposalValidationError } = require('./proposal/errors')

/**
 * @typedef {Object} ProposalState
 * @property {string} [nombre_cliente]
 * @property {string} [cargo]
 * @property {string} [empresa]
 * @property {string} [consumo_promedio]
 * @property {string} [costo_kwh]
 * @property {string} [estrato]
 */

const REQUIRED_FIELDS = [
    ProposalStep.NAME,
    ProposalStep.POSITION,
    ProposalStep.COMPANY,
    ProposalStep.CONSUMPTION,
    ProposalStep.COST,
    ProposalStep.STRATUM,
]

/**
 * Valida que todos los campos requeridos estén presentes en el estado.
 * @param {ProposalState} state
 * @returns {string[]}
 */
function validateProposalState(state) {
    return REQUIRED_FIELDS.filter(field => !state[field])
}

/**
 * Crea el flujo de propuesta con manejo de cancelación.
 * @param {Object} pythonRunner - Instancia del PythonRunner
 * @returns {Object} Flujo de propuesta configurado
 */
function createProposalFlow(pythonRunner) {
    return addKeyword(PROPOSAL_KEYWORDS)
        .addAnswer(
            [
                '💼 *GENERADOR DE PROPUESTAS COMERCIALES*',
                '',
                '💡 *Nota:* Escribe "terminar" en cualquier momento para cancelar la cotización.',
            ],
            null,
            async (_, { state }) => {
                try {
                    await markProposalFlowStart(state)
                } catch (error) {
                    console.error('Error inicializando estado de propuesta:', error)
                }
            }
        )
        .addAnswer(
            [
                '👤 *Paso 1:* ¿Cuál es el nombre completo del cliente?',
                '',
            ],
            { capture: true },
            async (ctx, { state, flowDynamic }) => {
                try {
                    const userInput = ctx.body || ''
                    if (isCancellationRequest(userInput)) {
                        await handleCancellation(flowDynamic, state)
                        return
                    }
                    const clientName = validateClientName(userInput)
                    await persistProposalData(
                        state,
                        { [ProposalStep.NAME]: clientName },
                        ProposalStep.POSITION
                    )
                } catch (error) {
                    if (error instanceof ProposalValidationError) {
                        await flowDynamic(error.userMessage, { continue: false })
                        return
                    }
                    console.error('Error actualizando estado:', error)
                }
            }
        )
        .addAnswer(
            '💼 *Paso 2:* ¿Cuál es el cargo o posición del cliente en la empresa?',
            { capture: true },
            async (ctx, { state, flowDynamic }) => {
                try {
                    const userInput = ctx.body || ''
                    if (isCancellationRequest(userInput)) {
                        await handleCancellation(flowDynamic, state)
                        return
                    }
                    const role = validatePosition(userInput)
                    await persistProposalData(
                        state,
                        { [ProposalStep.POSITION]: role },
                        ProposalStep.COMPANY
                    )
                } catch (error) {
                    if (error instanceof ProposalValidationError) {
                        await flowDynamic(error.userMessage, { continue: false })
                        return
                    }
                    console.error('Error actualizando estado:', error)
                }
            }
        )
        .addAnswer(
            '🏢 *Paso 3:* ¿Cuál es el nombre de la empresa del cliente?',
            { capture: true },
            async (ctx, { state, flowDynamic }) => {
                try {
                    const userInput = ctx.body || ''
                    if (isCancellationRequest(userInput)) {
                        await handleCancellation(flowDynamic, state)
                        return
                    }
                    const company = validateCompany(userInput)
                    await persistProposalData(
                        state,
                        { [ProposalStep.COMPANY]: company },
                        ProposalStep.CONSUMPTION
                    )
                } catch (error) {
                    if (error instanceof ProposalValidationError) {
                        await flowDynamic(error.userMessage, { continue: false })
                        return
                    }
                    console.error('Error actualizando estado:', error)
                }
            }
        )
        .addAnswer(
            [
                '⚡ *Paso 4:* Información Energética',
                '',
                '¿Cuál es el consumo promedio mensual en kWh?',
                '(Puedes encontrar este dato en la factura de energía del cliente)',
            ],
            { capture: true },
            async (ctx, { state, flowDynamic }) => {
                try {
                    const userInput = ctx.body || ''
                    if (isCancellationRequest(userInput)) {
                        await handleCancellation(flowDynamic, state)
                        return
                    }
                    const consumption = validateConsumption(userInput)
                    await persistProposalData(
                        state,
                        { [ProposalStep.CONSUMPTION]: consumption },
                        ProposalStep.COST
                    )
                } catch (error) {
                    if (error instanceof ProposalValidationError) {
                        await flowDynamic(error.userMessage, { continue: false })
                        return
                    }
                    console.error('Error validando consumo:', error)
                }
            }
        )
        .addAnswer(
            [
                '💰 *Paso 5:* Costo Energético Actual',
                '',
                '¿Cuál es el costo por kWh en la factura actual?',
                '(Valor en pesos colombianos, ejemplo: 850)',
            ],
            { capture: true },
            async (ctx, { state, flowDynamic }) => {
                try {
                    const userInput = ctx.body || ''
                    if (isCancellationRequest(userInput)) {
                        await handleCancellation(flowDynamic, state)
                        return
                    }
                    const cost = validateCost(userInput)
                    await persistProposalData(
                        state,
                        { [ProposalStep.COST]: cost },
                        ProposalStep.STRATUM
                    )
                } catch (error) {
                    if (error instanceof ProposalValidationError) {
                        await flowDynamic(error.userMessage, { continue: false })
                        return
                    }
                    console.error('Error validando costo:', error)
                }
            }
        )
        .addAnswer(
            [
                '🏠 *Paso 6:* Estrato Socioeconómico',
                '',
                'Selecciona el estrato para calcular tarifas y beneficios:',
                '',
                STRATUM_MENU,
                '',
                'Responde con el número (1-6):',
            ],
            { capture: true },
            async (ctx, { state, flowDynamic }) => {
                try {
                    const userInput = ctx.body || ''
                    if (isCancellationRequest(userInput)) {
                        await handleCancellation(flowDynamic, state)
                        return
                    }
                    const stratum = validateStratum(userInput)
                    await persistProposalData(
                        state,
                        { [ProposalStep.STRATUM]: stratum },
                        ProposalStep.PROCESSING
                    )
                } catch (error) {
                    if (error instanceof ProposalValidationError) {
                        await flowDynamic(error.userMessage, { continue: false })
                        return
                    }
                    console.error('Error validando estrato:', error)
                }
            }
        )
        .addAction(async (ctx, { flowDynamic, state, provider }) => {
            try {
                const currentState = getProposalStateSnapshot(state)
                const missingFields = validateProposalState(currentState)

                if (missingFields.length > 0) {
                    await flowDynamic('❌ Faltan datos para generar la propuesta. Intenta de nuevo.', { continue: false })
                    console.log('Campos faltantes:', missingFields)
                    return
                }

                await updateProposalStep(state, ProposalStep.GENERATING)

                await flowDynamic(
                    [
                        '🔄 *PROCESANDO PROPUESTA COMERCIAL*',
                        '',
                        '📊 Analizando datos del cliente...',
                        '💰 Calculando ahorros potenciales...',
                        '📄 Generando documento profesional...',
                        '',
                        '⏳ Por favor espera, esto tomará unos segundos...',
                    ]
                )

                const pythonArgs = [
                    currentState[ProposalStep.NAME],
                    currentState[ProposalStep.POSITION],
                    currentState[ProposalStep.COMPANY],
                    currentState[ProposalStep.CONSUMPTION],
                    currentState[ProposalStep.COST],
                    currentState[ProposalStep.STRATUM],
                ]

                const result = await pythonRunner.generateProposal(pythonArgs)

                if (result.documentPath) {
                    await updateProposalStep(state, ProposalStep.DOCUMENT_READY)
                    await flowDynamic(
                        [
                            '✅ *PROPUESTA GENERADA EXITOSAMENTE*',
                            '',
                            '📄 Tu propuesta comercial está lista',
                            '📊 Incluye análisis de ahorros y viabilidad',
                            '💼 Documento profesional para presentar al cliente',
                            '',
                            '📎 Enviando archivo...',
                        ]
                    )
                    await provider.sendMessage(ctx.from, '📄 Propuesta Comercial Lista', {
                        media: result.documentPath,
                    })
                } else {
                    console.error('Error generando propuesta:', result.error)
                    await updateProposalStep(state, ProposalStep.ERROR)
                    await flowDynamic('❌ Error al generar la propuesta. Por favor intenta de nuevo.', { continue: false })
                }
            } catch (error) {
                console.error('Error en el flujo de propuesta:', error)
                try {
                    await updateProposalStep(state, ProposalStep.ERROR)
                } catch (stateError) {
                    console.error('Error actualizando estado tras excepción:', stateError)
                }
                await flowDynamic('❌ Ocurrió un error inesperado. Por favor intenta de nuevo.', { continue: false })
            }
        })
        .addAnswer(
            [
                '🎯 *¿QUÉ SIGUE?*',
                '',
                '¿Te gustaría generar otra propuesta comercial?',
                '',
                'Responde:',
                '• *"si"* - Para crear una nueva cotización',
                '• *"no"* - Para finalizar la sesión',
                '',
                '💡 También puedes escribir "ayuda" para más opciones.',
            ],
            { capture: true },
            async (ctx, { gotoFlow, flowDynamic, state }) => {
                try {
                    await updateProposalStep(state, ProposalStep.CONFIRMATION)
                    const response = (ctx.body || '').toLowerCase().trim()

                    if (response.includes('si') || response.includes('sí') || response === 's') {
                        await flowDynamic(
                            [
                                '👍 *Perfecto!*',
                                '',
                                '🔄 Iniciando nueva cotización...',
                                '📋 Te guiaré nuevamente por el proceso.',
                            ],
                            { continue: false }
                        )
                        await clearProposalState(state)
                        return gotoFlow(createProposalFlow(pythonRunner))
                    }

                    await flowDynamic(
                        [
                            '👋 *¡Gracias por usar nuestro sistema!*',
                            '',
                            '💼 Tu propuesta comercial está lista para presentar',
                            '📊 Recuerda que puedes generar más cotizaciones cuando las necesites',
                            '',
                            '🔄 Para una nueva propuesta, escribe: *"propuesta"*',
                            '❓ Para ayuda, escribe: *"ayuda"*',
                            '',
                            '¡Que tengas excelentes ventas! 🚀',
                        ],
                        { continue: false }
                    )
                    await clearProposalState(state)
                } catch (error) {
                    console.error('Error en respuesta de continuación:', error)
                }
            }
        )
}

module.exports = {
    createProposalFlow,
    validateProposalState,
}
