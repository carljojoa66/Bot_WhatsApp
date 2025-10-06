import { spawn } from 'child_process'
import { existsSync } from 'fs'

import { PYTHON_EXECUTABLE, PYTHON_SCRIPT, PYTHON_WORKDIR } from '../config.js'

export interface PythonRunResult {
    rawOutput: string
    documentPath: string | null
}

export class PythonRunner {
    async generateProposal(args: string[]): Promise<PythonRunResult> {
        const pythonArgs = [PYTHON_SCRIPT, ...args]
        const output = await this.spawnPython(pythonArgs)
        return {
            rawOutput: output,
            documentPath: this.extractDocumentPath(output),
        }
    }

    private spawnPython(args: string[]): Promise<string> {
        return new Promise((resolve, reject) => {
            const child = spawn(PYTHON_EXECUTABLE, args, { cwd: PYTHON_WORKDIR })
            let stdoutBuffer = ''
            let stderrBuffer = ''

            child.stdout.on('data', (data) => {
                stdoutBuffer += data.toString()
            })

            child.stderr.on('data', (data) => {
                stderrBuffer += data.toString()
            })

            child.on('error', (error) => {
                reject(error)
            })

            child.on('close', (code) => {
                if (code !== 0) {
                    reject(new Error(`Python process exited with code ${code}: ${stderrBuffer}`))
                    return
                }
                resolve(stdoutBuffer)
            })
        })
    }

    private extractDocumentPath(output: string): string | null {
        const lines = output
            .split(/\r?\n/)
            .map((line) => line.trim())
            .filter((line) => line.length > 0)
        const candidate = lines.find((line) => /(\.pdf|\.docx)$/i.test(line))
        if (candidate && existsSync(candidate)) {
            return candidate
        }
        return null
    }
}
