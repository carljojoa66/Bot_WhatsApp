import { existsSync, mkdirSync, statSync } from 'fs'
import { resolve } from 'path'
import { config as loadEnv } from 'dotenv'

loadEnv()

export type LogLevel = 'debug' | 'info' | 'warn' | 'error'

export interface Environment {
    readonly port: number
    readonly projectRoot: string
    readonly logsDir: string
    readonly pythonExecutable: string
    readonly pythonWorkdir: string
    readonly pythonScript: string
    readonly logLevel: LogLevel
}

const resolvePath = (base: string, target: string | undefined, fallback: string): string => {
    if (!target || target.trim().length === 0) {
        return resolve(base, fallback)
    }
    return resolve(base, target)
}

const resolvePort = (rawPort: string | undefined): number => {
    const portValue = Number(rawPort ?? 3008)
    if (!Number.isInteger(portValue) || portValue < 1 || portValue > 65535) {
        throw new Error(
            `Configuration error: PORT must be an integer between 1 and 65535. Received "${rawPort ?? 'undefined'}".`,
        )
    }
    return portValue
}

const normalizeLogLevel = (rawLevel: string | undefined): LogLevel => {
    const allowed: LogLevel[] = ['debug', 'info', 'warn', 'error']
    if (!rawLevel) return 'info'
    const normalized = rawLevel.trim().toLowerCase() as LogLevel
    if (allowed.includes(normalized)) {
        return normalized
    }
    console.warn(
        `Unknown LOG_LEVEL "${rawLevel}". Falling back to "info". Allowed values: ${allowed.join(', ')}.`,
    )
    return 'info'
}

const ensureDirectoryExists = (path: string, label: string, createIfMissing = false): void => {
    if (existsSync(path)) {
        if (!statSync(path).isDirectory()) {
            throw new Error(`Configuration error: ${label} path "${path}" must be a directory.`)
        }
        return
    }

    if (!createIfMissing) {
        throw new Error(`Configuration error: ${label} directory not found at "${path}".`)
    }

    try {
        mkdirSync(path, { recursive: true })
    } catch (error) {
        const message = error instanceof Error ? error.message : String(error)
        throw new Error(`Unable to create directory for ${label} at "${path}": ${message}`)
    }
}

const ensureFileExists = (path: string, label: string): void => {
    if (!existsSync(path) || !statSync(path).isFile()) {
        throw new Error(`Configuration error: ${label} file not found at "${path}".`)
    }
}

const buildEnvironment = (): Environment => {
    const rawProjectRoot = process.env.PROJECT_ROOT
        ? resolve(process.env.PROJECT_ROOT)
        : process.cwd()

    ensureDirectoryExists(rawProjectRoot, 'PROJECT_ROOT')

    const pythonWorkdir = resolvePath(rawProjectRoot, process.env.PYTHON_WORKDIR, 'src/python')
    const pythonScript = resolvePath(pythonWorkdir, process.env.PYTHON_SCRIPT, 'campos.py')
    const logsDir = resolvePath(rawProjectRoot, process.env.LOG_DIR, 'logs')

    ensureDirectoryExists(pythonWorkdir, 'PYTHON_WORKDIR')
    ensureFileExists(pythonScript, 'PYTHON_SCRIPT')
    ensureDirectoryExists(logsDir, 'LOG_DIR', true)

    const port = resolvePort(process.env.PORT)
    const logLevel = normalizeLogLevel(process.env.LOG_LEVEL)

    return {
        port,
        projectRoot: rawProjectRoot,
        logsDir,
        pythonExecutable:
            process.env.PYTHON_EXECUTABLE ?? (process.platform === 'win32' ? 'python' : 'python3'),
        pythonWorkdir,
        pythonScript,
        logLevel,
    }
}

export const environment: Environment = buildEnvironment()
