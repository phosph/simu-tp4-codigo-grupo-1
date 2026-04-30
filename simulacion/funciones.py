#!/usr/bin/env python3

import math
import random
from enum import Enum, auto
from scipy.stats import exponpow, cauchy, genextreme, hypsecant, expon, burr12


# =========================
# PARAMETROS DEL COLAB
# =========================

# IEA - exponpow -- FUNCIONA BIEN CON LA FUNCION OBTENIDA
b_a = 0.5432
loc_a = 0  
scale_a = 10.8826

# TAA - cauchy -- FUNCIONA BIEN PERO DEBO SESGAR EL RANGO MAXIMO
loc_taa = 23.3829
scale_taa = 6.8899

# IEV - genextreme -- FUNCIONA BIEN PERO DEBO SESGAR EL RANGO MAXIMO
c_v = -0.7668
loc_v = 3.7270
scale_v = 4.0680

# TAV - hypsecant -- FUNCIONA BIEN PERO DEBO SESGAR EL RANGO MAXIMO
loc_tav = 20.2621
scale_tav = 6.2747

# IER - expon -- FUNCIONA BIEN CON LA FUNCION OBTENIDA
loc_r = 0  
scale_r = 8.9383 

# TAR - burr12 -- FUNCIONA BIEN PERO DEBO SESGAR EL RANGO MAXIMO
c_tr = 15.979
d_tr = 0.2237
loc_tr = -54.9924
scale_tr = 73.5755


# =========================
# FUNCIONES INVERSAS
# =========================

def inv_IER(u: float) -> float:
    """Inversa de IER (expon)"""
    return expon.ppf(u, loc=loc_r, scale=scale_r)


def inv_IEA(u: float) -> float:
    """Inversa de IEA (exponpow)"""
    return exponpow.ppf(u, b_a, loc=loc_a, scale=scale_a)

def inv_IEV(u: float) -> float:
    """Inversa de IEV (genextreme) - Recursiva hasta encontrar valor en [0, 58]"""
    def generar_recursivo(intentos):
        if intentos <= 0:
            return valor
        
        u_local = random.random()
        u_local = max(1e-10, min(1 - 1e-10, u_local))
        valor = genextreme.ppf(u_local, c_v, loc=loc_v, scale=scale_v)
        
        if 0 <= valor <= 58:
            return valor
        return generar_recursivo(intentos - 1)
    
    return generar_recursivo(100)


def inv_TAR(u: float) -> float:
    """Inversa de TAR (burr12) - Recursiva hasta encontrar valor en [0, 300]"""
    def generar_recursivo(intentos):
        if intentos <= 0:
            return valor
        
        u_local = random.random()
        u_local = max(1e-10, min(1 - 1e-10, u_local))
        valor = burr12.ppf(u_local, c_tr, d_tr, loc=loc_tr, scale=scale_tr)
        
        if 0 <= valor <= 300:
            return valor
        return generar_recursivo(intentos - 1)
    
    return generar_recursivo(100)


def inv_TAA(u: float) -> float:
    """Inversa de TAA (cauchy) - Recursiva hasta encontrar valor en [0, 226]"""
    def generar_recursivo(intentos):
        if intentos <= 0:
            return valor
        
        u_local = random.random()
        u_local = max(1e-10, min(1 - 1e-10, u_local))
        valor = cauchy.ppf(u_local, loc=loc_taa, scale=scale_taa)
        
        if 0 <= valor <= 226:
            return valor
        return generar_recursivo(intentos - 1)
    
    return generar_recursivo(100)


def inv_TAV(u: float) -> float:
    """Inversa de TAV (hypsecant) - Recursiva hasta encontrar valor en [0, 56]"""
    def generar_recursivo(intentos):
        if intentos <= 0:
            return valor
        
        u_local = random.random()
        u_local = max(1e-10, min(1 - 1e-10, u_local))
        valor = hypsecant.ppf(u_local, loc=loc_tav, scale=scale_tav)
        
        if 0 <= valor <= 56:
            return valor
        return generar_recursivo(intentos - 1)
    
    return generar_recursivo(100)


# =========================
# ENUMS
# =========================

class TipoDistribucion(Enum):
    """Enum de distribuciones matemáticas"""
    EXPON = auto()
    EXPONPOW = auto()
    GENEXTREME = auto()
    BURR12 = auto()
    CAUCHY = auto()
    HYPERSECANT = auto()


class TipoVariable(Enum):
    """Enum de variables del sistema"""
    IER = (TipoDistribucion.EXPON, inv_IER)
    IEA = (TipoDistribucion.EXPONPOW, inv_IEA)
    IEV = (TipoDistribucion.GENEXTREME, inv_IEV)
    TAR = (TipoDistribucion.BURR12, inv_TAR)
    TAA = (TipoDistribucion.CAUCHY, inv_TAA)
    TAV = (TipoDistribucion.HYPERSECANT, inv_TAV)


# =========================
# GENERADOR
# =========================

def generar(tipo_variable: TipoVariable) -> float:
    """
    Genera un valor aleatorio según la variable especificada.
    
    Args:
        tipo_variable: TipoVariable (IER, IEA, IEV, TAR, TAA, TAV)
    
    Returns:
        Valor generado según la distribución mapeada
    """
    # Obtener la función inversa (ppf)
    _, inv_func = tipo_variable.value
    
    # Generar u ~ Uniform(0, 1)
    u = random.random()
    
    # Validar que u esté en rango válido
    u = max(1e-10, min(1 - 1e-10, u))
    
    # Aplicar la inversa
    return inv_func(u)