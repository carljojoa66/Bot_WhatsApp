import { dirname, resolve } from 'path'
import { fileURLToPath } from 'url'

const __filename = fileURLToPath(import.meta.url)
const __dirname = dirname(__filename)

const DEFAULT_REPO_ROOT = resolve(__dirname, '..', '..', '..')

export const REPO_ROOT = process.env.PROJECT_ROOT
    ? resolve(process.env.PROJECT_ROOT)
    : DEFAULT_REPO_ROOT

export const PYTHON_EXECUTABLE = process.env.PYTHON_EXECUTABLE
    ?? (process.platform === 'win32' ? 'python' : 'python3')

export const PYTHON_SCRIPT = resolve(REPO_ROOT, 'campos.py')
export const PYTHON_WORKDIR = REPO_ROOT

export const PORT = Number(process.env.PORT ?? 3008)
