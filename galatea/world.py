"""
Mundo de Galatea: entorno 2D con campos de estímulos.
Cada tipo de estímulo tiene presencia espacial y temporal.
"""

import math
import random


class World:
    def __init__(self, width: int, height: int, stimulus_types: list[str]):
        self.width = width
        self.height = height
        self.stimulus_types = list(stimulus_types)
        self.time = 0

        # Estado de Galatea
        self.pos = [width / 2.0, height / 2.0]
        self.vel = [0.0, 0.0]
        self.trail: list[tuple[float, float]] = []
        self.max_trail = 80

        self._init_sources()

    def _init_sources(self):
        """Inicializa las fuentes de estímulo en el mundo."""
        w, h = self.width, self.height

        # Fuente de luz: se mueve lentamente
        self.luz_pos = [w * 0.7, h * 0.3]

        # Fuentes químicas: puntos fijos de atracción
        self.quimico_sources = [
            [random.uniform(w * 0.15, w * 0.85),
             random.uniform(h * 0.15, h * 0.85)]
            for _ in range(2)
        ]

        # Zonas de temperatura: caliente y fría
        self.temp_zones = [
            {'pos': [w * 0.25, h * 0.25], 'sign': +1.0},  # caliente
            {'pos': [w * 0.75, h * 0.75], 'sign': -1.0},  # fría
        ]

    def get_stimuli(self) -> dict[str, float]:
        """Calcula los valores de estímulo en la posición actual de Galatea."""
        stimuli: dict[str, float] = {}
        x, y = self.pos

        if 'luz' in self.stimulus_types:
            osc = 0.5 + 0.45 * math.sin(self.time * 0.04)
            dx, dy = x - self.luz_pos[0], y - self.luz_pos[1]
            dist = math.sqrt(dx**2 + dy**2) + 1
            stimuli['luz'] = min(1.0, osc / (1 + dist * 0.004))

        if 'temperatura' in self.stimulus_types:
            val = 0.5
            for z in self.temp_zones:
                dx, dy = x - z['pos'][0], y - z['pos'][1]
                dist = math.sqrt(dx**2 + dy**2) + 1
                val += z['sign'] * 100.0 / (dist + 100.0)
            stimuli['temperatura'] = max(0.0, min(1.0, val))

        if 'quimico' in self.stimulus_types:
            val = 0.0
            for src in self.quimico_sources:
                dx, dy = x - src[0], y - src[1]
                dist = math.sqrt(dx**2 + dy**2) + 1
                val += 90.0 / (dist + 90.0)
            stimuli['quimico'] = min(1.0, val)

        if 'tacto' in self.stimulus_types:
            margin = 55.0
            touch = max(
                max(0.0, margin - x) / margin,
                max(0.0, margin - y) / margin,
                max(0.0, x - (self.width - margin)) / margin,
                max(0.0, y - (self.height - margin)) / margin,
            )
            stimuli['tacto'] = min(1.0, touch)

        if 'gravedad' in self.stimulus_types:
            stimuli['gravedad'] = min(1.0, y / self.height)

        return stimuli

    def move(self, motor_signal: float, stimuli: dict[str, float]):
        """Actualiza la posición de Galatea según señal motora y estímulos."""
        x, y = self.pos

        # Movimiento browniano base: siempre activo, independiente de la energía
        fx = random.gauss(0, 0.8)
        fy = random.gauss(0, 0.8)

        if 'luz' in stimuli:
            dx = self.luz_pos[0] - x
            dy = self.luz_pos[1] - y
            dist = math.sqrt(dx**2 + dy**2) + 1
            fx += stimuli['luz'] * dx / dist * 2.0
            fy += stimuli['luz'] * dy / dist * 2.0

        if 'quimico' in stimuli:
            for src in self.quimico_sources:
                dx = src[0] - x
                dy = src[1] - y
                dist = math.sqrt(dx**2 + dy**2) + 1
                fx += stimuli['quimico'] * dx / dist
                fy += stimuli['quimico'] * dy / dist

        if 'gravedad' in stimuli:
            fy += stimuli['gravedad'] * 0.6

        if 'tacto' in stimuli and stimuli['tacto'] > 0.05:
            margin = 55.0
            if x < margin:
                fx += (margin - x) / margin * 3.5
            if x > self.width - margin:
                fx -= (x - (self.width - margin)) / margin * 3.5
            if y < margin:
                fy += (margin - y) / margin * 3.5
            if y > self.height - margin:
                fy -= (y - (self.height - margin)) / margin * 3.5

        # Ruido estocástico
        fx += random.gauss(0, motor_signal * 0.8)
        fy += random.gauss(0, motor_signal * 0.8)

        # Actualizar velocidad (amortiguada)
        speed = 1.5 + motor_signal * 3.0
        self.vel[0] = self.vel[0] * 0.72 + fx * speed * 0.28
        self.vel[1] = self.vel[1] * 0.72 + fy * speed * 0.28

        # Limitar velocidad máxima
        vmag = math.sqrt(self.vel[0]**2 + self.vel[1]**2)
        vmax = 4.5
        if vmag > vmax:
            self.vel[0] = self.vel[0] / vmag * vmax
            self.vel[1] = self.vel[1] / vmag * vmax

        # Actualizar posición
        self.pos[0] = max(5.0, min(self.width - 5.0, self.pos[0] + self.vel[0]))
        self.pos[1] = max(5.0, min(self.height - 5.0, self.pos[1] + self.vel[1]))

        # Rastro
        self.trail.append((self.pos[0], self.pos[1]))
        if len(self.trail) > self.max_trail:
            self.trail.pop(0)

    def update(self):
        """Actualiza el mundo (movimiento de fuentes de luz, tiempo)."""
        t = self.time
        self.luz_pos[0] += math.sin(t * 0.008) * 0.6
        self.luz_pos[1] += math.cos(t * 0.011) * 0.6
        self.luz_pos[0] = max(80.0, min(self.width - 80.0, self.luz_pos[0]))
        self.luz_pos[1] = max(80.0, min(self.height - 80.0, self.luz_pos[1]))
        self.time += 1

    def reset(self):
        """Reinicia posición de Galatea pero mantiene las fuentes."""
        self.pos = [self.width / 2.0, self.height / 2.0]
        self.vel = [0.0, 0.0]
        self.trail.clear()
        self.time = 0
        self._init_sources()
