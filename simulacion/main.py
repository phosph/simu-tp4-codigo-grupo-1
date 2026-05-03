import argparse
import csv
import os
from simulacion import Simulacion
from funciones import *

def generar_csv_resultados():
    """
    Genera todas las combinaciones de simulaciones y las guarda en CSVs individuales.
    c_utims: 5, 8, 12, 16, 20
    c_autos: 2, 5, 10, 16, 20, 24
    
    Crea 30 archivos CSV, uno para cada combinación:
    RESULTADOS_SIMU_UTIMS_N_AUTOS_M.csv
    """
    
    # Rangos de parámetros
    rango_utims = [5, 8, 12, 16, 20]
    rango_autos = [2, 5, 10, 16, 20, 24]  
    
    total_combinaciones = len(list(rango_utims)) * len(list(rango_autos))
    contador = 0
    
    # Definir encabezados
    encabezados = [
        'CANTIDAD_UTIMS', 'CANTIDAD_AUTOS', 'T', 'NTR', 'NTA', 'NTV',
        'CANTIDAD_SALIDAS_UTIM', 'CANT_SALIDAS_AUTOS', 'CANTIDAD_DERIVACIONES_ROJOS',
        'PEA_UTIMS', 'PEA_AUTOS', 'PORCENTAJE_DERIVACIONES', 'PROMEDIO_OCIOSIDAD_UTIMS',
        'PROMEDIO_OCIOSIDAD_AUTOS', 'MEDIANA_OCIOSIDAD_UTIMS', 'MEDIANA_OCIOSIDAD_AUTOS'
    ]
    
    # Loop infinito sobre combinaciones
    while True:
        for c_utims in rango_utims:
            for c_autos in rango_autos:
                contador += 1
                print(f"\n[{contador}/{total_combinaciones}] Simulando: UTIMs={c_utims}, Autos={c_autos}")
                
                # Crear y ejecutar simulación
                sim = Simulacion(c_utims=c_utims, c_autos=c_autos)
                resultados = sim.simular()
                
                # Nombre del archivo CSV para esta combinación
                nombre_csv = f"resultados/RESULTADOS_SIMU_UTIMS_{c_utims}_AUTOS_{c_autos}.csv"
                
                # Verificar si el archivo ya existe (si es la primera ejecución o no)
                archivo_existe = os.path.isfile(nombre_csv)
                
                # Abrir archivo en modo append
                with open(nombre_csv, mode='a', newline='', encoding='utf-8-sig') as csvfile:
                    writer = csv.DictWriter(csvfile, fieldnames=encabezados)
                    
                    # Escribir encabezado solo si es la primera vez
                    if not archivo_existe:
                        writer.writeheader()
                    
                    # Escribir resultados
                    writer.writerow(resultados)
                
                # Imprimir resumen de resultados
                print(f"  Archivo: {nombre_csv}")
                print(f"  Entradas: R={resultados['NTR']}, A={resultados['NTA']}, V={resultados['NTV']}")
                print(f"  Derivaciones: {resultados['CANTIDAD_DERIVACIONES_ROJOS']} ({resultados['PORCENTAJE_DERIVACIONES']:.2f}%)")
                print(f"  Prom. Permanencia: UTIMs={resultados['PEA_UTIMS']:.2f} min, Autos={resultados['PEA_AUTOS']:.2f} min")
                print(f"  Ociosidad: UTIMs={resultados['PROMEDIO_OCIOSIDAD_UTIMS']:.2f}%, Autos={resultados['PROMEDIO_OCIOSIDAD_AUTOS']:.2f}%")


def main():
    parser = argparse.ArgumentParser(
        description="Simulación de sistema de ambulancias y autos - Todas las combinaciones"
    )
    parser.add_argument(
        "--modo",
        type=str,
        default="csv",
        choices=["csv", "simple"],
        help="csv: genera todas las combinaciones en CSV, simple: ejecuta una simulación"
    )
    parser.add_argument(
        "--c-utims",
        type=int,
        default=12,
        help="Cantidad de ambulancias (UTIMs) - solo para modo simple"
    )
    parser.add_argument(
        "--c-autos",
        type=int,
        default=4,
        help="Cantidad de autos - solo para modo simple"
    )
    parser.add_argument(
        "--anios",
        type=float,
        default=1,
        help="Cantidad de años de simulación - solo para modo simple (multiplicador de TIEMPO_FINAL)"
    )

    args = parser.parse_args()

    if args.modo == "csv":
        print("=" * 60)
        print("GENERANDO TODAS LAS COMBINACIONES DE SIMULACIONES")
        print("=" * 60)
        print("UTIMs: 5, 8, 12, 16, 20")
        print("Autos: 2, 5, 10, 16, 20, 24")
        print(f"Total de combinaciones por ciclo: 30")
        print("\nSe crearán 30 archivos CSV distintos:")
        print("RESULTADOS_SIMU_UTIMS_N_AUTOS_M.csv")
        print("(cada vuelta agregará una fila a cada CSV)")
        print("=" * 60)
        generar_csv_resultados()
    else:
        # Modo simple: una sola simulación
        # 1 año en minutos (365 días * 24 horas * 60 minutos)
        tiempo_final = 525600 * args.anios
        print(f"Ejecutando simulación simple: UTIMs={args.c_utims}, Autos={args.c_autos}, Años={args.anios}")
        print(f"Tiempo final: {tiempo_final} minutos ({tiempo_final / 525600:.2f} años)")
        sim = Simulacion(c_utims=args.c_utims, c_autos=args.c_autos)
        resultados = sim.simular(tiempo_final)
        print("\nResultados:")
        for clave, valor in resultados.items():
            print(f"  {clave}: {valor}")


if __name__ == "__main__":
    main()
    
