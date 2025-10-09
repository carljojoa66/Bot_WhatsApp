import { appendFileSync } from 'fs'
import { join } from 'path'

import { environment, type LogLevel } from '~/config/environment.js'

interface LogOptions {
    context?: Record<string, unknown>
    error?: unknown
}

const LOG_LEVEL_ORDER: Record<LogLevel, number> = {
    debug: 10,
    info: 20,
    warn: 30,
    error: 40,
}

const LOG_FILE = join(environment.logsDir, 'application.log')

const formatPayload = (data: unknown): string => {
    try {
        return JSON.stringify(data)
    } catch (error) {
        return '"[unserializable]"'
    }
}

export class Logger {
    constructor(private readonly level: LogLevel = environment.logLevel) {}

    debug(message: string, options?: LogOptions): void {
        this.log('debug', message, options)
    }

    info(message: string, options?: LogOptions): void {
        this.log('info', message, options)
    }

    warn(message: string, options?: LogOptions): void {
        this.log('warn', message, options)
    }

    error(message: string, options?: LogOptions): void {
        this.log('error', message, options)
    }

    private log(level: LogLevel, message: string, options?: LogOptions): void {
        if (LOG_LEVEL_ORDER[level] < LOG_LEVEL_ORDER[this.level]) {
            return
        }

        const timestamp = new Date().toISOString()
        const meta = options?.context ? ` ${formatPayload(options.context)}` : ''
        const error =
            options?.error instanceof Error ? ` ${options.error.stack ?? options.error.message}` : ''
        const line = `[${timestamp}] [${level.toUpperCase()}] ${message}${meta}${error}`

        console[level === 'debug' ? 'log' : level](line)
        appendFileSync(LOG_FILE, `${line}\n`)
    }
}

export const logger = new Logger()
