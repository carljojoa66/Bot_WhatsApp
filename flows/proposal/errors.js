/**
 * @fileoverview Excepciones específicas para el flujo de propuestas comerciales.
 * Permiten comunicar mensajes claros al usuario y mantener trazabilidad interna.
 */

class ProposalValidationError extends Error {
    /**
     * @param {string} userMessage - Mensaje listo para mostrar al usuario.
     * @param {string} [details] - Información adicional para logs o diagnósticos.
     */
    constructor(userMessage, details) {
        super(details || userMessage)
        this.name = this.constructor.name
        this.userMessage = userMessage
    }
}

class InvalidClientNameError extends ProposalValidationError {}
class InvalidPositionError extends ProposalValidationError {}
class InvalidCompanyError extends ProposalValidationError {}
class InvalidConsumptionError extends ProposalValidationError {}
class InvalidCostError extends ProposalValidationError {}
class InvalidStratumError extends ProposalValidationError {}

module.exports = {
    ProposalValidationError,
    InvalidClientNameError,
    InvalidPositionError,
    InvalidCompanyError,
    InvalidConsumptionError,
    InvalidCostError,
    InvalidStratumError,
}
