import { AppError } from './AppError.js'

export class ValidationError extends AppError {
    constructor(message: string, details?: Record<string, unknown>) {
        super(message, { code: 'VALIDATION_ERROR', statusCode: 400, details })
    }
}
