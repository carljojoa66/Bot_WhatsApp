/**
 * @fileoverview Utilidades de manejo de estado para el flujo de propuestas comerciales.
 * Encapsula operaciones de lectura, escritura y limpieza sobre el estado conversacional.
 */

const { PROPOSAL_FLOW_ID, ProposalStep } = require('./constants')

/**
 * Resuelve el estado actual almacenado para el usuario.
 * @param {Object} stateHandler - Instancia provista por el framework.
 * @returns {Object} Estado actual o un objeto vacío.
 */
function getProposalStateSnapshot(stateHandler) {
    if (!stateHandler || typeof stateHandler.getMyState !== 'function') {
        return {}
    }

    const getter = stateHandler.getMyState()
    return typeof getter === 'function' ? getter() || {} : {}
}

/**
 * Determina si el flujo de propuestas se encuentra activo.
 * @param {Object} stateHandler
 * @returns {boolean}
 */
function isProposalFlowActive(stateHandler) {
    const snapshot = getProposalStateSnapshot(stateHandler)
    return snapshot.__active_flow__ === PROPOSAL_FLOW_ID
}

/**
 * Invoca de forma segura el método update del manejador de estado.
 * @param {Object} stateHandler
 * @param {Object} data
 */
async function updateState(stateHandler, data) {
    if (stateHandler && typeof stateHandler.update === 'function') {
        await stateHandler.update(data)
    }
}

/**
 * Limpia el estado asociado al flujo de propuestas.
 * @param {Object} stateHandler
 */
async function clearProposalState(stateHandler) {
    if (stateHandler && typeof stateHandler.clear === 'function') {
        await Promise.resolve(stateHandler.clear())
    }
}

/**
 * Inicializa el flujo de propuestas con estado consistente.
 * @param {Object} stateHandler
 */
async function markProposalFlowStart(stateHandler) {
    await clearProposalState(stateHandler)
    await updateState(stateHandler, {
        __active_flow__: PROPOSAL_FLOW_ID,
        __active_step__: ProposalStep.NAME,
    })
}

/**
 * Actualiza la etapa actual del flujo.
 * @param {Object} stateHandler
 * @param {string} step
 */
async function updateProposalStep(stateHandler, step) {
    await updateState(stateHandler, { __active_step__: step })
}

/**
 * Persiste la información del flujo junto con la siguiente etapa opcional.
 * @param {Object} stateHandler
 * @param {Object} payload
 * @param {string} [nextStep]
 */
async function persistProposalData(stateHandler, payload, nextStep) {
    const data = nextStep ? { ...payload, __active_step__: nextStep } : payload
    await updateState(stateHandler, data)
}

module.exports = {
    ProposalStep,
    clearProposalState,
    getProposalStateSnapshot,
    isProposalFlowActive,
    markProposalFlowStart,
    persistProposalData,
    updateProposalStep,
}
