/**
 * @fileoverview Construcción y validación del contenido para el flujo de ayuda.
 */

const { HELP_SECTIONS } = require('./constants')
const { MissingHelpSectionError } = require('./errors')

/**
 * Obtiene una sección de ayuda validando su existencia y formato.
 * @param {string} sectionKey
 * @returns {string[]}
 */
function getHelpSection(sectionKey) {
    const section = HELP_SECTIONS[sectionKey]
    if (!Array.isArray(section) || section.length === 0) {
        throw new MissingHelpSectionError(sectionKey)
    }
    return section
}

/**
 * Construye el contenido completo para el flujo de ayuda.
 * @returns {{ usage: string[], requirements: string[], commands: string[] }}
 */
function buildHelpContent() {
    return {
        usage: getHelpSection('usage'),
        requirements: getHelpSection('requirements'),
        commands: getHelpSection('commands'),
    }
}

module.exports = {
    buildHelpContent,
}
