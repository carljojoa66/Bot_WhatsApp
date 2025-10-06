import type { JsonFileDB as Database } from '@builderbot/database-json'
import type { BaileysProvider as Provider } from '@builderbot/provider-baileys'
import { addKeyword } from '@builderbot/bot'

export type Flow = ReturnType<typeof addKeyword<Provider, Database>>
