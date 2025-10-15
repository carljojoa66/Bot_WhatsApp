/**
 * @fileoverview Validadores especializados para cada paso del flujo de propuestas.
 * Cada función retorna el valor saneado o lanza una excepción de validación específica.
 */

const {
    InvalidClientNameError,
    InvalidCompanyError,
    InvalidConsumptionError,
    InvalidCostError,
    InvalidPositionError,
    InvalidStratumError,
} = require('./errors')

const MIN_TEXT_LENGTH = 3
const NAME_PART = `[a-záéíóúüñ]+(?:[-'][a-záéíóúüñ]+)*`
const NAME_PATTERN = new RegExp(`^${NAME_PART}(?:\\s+${NAME_PART})+$`, 'i')

function normalizeWhitespace(value) {
    return value.trim().replace(/\s{2,}/g, ' ')
}

function removeLoosePunctuation(value) {
    return value.replace(/[.,;:!?]+/g, ' ')
}

/**
 * Normaliza espacios y elimina caracteres no deseados en entradas textuales genéricas.
 * @param {string} value
 * @returns {string}
 */
function sanitizeText(value = '') {
    return value.trim().replace(/\s{2,}/g, ' ')
}

function validateClientName(rawValue) {
    const sanitizedInput = normalizeWhitespace(removeLoosePunctuation(rawValue || ''))

    if (!sanitizedInput) {
        throw new InvalidClientNameError('❌ El nombre no puede estar vacío. Por favor ingresa nombre y apellido del cliente.')
    }

    if (sanitizedInput.length < 5) {
        throw new InvalidClientNameError('❌ El nombre es demasiado corto. Asegúrate de incluir nombre y apellido.')
    }

    if (!NAME_PATTERN.test(sanitizedInput)) {
        throw new InvalidClientNameError('❌ Ingresa un nombre completo válido (solo letras, sin números ni caracteres especiales).')
    }

    const words = sanitizedInput.split(' ')
    if (words.some((word) => word.length < 2)) {
        throw new InvalidClientNameError('❌ Cada parte del nombre debe tener al menos dos letras. Revisa la información ingresada.')
    }

    return sanitizedInput
}

function validatePosition(rawValue = '') {
    const sanitized = sanitizeText(rawValue)
    if (!sanitized) {
        throw new InvalidPositionError('❌ El cargo no puede estar vacío. Indica la posición del cliente.')
    }
    if (sanitized.length < MIN_TEXT_LENGTH) {
        throw new InvalidPositionError('❌ El cargo es demasiado corto. Proporciona un título más descriptivo.')
    }
    return sanitized
}

function validateCompany(rawValue = '') {
    const sanitized = sanitizeText(rawValue)
    if (!sanitized) {
        throw new InvalidCompanyError('❌ La empresa no puede estar vacía. Ingresa el nombre completo.')
    }
    if (sanitized.length < MIN_TEXT_LENGTH) {
        throw new InvalidCompanyError('❌ El nombre de la empresa es muy corto. Verifica la información.')
    }
    return sanitized
}

function normalizeNumberInput(rawValue) {
    const raw = String(rawValue ?? '').trim()
    if (!raw) return ''

    const cleaned = raw.replace(/\s+/g, '').replace(/,/g, '.').replace(/[^\d.-]/g, '')
    if (!cleaned) return ''

    const isNegative = cleaned.startsWith('-')
    const unsigned = cleaned.replace(/-/g, '')

    const [integerPart = '', ...decimalParts] = unsigned.split('.')
    const normalizedNumber = decimalParts.length
        ? `${integerPart || '0'}.${decimalParts.join('')}`
        : integerPart

    return isNegative ? `-${normalizedNumber}` : normalizedNumber
}

function validatePositiveNumber(rawValue, { errorClass, userMessage }) {
    const normalized = normalizeNumberInput(rawValue)
    const numericValue = parseFloat(normalized)
    if (!normalized || Number.isNaN(numericValue) || numericValue <= 0) {
        throw new errorClass(userMessage)
    }
    return numericValue.toString()
}

function validateConsumption(rawValue) {
    return validatePositiveNumber(rawValue, {
        errorClass: InvalidConsumptionError,
        userMessage: '❌ El consumo debe ser un número mayor que 0 (ejemplo: 450).',
    })
}

function validateCost(rawValue) {
    return validatePositiveNumber(rawValue, {
        errorClass: InvalidCostError,
        userMessage: '❌ El costo por kWh debe ser un número mayor que 0 (ejemplo: 850).',
    })
}

function validateStratum(rawValue = '') {
    const sanitized = rawValue.toString().trim()
    const validValues = ['1', '2', '3', '4', '5', '6']
    if (!validValues.includes(sanitized)) {
        throw new InvalidStratumError('❌ Selecciona un estrato válido entre 1 y 6.')
    }
    return sanitized
}

module.exports = {
    validateClientName,
    validatePosition,
    validateCompany,
    validateConsumption,
    validateCost,
    validateStratum,
}
