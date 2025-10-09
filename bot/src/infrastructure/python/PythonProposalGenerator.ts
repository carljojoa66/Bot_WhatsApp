import { existsSync } from 'fs'
import { spawn } from 'child_process'

import type { GeneratedProposal, ProposalInput } from '~/domain/entities/Proposal.js'
import type { ProposalGenerator } from '~/domain/services/ProposalGenerator.js'
import { environment } from '~/config/environment.js'
import { ExternalServiceError } from '~/shared/errors/ExternalServiceError.js'
import { logger } from '~/shared/logger.js'

const extractValue = (lines: string[], marker: string): string => {
    const target = lines.find((line) => line.includes(marker))
    if (!target) return ''
    return target.slice(target.indexOf(':') + 1).trim()
}

const detectDocumentPath = (lines: string[]): string | null => {
    const candidate = lines.find((line) => /\.(pdf|docx)$/i.test(line))
    return candidate ?? null
}

const parseOutput = (rawOutput: string): GeneratedProposal => {
    const lines = rawOutput
        .split(/\r?\n/)
        .map((line) => line.trim())
        .filter((line) => line.length > 0)

    const documentPath = detectDocumentPath(lines)
    if (!documentPath || !existsSync(documentPath)) {
        throw new ExternalServiceError('The generated document path is invalid or missing.')
    }

    return {
        documentPath,
        metrics: {
            monthlyBilling: extractValue(lines, '(D12)'),
            peakPower: extractValue(lines, '(D24)'),
            panelCount: extractValue(lines, '(D22)'),
            panelPower: extractValue(lines, '(D21)'),
            projectTotalCost: extractValue(lines, '(A73)'),
        },
    }
}

export class PythonProposalGenerator implements ProposalGenerator {
    async generate(payload: ProposalInput): Promise<GeneratedProposal> {
        if (!existsSync(environment.pythonScript)) {
            throw new ExternalServiceError(
                `Python script not found at ${environment.pythonScript}.`,
            )
        }

        logger.debug('Invoking python proposal generator', {
            context: {
                executable: environment.pythonExecutable,
                workdir: environment.pythonWorkdir,
                script: environment.pythonScript,
                client: payload.clientName,
            },
        })

        const args = [
            environment.pythonScript,
            payload.clientName,
            payload.position,
            payload.company,
            String(payload.averageConsumptionKwh),
            String(payload.costPerKwh),
            String(payload.stratum),
        ]

        const rawOutput = await new Promise<string>((resolve, reject) => {
            const pythonProcess = spawn(environment.pythonExecutable, args, {
                cwd: environment.pythonWorkdir,
            })

            let stdoutBuffer = ''
            let stderrBuffer = ''

            pythonProcess.stdout.on('data', (data) => {
                stdoutBuffer += data.toString()
            })

            pythonProcess.stderr.on('data', (data) => {
                stderrBuffer += data.toString()
            })

            pythonProcess.on('error', (error) => {
                logger.error('Python process failed to start', { error })
                reject(new ExternalServiceError('Python process failed to start.', error))
            })

            pythonProcess.on('close', (code) => {
                if (code !== 0) {
                    logger.error('Python process exited with error', {
                        context: { code, stderr: stderrBuffer },
                    })
                    reject(
                        new ExternalServiceError(
                            `Python process exited with code ${code}.`,
                            stderrBuffer,
                        ),
                    )
                    return
                }

                resolve(stdoutBuffer)
            })
        })

        logger.debug('Python proposal generator completed', {
            context: { output: rawOutput.slice(0, 200) },
        })

        return parseOutput(rawOutput)
    }
}
