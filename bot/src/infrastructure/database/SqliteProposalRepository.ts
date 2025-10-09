import { existsSync, mkdirSync } from 'fs'
import { join } from 'path'
import sqlite3 from 'sqlite3'
import ExcelJS from 'exceljs'

import type { ProposalRecord } from '~/domain/entities/Proposal.js'
import type { ProposalRepository } from '~/domain/repositories/ProposalRepository.js'
import { environment } from '~/config/environment.js'
import { AppError } from '~/shared/errors/AppError.js'
import { logger } from '~/shared/logger.js'

const EXPORT_DIR = join(environment.projectRoot, 'exports')
const EXPORT_FILENAME = 'export_propuestas.xlsx'
const DATABASE_FILENAME = 'proposals.db'

const ensureDirectory = (path: string): void => {
    if (!existsSync(path)) {
        mkdirSync(path, { recursive: true })
    }
}

export class SqliteProposalRepository implements ProposalRepository {
    private readonly dbPath: string
    private readonly exportPath: string
    private readonly db: sqlite3.Database

    constructor() {
        this.dbPath = join(environment.projectRoot, DATABASE_FILENAME)
        this.exportPath = join(EXPORT_DIR, EXPORT_FILENAME)
        ensureDirectory(EXPORT_DIR)

        this.db = new sqlite3.Database(this.dbPath)
        this.initialize()
    }

    async save(record: ProposalRecord): Promise<void> {
        const sql = `
            INSERT INTO proposals (
                nombre_asesor,
                nombre_cliente,
                cargo,
                empresa,
                direccion,
                consumo_promedio,
                costo_kwh,
                estrato,
                facturacion_mensual,
                potencia_pico,
                cantidad_paneles,
                potencia_panel,
                costo_total_proyecto
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        `

        await this.run(sql, [
            record.advisorName,
            record.clientName,
            record.position,
            record.company,
            record.address,
            record.averageConsumptionKwh,
            record.costPerKwh,
            record.stratum,
            record.monthlyBilling,
            record.peakPower,
            record.panelCount,
            record.panelPower,
            record.projectTotalCost,
        ])
    }

    async exportAll(): Promise<string> {
        const rows = await this.all<Record<string, unknown>>(
            'SELECT * FROM proposals ORDER BY fecha_creacion DESC',
        )

        const workbook = new ExcelJS.Workbook()
        const worksheet = workbook.addWorksheet('Propuestas')

        worksheet.columns = [
            { header: 'ID', key: 'id', width: 10 },
            { header: 'Nombre Asesor', key: 'nombre_asesor', width: 20 },
            { header: 'Nombre Cliente', key: 'nombre_cliente', width: 20 },
            { header: 'Cargo', key: 'cargo', width: 20 },
            { header: 'Empresa', key: 'empresa', width: 20 },
            { header: 'Dirección', key: 'direccion', width: 30 },
            { header: 'Consumo Promedio', key: 'consumo_promedio', width: 18 },
            { header: 'Costo kWh', key: 'costo_kwh', width: 15 },
            { header: 'Estrato', key: 'estrato', width: 10 },
            { header: 'Facturación Mensual', key: 'facturacion_mensual', width: 20 },
            { header: 'Potencia Pico', key: 'potencia_pico', width: 18 },
            { header: 'Cantidad Paneles', key: 'cantidad_paneles', width: 18 },
            { header: 'Potencia Panel', key: 'potencia_panel', width: 18 },
            { header: 'Costo Total Proyecto', key: 'costo_total_proyecto', width: 22 },
            { header: 'Fecha Creación', key: 'fecha_creacion', width: 22 },
        ]

        rows.forEach((row) => {
            worksheet.addRow(row)
        })

        await workbook.xlsx.writeFile(this.exportPath)
        return this.exportPath
    }

    async dispose(): Promise<void> {
        await new Promise<void>((resolve, reject) => {
            this.db.close((error) => {
                if (error) {
                    reject(error)
                } else {
                    resolve()
                }
            })
        })
    }

    private initialize(): void {
        const sql = `
            CREATE TABLE IF NOT EXISTS proposals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre_asesor TEXT,
                nombre_cliente TEXT,
                cargo TEXT,
                empresa TEXT,
                direccion TEXT,
                consumo_promedio REAL,
                costo_kwh REAL,
                estrato INTEGER,
                facturacion_mensual TEXT,
                potencia_pico TEXT,
                cantidad_paneles TEXT,
                potencia_panel TEXT,
                costo_total_proyecto TEXT,
                fecha_creacion DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        `

        this.db.run(sql, (error) => {
            if (error) {
                logger.error('Error creating proposals table', { error })
                throw new AppError('Failed to initialize database', { cause: error })
            }
        })
    }

    private run(sql: string, params: unknown[]): Promise<void> {
        return new Promise((resolve, reject) => {
            this.db.run(sql, params, (error) => {
                if (error) {
                    logger.error('Database run error', { error, context: { sql } })
                    reject(new AppError('Database error while executing statement.', { cause: error }))
                    return
                }
                resolve()
            })
        })
    }

    private all<TRecord>(sql: string, params: unknown[] = []): Promise<TRecord[]> {
        return new Promise((resolve, reject) => {
            this.db.all(sql, params, (error, rows) => {
                if (error) {
                    logger.error('Database query error', { error, context: { sql } })
                    reject(new AppError('Database error while fetching records.', { cause: error }))
                    return
                }
                resolve(rows as TRecord[])
            })
        })
    }
}
