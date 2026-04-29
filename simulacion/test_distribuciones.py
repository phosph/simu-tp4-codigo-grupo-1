#!/usr/bin/env python3

"""
Script para testear el rango de valores de las funciones inversas.
Genera múltiples muestras para cada distribución y muestra estadísticas.
"""

import statistics
from funciones import generar, TipoVariable


def test_rangos_inversas(num_muestras: int = 10000) -> None:
    """
    Testea el rango de valores de las funciones inversas.
    Genera múltiples muestras para cada distribución y muestra estadísticas.
    
    Args:
        num_muestras: Cantidad de muestras a generar por distribución (default: 10000)
    """
    
    variables = [
        (TipoVariable.IER, "IER - Intervalo Llegadas Rojos"),
        (TipoVariable.IEA, "IEA - Intervalo Llegadas Amarillos"),
        (TipoVariable.IEV, "IEV - Intervalo Llegadas Verdes"),
        (TipoVariable.TAR, "TAR - Tiempo Atención Rojos"),
        (TipoVariable.TAA, "TAA - Tiempo Atención Amarillos"),
        (TipoVariable.TAV, "TAV - Tiempo Atención Verdes"),
    ]
    
    print("\n" + "=" * 80)
    print("TEST DE RANGOS - FUNCIONES INVERSAS")
    print("=" * 80)
    print(f"Muestras por distribución: {num_muestras}\n")
    
    for tipo_var, descripcion in variables:
        muestras = [generar(tipo_var) for _ in range(num_muestras)]
        
        minimo = min(muestras)
        maximo = max(muestras)
        promedio = sum(muestras) / len(muestras)
        mediana = statistics.median(muestras)
        desv_est = statistics.stdev(muestras)
        
        print(f"{descripcion}")
        print(f"  Mínimo:           {minimo:>12.4f}")
        print(f"  Máximo:           {maximo:>12.4f}")
        print(f"  Promedio:         {promedio:>12.4f}")
        print(f"  Mediana:          {mediana:>12.4f}")
        print(f"  Desv. Estándar:   {desv_est:>12.4f}")
        print(f"  Rango:            {maximo - minimo:>12.4f}")
        print()
    
    print("=" * 80)


if __name__ == "__main__":
    # Test con 10000 muestras (default)
    test_rangos_inversas()
    
    # Descomenta para test con más muestras:
    # test_rangos_inversas(num_muestras=50000)
