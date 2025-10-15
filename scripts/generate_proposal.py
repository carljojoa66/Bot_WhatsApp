#!/usr/bin/env python3
"""
Script para generar propuestas de energía solar
Recibe argumentos: nombre_cliente, cargo, empresa, consumo_promedio, costo_kwh, estrato
"""

import sys
import os
from datetime import datetime
import json

def generate_proposal(nombre_cliente, cargo, empresa, consumo_promedio, costo_kwh, estrato):
    """
    Genera una propuesta básica de energía solar
    """
    try:
        # Validar que todos los argumentos estén presentes
        if not all([nombre_cliente, cargo, empresa, consumo_promedio, costo_kwh, estrato]):
            raise ValueError("Faltan argumentos requeridos")
        
        # Convertir consumo a número para cálculos
        consumo_num = float(consumo_promedio)
        costo_num = float(costo_kwh)
        
        # Cálculos básicos de la propuesta
        ahorro_mensual = consumo_num * costo_num * 0.7  # 70% de ahorro estimado
        ahorro_anual = ahorro_mensual * 12
        
        # Crear el contenido de la propuesta
        propuesta = {
            "cliente": {
                "nombre": nombre_cliente,
                "cargo": cargo,
                "empresa": empresa
            },
            "datos_energeticos": {
                "consumo_promedio_kwh": consumo_num,
                "costo_kwh": costo_num,
                "estrato": estrato
            },
            "propuesta": {
                "ahorro_mensual_estimado": round(ahorro_mensual, 2),
                "ahorro_anual_estimado": round(ahorro_anual, 2),
                "fecha_generacion": datetime.now().isoformat()
            }
        }
        
        # Crear directorio de salida si no existe
        output_dir = os.path.join(os.path.dirname(__file__), '..', 'output')
        os.makedirs(output_dir, exist_ok=True)
        
        # Generar nombre del archivo
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"propuesta_{nombre_cliente.replace(' ', '_')}_{timestamp}.json"
        filepath = os.path.join(output_dir, filename)
        
        # Guardar la propuesta
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(propuesta, f, indent=2, ensure_ascii=False)
        
        # Crear también un archivo de texto legible
        txt_filename = f"propuesta_{nombre_cliente.replace(' ', '_')}_{timestamp}.txt"
        txt_filepath = os.path.join(output_dir, txt_filename)
        
        with open(txt_filepath, 'w', encoding='utf-8') as f:
            f.write("PROPUESTA DE ENERGÍA SOLAR\n")
            f.write("=" * 50 + "\n\n")
            f.write(f"Cliente: {nombre_cliente}\n")
            f.write(f"Cargo: {cargo}\n")
            f.write(f"Empresa: {empresa}\n\n")
            f.write("DATOS ENERGÉTICOS:\n")
            f.write(f"- Consumo promedio mensual: {consumo_num} kWh\n")
            f.write(f"- Costo por kWh: ${costo_num:,.2f}\n")
            f.write(f"- Estrato: {estrato}\n\n")
            f.write("PROPUESTA:\n")
            f.write(f"- Ahorro mensual estimado: ${ahorro_mensual:,.2f}\n")
            f.write(f"- Ahorro anual estimado: ${ahorro_anual:,.2f}\n")
            f.write(f"- Fecha de generación: {datetime.now().strftime('%d/%m/%Y %H:%M')}\n")
        
        print(f"DOCUMENT_PATH: {txt_filepath}")
        return txt_filepath
        
    except Exception as e:
        print(f"ERROR: {str(e)}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    if len(sys.argv) != 7:
        print("ERROR: Se requieren exactamente 6 argumentos", file=sys.stderr)
        print("Uso: python generate_proposal.py <nombre_cliente> <cargo> <empresa> <consumo_promedio> <costo_kwh> <estrato>", file=sys.stderr)
        sys.exit(1)
    
    nombre_cliente = sys.argv[1]
    cargo = sys.argv[2]
    empresa = sys.argv[3]
    consumo_promedio = sys.argv[4]
    costo_kwh = sys.argv[5]
    estrato = sys.argv[6]
    
    generate_proposal(nombre_cliente, cargo, empresa, consumo_promedio, costo_kwh, estrato)
