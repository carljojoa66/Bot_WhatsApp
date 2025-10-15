/**
 * @fileoverview Flujo de ayuda y guía del sistema
 * Proporciona información detallada sobre cómo usar el sistema de cotizaciones
 */

const { addKeyword } = require('@bot-whatsapp/bot')
const { HELP_KEYWORDS, HELP_TITLE } = require('./help/constants')
const { buildHelpContent } = require('./help/contentBuilder')
const { HelpContentError } = require('./help/errors')

function resolveHelpContent() {
    try {
        return buildHelpContent()
    } catch (error) {
        if (error instanceof HelpContentError) {
            console.error('[HelpFlow] Error construyendo contenido:', error)
        } else {
            console.error('[HelpFlow] Error inesperado construyendo contenido:', error)
        }
        const fallback = ['⚠️ Información de ayuda no disponible temporalmente. Escribe "hola" para volver al menú principal.']
        return {
            usage: fallback,
            requirements: fallback,
            commands: fallback,
        }
    }
}

/**
 * Crea el flujo de ayuda con información completa del sistema
 * @returns {Object} Flujo de ayuda configurado
 */
function createHelpFlow() {
    const { usage, requirements, commands } = resolveHelpContent()

    return addKeyword(HELP_KEYWORDS)
        .addAnswer(HELP_TITLE)
        .addAnswer(
            usage
        )
        .addAnswer(
            requirements
        )
        .addAnswer(
            commands
        )
}

module.exports = {
    createHelpFlow
}
