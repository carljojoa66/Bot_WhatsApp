/**
 * @fileoverview Excepciones personalizadas para el flujo de ayuda.
 */

class HelpContentError extends Error {
    constructor(message) {
        super(message)
        this.name = this.constructor.name
    }
}

class MissingHelpSectionError extends HelpContentError {
    constructor(sectionKey) {
        super(`Sección de ayuda faltante o inválida: ${sectionKey}`)
        this.sectionKey = sectionKey
    }
}

module.exports = {
    HelpContentError,
    MissingHelpSectionError,
}
