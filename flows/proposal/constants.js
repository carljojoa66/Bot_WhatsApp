/**
 * @fileoverview Constantes y utilidades generales para el flujo de propuestas comerciales.
 * Concentra identificadores, menús y configuraciones estáticas para mantener el SRP.
 */

const PROPOSAL_FLOW_ID = 'proposal'

const PROPOSAL_KEYWORDS = Object.freeze(['propuesta', 'proposal', 'energia', 'solar'])

const ProposalStep = Object.freeze({
    NAME: 'nombre_cliente',
    POSITION: 'cargo',
    COMPANY: 'empresa',
    CONSUMPTION: 'consumo_promedio',
    COST: 'costo_kwh',
    STRATUM: 'estrato',
    PROCESSING: 'procesamiento',
    GENERATING: 'generando',
    DOCUMENT_READY: 'documento_generado',
    ERROR: 'error_generacion',
    CONFIRMATION: 'confirmacion',
})

const STRATUM_MENU = [
    'Elige el estrato:',
    '1. Estrato 1',
    '2. Estrato 2',
    '3. Estrato 3',
    '4. Estrato 4',
    '5. Estrato 5',
    '6. Estrato 6',
].join('\n')

const CANCELLATION_KEYWORDS = Object.freeze(['terminar', 'cancelar', 'salir', 'cancel', 'stop'])

const CANCELLATION_MESSAGE = Object.freeze([
    '❌ *Cotización cancelada*',
    '',
    '👋 No hay problema. Puedes generar una cotización cuando lo necesites.',
    '',
    '🔄 Para una nueva propuesta, escribe: *"propuesta"*',
    '❓ Para ayuda, escribe: *"ayuda"*',
])

module.exports = {
    PROPOSAL_FLOW_ID,
    PROPOSAL_KEYWORDS,
    ProposalStep,
    STRATUM_MENU,
    CANCELLATION_KEYWORDS,
    CANCELLATION_MESSAGE,
}
