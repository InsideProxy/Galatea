"""
Entorno de Galatea: fuente de estímulos externos.
Fase 1: solo intensidad de luz y posición.
"""

import random
import math


class Environment:
    def __init__(
        self,
        light_intensity: float = 0.5,
        position: list[float] | None = None,
    ):
        self.light_intensity = light_intensity
        self.position = position if position is not None else [0.0, 0.0, 0.0]
        self.time = 0

    def update(self):
        """
        El entorno cambia con el tiempo.
        La luz oscila suavemente (ciclo día/noche simplificado).
        """
        self.time += 1
        self.light_intensity = 0.5 + 0.4 * math.sin(self.time * 0.1)

    def apply_displacement(self, delta: list[float]):
        self.position = [self.position[i] + delta[i] for i in range(3)]

    def __repr__(self):
        return (
            f"Environment(luz={self.light_intensity:.3f}, "
            f"pos={[round(x, 2) for x in self.position]})"
        )
