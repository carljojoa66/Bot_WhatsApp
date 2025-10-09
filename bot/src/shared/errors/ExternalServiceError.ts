import { AppError } from './AppError.js'

export class ExternalServiceError extends AppError {
    constructor(message: string, cause?: unknown) {
        super(message, { code: 'EXTERNAL_SERVICE_ERROR', statusCode: 502, cause })
    }
}
