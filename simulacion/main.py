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


class TipoEvento(Enum):
    ENTRADA_SERV_ROJO = auto()
    ENTRADA_SERV_AMARILLO = auto()
    ENTRADA_SERV_VERDE = auto()
    SALIDA_UTIM = auto()
    SALIDA_AUTO = auto()


# infinito
INF = float("inf")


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

    def simular(self, tiempo_final: float)-> None:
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

        self._calcular_e_imprimir_resultados()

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

    def _u(self, a: float, b: float) -> float:
        return a + (b - a) * self.estado.rnd.random()

    def _generar_ier(self) -> int:
        """Exponencial: intervalo entre llegadas Rojos."""
        u = self._u(0.01, 0.989)
        valor = -8.9383 * math.log(1 - u)
        return max(1, round(valor))

    def _generar_iea(self) -> int:
        """Exponencial-Potencia: intervalo entre llegadas Amarillos."""
        u = self._u(0.05, 0.991)
        valor: float = 10.8826 * (math.log(1 - math.log(1 - u))) ** (1.0 / 0.5432)
        return max(1, round(valor))

    def _generar_iev(self) -> int:
        """Gen. Extreme Value: intervalo entre llegadas Verdes."""
        u = self._u(0.02, 0.959)
        valor = 3.7270 + 4.0680 * (
            (1 - (-math.log(u)) ** (-0.7668)) / (-0.7668)
        )
        return max(1, round(valor))

    def _generar_tar(self) -> int:
        """Burr XII: tiempo de atencion Rojos."""
        u = self._u(0.02, 0.98)
        inner = (1.0 - u) ** (-1.0 / 0.2237) - 1.0
        valor = -54.9924 + 73.5755 * inner ** (1.0 / 15.9790)
        return max(1, round(valor))

    def _generar_taa(self) -> int:
        """Cauchy: tiempo de atencion Amarillos."""
        u = self._u(0.093, 0.9892)
        valor = 23.3829 + 6.8899 * math.tan(math.pi * (u - 0.5))
        return max(1, round(valor))

    def _generar_tav(self) -> int:
        """Hyp. Secant: tiempo de atencion Verdes."""
        u = self._u(0.027, 0.998)
        ang = (math.pi / 2.0) * (u - 0.5)
        valor = 20.2621 + 2.0 * 6.2747 * math.atanh(math.tan(ang))
        return max(1, round(valor))

    # --- Resultados ---

    def _calcular_e_imprimir_resultados(self):
        e = self.estado

        print(f"\n=== Resultados ===")
        print(f"Tiempo simulado (T): {e.T:.2f} min")
        print("Resumen de Eventos:")
        print(f"Cantidad de Entradas Rojos: {e.NTR}")
        print(f"Cantidad de Entradas Amarillos: {e.NTA}")
        print(f"Cantidad de Entradas Verdes: {e.NTV}")
        print(f"Cantidad de Salidas UTIMs: {e.cant_salidas_utim}")
        print(f"Cantidad de Salidas Autos: {e.cant_salidas_autos}")
        print("\n=============================================")

        print(f"\nVariables de Control:  UTIMs={e.c_utims}, Autos={e.c_autos}")

        for i in range(e.c_utims):
            pto = (e.sto_utims[i] * 100.0 / e.T) if e.T > 0 else 0.0
            print(f"UTIM {i}: %Ocioso = {pto:.2f}%")

        for i in range(e.c_autos):
            pto = (e.sto_autos[i] * 100.0 / e.T) if e.T > 0 else 0.0
            print(f"Auto {i}: %Ocioso = {pto:.2f}%")

        p_deriv = (e.cant_deriv_rojos * 100.0 / e.NTR) if e.NTR > 0 else 0.0

        total_utim_casos = e.NTR + e.NTA
        pea_utims = (e.stp_utims / total_utim_casos) if total_utim_casos > 0 else 0.0
        pea_autos = (e.stp_autos / e.NTV) if e.NTV > 0 else 0.0

        print(f"\nVariables de Control:  UTIMs={e.c_utims}, Autos={e.c_autos}")
        print(f"Prom. Permanencia UTIMs:  {pea_utims:.2f} min  (sobre R+A = {total_utim_casos})")
        print(f"Prom. Permanencia Autos:  {pea_autos:.2f} min  (sobre V = {e.NTV})")
        print(f"% Derivaciones Rojos:     {p_deriv:.2f}%")
        print("\n=== Fin de Resultados ===")
        print("-------------------------------------------------")


if __name__ == "__main__":

    import argparse

    parser = argparse.ArgumentParser(description="Simulacion de cabina de servicio")
    parser.add_argument("--c-utims", type=int, default=17)  # pyright: ignore[reportUnusedCallResult]
    parser.add_argument("--c-autos", type=int, default=9)  # pyright: ignore[reportUnusedCallResult]
    parser.add_argument("--tiempo-final", type=int, default=480)  # pyright: ignore[reportUnusedCallResult]
    args = parser.parse_args()

    sim = Simulacion(c_utims=int(args.c_utims), c_autos=int(args.c_autos))  # pyright: ignore[reportAny]
    sim.simular(tiempo_final=float(args.tiempo_final))  # pyright: ignore[reportAny]
    print("Fin de la simulacion")
