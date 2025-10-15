/**
 * @fileoverview Manejo de cancelación del flujo de propuestas comerciales.
 */

const {
    CANCELLATION_KEYWORDS,
    CANCELLATION_MESSAGE,
} = require('./constants')
const { clearProposalState } = require('./flowState')

/**
 * Determina si el usuario desea cancelar la interacción.
 * @param {string} rawMessage
 * @returns {boolean}
 */
function isCancellationRequest(rawMessage = '') {
    const normalized = rawMessage.toLowerCase().trim()
    return CANCELLATION_KEYWORDS.some((keyword) => normalized.includes(keyword))
}

/**
 * Ejecuta la cancelación del flujo enviando el mensaje estándar y limpiando el estado.
 * @param {Function} flowDynamic
 * @param {Object} stateHandler
 */
async function handleCancellation(flowDynamic, stateHandler) {
    await clearProposalState(stateHandler)
    await flowDynamic(CANCELLATION_MESSAGE, { continue: false })
}

module.exports = {
    handleCancellation,
    isCancellationRequest,
}
