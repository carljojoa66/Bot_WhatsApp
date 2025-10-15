const { spawn } = require('child_process');
const path = require('path');

/**
 * Servicio para ejecutar scripts de Python y manejar la generación de propuestas
 */
class PythonRunner {
    constructor() {
        this.pythonPath = 'python3'; // Ajusta según tu configuración
        this.scriptsPath = path.join(__dirname, '..', 'scripts');
    }

    /**
     * Genera una propuesta ejecutando un script de Python
     * @param {string[]} args - Argumentos para el script de Python
     * @returns {Promise<{documentPath: string|null, error?: string}>}
     */
    async generateProposal(args) {
        return new Promise((resolve) => {
            try {
                const scriptPath = path.join(this.scriptsPath, 'generate_proposal.py');
                
                const pythonProcess = spawn(this.pythonPath, [scriptPath, ...args]);
                
                let output = '';
                let errorOutput = '';

                pythonProcess.stdout.on('data', (data) => {
                    output += data.toString();
                });

                pythonProcess.stderr.on('data', (data) => {
                    errorOutput += data.toString();
                });

                pythonProcess.on('close', (code) => {
                    if (code === 0) {
                        // Buscar la ruta del documento en la salida
                        const documentPath = this.extractDocumentPath(output);
                        resolve({ documentPath });
                    } else {
                        console.error('Error ejecutando script Python:', errorOutput);
                        resolve({ documentPath: null, error: errorOutput });
                    }
                });

                pythonProcess.on('error', (error) => {
                    console.error('Error al ejecutar Python:', error);
                    resolve({ documentPath: null, error: error.message });
                });

            } catch (error) {
                console.error('Error en generateProposal:', error);
                resolve({ documentPath: null, error: error.message });
            }
        });
    }

    /**
     * Extrae la ruta del documento generado de la salida del script
     * @param {string} output - Salida del script de Python
     * @returns {string|null}
     */
    extractDocumentPath(output) {
        try {
            const lines = output.split('\n');
            const pathLine = lines.find(line => 
                line.includes('DOCUMENT_PATH:') || line.includes('Generated:')
            );
            
            if (pathLine) {
                return pathLine.split(':')[1]?.trim() || null;
            }
            
            // Buscar rutas de archivos en la salida
            const pathMatch = output.match(/\/[^\s]+\.(pdf|docx?|xlsx?)/);
            return pathMatch ? pathMatch[0] : null;
        } catch (error) {
            console.error('Error extrayendo ruta del documento:', error);
            return null;
        }
    }

    /**
     * Verifica si Python está disponible en el sistema
     * @returns {Promise<boolean>}
     */
    async isPythonAvailable() {
        return new Promise((resolve) => {
            const pythonProcess = spawn(this.pythonPath, ['--version']);
            
            pythonProcess.on('close', (code) => {
                resolve(code === 0);
            });

            pythonProcess.on('error', () => {
                resolve(false);
            });
        });
    }
}

module.exports = PythonRunner;
