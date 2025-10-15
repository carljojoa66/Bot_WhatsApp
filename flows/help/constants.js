/**
 * @fileoverview Constantes y contenido estático para el flujo de ayuda.
 * Mantiene los textos centralizados para facilitar su mantenimiento.
 */

const HELP_KEYWORDS = Object.freeze([
    'ayuda',
    'help',
    'guía',
    'guia',
    'instrucciones',
    'ayudame',
    'soporte',
    'como usar',
])

const HELP_TITLE = '📚 *Guía de Uso del Sistema de Cotizaciones*'

const HELP_SECTIONS = Object.freeze({
    usage: [
        '🎯 *Cómo usar esta herramienta:*',
        '',
        '1️⃣ *Inicio:* Escribe "hola" para ver el menú principal',
        '2️⃣ *Cotización:* Escribe "propuesta" para generar una cotización',
        '3️⃣ *Datos:* Proporciona la información que te solicite el sistema',
        '4️⃣ *Resultado:* Recibe tu propuesta profesional generada automáticamente',
        '',
        '💡 *Consejos para mejores resultados:*',
        '• Ten a mano la factura de energía del cliente',
        '• Verifica que los datos sean exactos',
        '• El sistema calcula automáticamente los ahorros',
    ],
    requirements: [
        '📋 *Información que necesitas:*',
        '',
        '• Nombre completo del cliente',
        '• Cargo o posición en la empresa',
        '• Nombre de la empresa',
        '• Consumo promedio mensual (kWh)',
        '• Costo por kWh en la factura',
        '• Estrato socioeconómico (1-6)',
        '',
        '⚡ *Proceso:*',
        'El sistema te guiará paso a paso para recopilar toda la información necesaria.',
    ],
    commands: [
        '🔄 *Comandos disponibles:*',
        '',
        '• *hola* - Ver menú principal',
        '• *propuesta* - Generar nueva cotización',
        '• *ayuda* - Ver esta guía',
        '• *terminar* - Cancelar cotización en curso',
        '',
        '💼 *Resultado:*',
        'Recibirás un documento profesional listo para presentar al cliente.',
        '',
        '❓ *¿Necesitas más información?*',
        'Escribe "hola" para volver al menú principal.',
    ],
})

module.exports = {
    HELP_KEYWORDS,
    HELP_TITLE,
    HELP_SECTIONS,
}
