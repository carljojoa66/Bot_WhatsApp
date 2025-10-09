export interface AppErrorOptions {
    readonly code?: string
    readonly statusCode?: number
    readonly cause?: unknown
    readonly details?: Record<string, unknown>
}

export class AppError extends Error {
    readonly code: string
    readonly statusCode: number
    readonly details: Record<string, unknown>
    readonly cause: unknown

    constructor(message: string, options: AppErrorOptions = {}) {
        super(message)
        this.name = this.constructor.name
        this.code = options.code ?? 'APP_ERROR'
        this.statusCode = options.statusCode ?? 500
        this.details = options.details ?? {}
        this.cause = options.cause
        if (options.cause instanceof Error && options.cause.stack && !this.stack) {
            this.stack = options.cause.stack
        }
    }
}
