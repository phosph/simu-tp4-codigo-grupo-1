#!/usr/bin/env python3


"""

UTIMS: ambulancias
autos: literalmente autos (automóviles)

ejemplo
    ./main.py --c-utims 12 --c-autos 4 --tiempo-final 23987
    python3 ./main.py --c-utims 12 --c-autos 4 --tiempo-final 23987
"""

from enum import Enum, auto
import math
import random
import statistics
from funciones import generar, TipoVariable


class TipoEvento(Enum):
    ENTRADA_SERV_ROJO = auto()
    ENTRADA_SERV_AMARILLO = auto()
    ENTRADA_SERV_VERDE = auto()
    SALIDA_UTIM = auto()
    SALIDA_AUTO = auto()


# infinito
INF = float("inf")

# Tiempo final de la simulación en minutos (525600 min = 365 días)
TIEMPO_FINAL = 525600


class Estado:
    def __init__(self, c_utims: int, c_autos: int):
        self.c_utims: int = c_utims
        self.c_autos: int = c_autos

        # Reloj de simulacion
        self.T: float = 0

        # Numero en sistema por color
        self.NSR: int = 0  # Rojos
        self.NSA: int = 0  # Amarillos
        self.NSV: int = 0  # Verdes

        # Totales de llegadas
        self.NTR: int = 0
        self.NTA: int = 0
        self.NTV: int = 0

        # Tabla de eventos futuros
        self.tp_entrada_r: float = INF
        self.tp_entrada_a: float = INF
        self.tp_entrada_v: float = INF
        self.tp_salida_utims: list[float] = [INF] * c_utims
        self.tp_salida_autos: list[float] = [INF] * c_autos

        # Tipo de servicio atendiendo en cada UTIM ('R' o 'A')
        self.tsa_utim: list[str] = [""] * c_utims

        # Acumuladores de tiempos de permanencia
        self.stp_utims: float = 0
        self.stp_autos: float = 0

        # Acumuladores de tiempos de atencion
        self.sta_utims: float = 0
        self.sta_autos: float = 0

        # Sumatoria de tiempos ociosos por servidor
        self.sto_utims: list[float] = [0] * c_utims
        self.sto_autos: list[float] = [0] * c_autos

        # Inicio de tiempo ocioso actual por servidor
        self.ito_utims: list[float] = [0] * c_utims
        self.ito_autos: list[float] = [0] * c_autos

        # Contadores
        self.cant_deriv_rojos: int = 0
        self.cant_salidas_utim: int = 0
        self.cant_salidas_autos: int = 0

        # RNG con seed fijo
        self.rnd: random.Random = random.Random(12345)

    @property
    def cantidad_personas_en_sistema(self) -> int:
        return self.NSR + self.NSA + self.NSV


class Simulacion:
    def __init__(self, c_utims: int = 1, c_autos: int = 1):
        self.estado: Estado = Estado(c_utims, c_autos)

    def simular(self, tiempo_final: float = TIEMPO_FINAL) -> dict:
        self._inicializar_tef()

        while self.estado.T < tiempo_final:
            tipo, idx = self._get_prox_evento()

            match(tipo):
                case TipoEvento.ENTRADA_SERV_ROJO:
                    self._entrada_rojo()
                case TipoEvento.ENTRADA_SERV_AMARILLO:
                    self._entrada_amarillo()
                case TipoEvento.ENTRADA_SERV_VERDE:
                    self._entrada_verde()
                case TipoEvento.SALIDA_UTIM:
                    self._salida_utim(idx)
                case TipoEvento.SALIDA_AUTO:
                    self._salida_auto(idx)

        return self._obtener_resultados()

    def _inicializar_tef(self):
        """tef: tabla de eventos futuros"""

        e = self.estado
        e.tp_entrada_r = e.T + e.rnd.randint(1, 4)
        e.tp_entrada_a = e.T + e.rnd.randint(1, 4)
        e.tp_entrada_v = e.T + e.rnd.randint(1, 4)

    def _get_prox_evento(self) -> tuple[TipoEvento, int]:
        e = self.estado

        # list[tuple[tiempo, prioridad, indice, tipo]]
        candidates: list[tuple[float, int, int, TipoEvento]] = []

        # Salidas UTIM (prioridad 0 = mayor prioridad en empates)
        for i, t in enumerate(e.tp_salida_utims):
            candidates.append((t, 0, i, TipoEvento.SALIDA_UTIM))

        # Salidas Auto (prioridad 1)
        for i, t in enumerate(e.tp_salida_autos):
            candidates.append((t, 1, i, TipoEvento.SALIDA_AUTO))

        # Llegadas (prioridad 2, 3, 4)
        candidates.append((e.tp_entrada_r, 2, -1, TipoEvento.ENTRADA_SERV_ROJO))
        candidates.append((e.tp_entrada_a, 3, -1, TipoEvento.ENTRADA_SERV_AMARILLO))
        candidates.append((e.tp_entrada_v, 4, -1, TipoEvento.ENTRADA_SERV_VERDE))

        tiempo, _prio, idx, tipo = min(candidates)
        return tipo, idx

    # --- Event handlers ---

    def _entrada_rojo(self) -> None:
        e = self.estado

        tiempo_entre_eventos = e.tp_entrada_r - e.T
        self._sumar_tiempos_permanencia(tiempo_entre_eventos)

        e.T = e.tp_entrada_r
        e.tp_entrada_r = e.T + self._generar_ier()

        e.NSR += 1
        e.NTR += 1

        if (e.NSR + e.NSA) <= e.c_utims:
            tar = self._generar_tar()
            idx = self._elegir_utim_libre()
            e.tp_salida_utims[idx] = e.T + tar
            e.tsa_utim[idx] = "R"
            e.sto_utims[idx] += e.T - e.ito_utims[idx]
            e.sta_utims += tar
        else:
            e.cant_deriv_rojos += 1
            e.NSR -= 1

    def _entrada_amarillo(self):
        e = self.estado

        tiempo_entre_eventos = e.tp_entrada_a - e.T
        self._sumar_tiempos_permanencia(tiempo_entre_eventos)

        e.T = e.tp_entrada_a
        e.tp_entrada_a = e.T + self._generar_iea()

        e.NSA += 1
        e.NTA += 1

        if (e.NSR + e.NSA) <= e.c_utims:
            taa = self._generar_taa()
            idx = self._elegir_utim_libre()
            e.tp_salida_utims[idx] = e.T + taa
            e.tsa_utim[idx] = "A"
            e.sto_utims[idx] += e.T - e.ito_utims[idx]
            e.sta_utims += taa

    def _entrada_verde(self):
        e = self.estado

        tiempo_entre_eventos = e.tp_entrada_v - e.T
        self._sumar_tiempos_permanencia(tiempo_entre_eventos)

        e.T = e.tp_entrada_v
        e.tp_entrada_v = e.T + self._generar_iev()

        e.NSV += 1
        e.NTV += 1

        if e.NSV <= e.c_autos:
            tav = self._generar_tav()
            idx = self._elegir_auto_libre()
            e.tp_salida_autos[idx] = e.T + tav
            e.sto_autos[idx] += e.T - e.ito_autos[idx]
            e.sta_autos += tav

    def _salida_utim(self, idx: int):
        e = self.estado

        tiempo_entre_eventos = e.tp_salida_utims[idx] - e.T
        self._sumar_tiempos_permanencia(tiempo_entre_eventos)

        e.T = e.tp_salida_utims[idx]

        if e.tsa_utim[idx] == "R":
            e.NSR -= 1
        else:
            e.NSA -= 1

        e.cant_salidas_utim += 1

        if (e.NSR + e.NSA) >= e.c_utims:
            taa = self._generar_taa()
            e.tp_salida_utims[idx] = e.T + taa
            e.tsa_utim[idx] = "A"
            e.sta_utims += taa
        else:
            e.ito_utims[idx] = e.T
            e.tp_salida_utims[idx] = INF

    def _salida_auto(self, idx: int):
        e = self.estado

        tiempo_entre_eventos = e.tp_salida_autos[idx] - e.T
        self._sumar_tiempos_permanencia(tiempo_entre_eventos)

        e.T = e.tp_salida_autos[idx]

        e.NSV -= 1
        e.cant_salidas_autos += 1

        if e.NSV >= e.c_autos:
            tav = self._generar_tav()
            e.tp_salida_autos[idx] = e.T + tav
            e.sta_autos += tav
        else:
            e.ito_autos[idx] = e.T
            e.tp_salida_autos[idx] = INF

    # --- Acumulacion ---

    def _sumar_tiempos_permanencia(self, tiempo_entre_eventos: float) -> None:
        e = self.estado
        e.stp_utims += (e.NSR + e.NSA) * tiempo_entre_eventos
        e.stp_autos += e.NSV * tiempo_entre_eventos

    # --- Seleccion de servidor libre ---

    def _elegir_utim_libre(self) -> int:
        e = self.estado
        mejor_idx = -1
        mayor_ociosidad = -1
        for i in range(e.c_utims):
            if e.tp_salida_utims[i] == INF:
                ociosidad = e.T - e.ito_utims[i]
                if ociosidad > mayor_ociosidad:
                    mayor_ociosidad = ociosidad
                    mejor_idx = i
        return mejor_idx

    def _elegir_auto_libre(self) -> int:
        e = self.estado
        mejor_idx = -1
        mayor_ociosidad = -1
        for i in range(e.c_autos):
            if e.tp_salida_autos[i] == INF:
                ociosidad = e.T - e.ito_autos[i]
                if ociosidad > mayor_ociosidad:
                    mayor_ociosidad = ociosidad
                    mejor_idx = i
        return mejor_idx

    # --- Generadores de variables aleatorias (metodo de la inversa) ---

    def _generar_ier(self) -> int:
        """Exponencial: intervalo entre llegadas Rojos."""
        valor = generar(TipoVariable.IER)
        return max(1, round(valor))

    def _generar_iea(self) -> int:
        """Exponencial-Potencia: intervalo entre llegadas Amarillos."""
        valor = generar(TipoVariable.IEA)
        return max(1, round(valor))

    def _generar_iev(self) -> int:
        """Gen. Extreme Value: intervalo entre llegadas Verdes."""
        valor = generar(TipoVariable.IEV)
        return max(1, round(valor))

    def _generar_tar(self) -> int:
        """Burr XII: tiempo de atencion Rojos."""
        valor = generar(TipoVariable.TAR)
        return max(1, round(valor))

    def _generar_taa(self) -> int:
        """Cauchy: tiempo de atencion Amarillos."""
        valor = generar(TipoVariable.TAA)
        return max(1, round(valor))

    def _generar_tav(self) -> int:
        """Hyp. Secant: tiempo de atencion Verdes."""
        valor = generar(TipoVariable.TAV)
        return max(1, round(valor))

    # --- Resultados ---

    def _obtener_resultados(self) -> dict:
        """Retorna los resultados de la simulación como un diccionario."""
        e = self.estado

        total_utim_casos = e.NTR + e.NTA
        pea_utims = (e.stp_utims / total_utim_casos) if total_utim_casos > 0 else 0.0
        pea_autos = (e.stp_autos / e.NTV) if e.NTV > 0 else 0.0
        p_deriv = (e.cant_deriv_rojos * 100.0 / e.NTR) if e.NTR > 0 else 0.0
        
        # Promedio de ociosidad de UTIMs y Autos
        prom_ociosidad_utims = (sum(e.sto_utims) / e.c_utims * 100.0 / e.T) if e.T > 0 and e.c_utims > 0 else 0.0
        prom_ociosidad_autos = (sum(e.sto_autos) / e.c_autos * 100.0 / e.T) if e.T > 0 and e.c_autos > 0 else 0.0
        
        # Mediana de ociosidad de UTIMs y Autos
        mediana_ociosidad_utims = (statistics.median(e.sto_utims) * 100.0 / e.T) if e.T > 0 else 0.0
        mediana_ociosidad_autos = (statistics.median(e.sto_autos) * 100.0 / e.T) if e.T > 0 else 0.0

        resultados = {
            'CANTIDAD_UTIMS': e.c_utims,
            'CANTIDAD_AUTOS': e.c_autos,
            'T': e.T,
            'NTR': e.NTR,
            'NTA': e.NTA,
            'NTV': e.NTV,
            'CANTIDAD_SALIDAS_UTIM': e.cant_salidas_utim,
            'CANT_SALIDAS_AUTOS': e.cant_salidas_autos,
            'CANTIDAD_DERIVACIONES_ROJOS': e.cant_deriv_rojos,
            'PEA_UTIMS': pea_utims,
            'PEA_AUTOS': pea_autos,
            'PORCENTAJE_DERIVACIONES': p_deriv,
            'PROMEDIO_OCIOSIDAD_UTIMS': prom_ociosidad_utims,
            'PROMEDIO_OCIOSIDAD_AUTOS': prom_ociosidad_autos,
            'MEDIANA_OCIOSIDAD_UTIMS': mediana_ociosidad_utims,
            'MEDIANA_OCIOSIDAD_AUTOS': mediana_ociosidad_autos
        }
        
        return resultados
