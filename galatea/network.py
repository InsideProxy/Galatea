"""
Red neuronal plana de Galatea.
Cada neurona puede ser interna o receptora somática.
Soporta adición dinámica de neuronas durante la simulación.
"""

import random
import math
from galatea.stimuli import energy_to_color, STIMULUS_META


class Neuron:
    def __init__(self, nid: int, is_receptor: bool = False,
                 receptor_type: str | None = None):
        self.id = nid
        self.energy: float = random.uniform(0.15, 0.4)
        self.is_receptor = is_receptor
        self.receptor_type = receptor_type
        self.pos: tuple[int, int] = (0, 0)          # posición en el panel neural
        self.connections: dict[int, float] = {}      # {target_id: weight}

    def connect_to(self, target_id: int, weight: float | None = None):
        if weight is None:
            weight = random.uniform(0.3, 1.0)
        self.connections[target_id] = weight

    @property
    def color(self) -> tuple[int, int, int]:
        return energy_to_color(self.energy)


class NeuralNetwork:
    def __init__(self, n_total: int, n_receptors: int,
                 stimulus_types: list[str], energy_max: float = 1.0):
        self.energy_max = energy_max
        self.stimulus_types = list(stimulus_types)
        self.neurons: list[Neuron] = []

        # Neuronas receptoras
        for i in range(n_receptors):
            stype = stimulus_types[i % len(stimulus_types)]
            self.neurons.append(Neuron(i, is_receptor=True, receptor_type=stype))

        # Neuronas internas
        for i in range(n_receptors, n_total):
            self.neurons.append(Neuron(i))

        self._init_connections()

    def _init_connections(self):
        n = len(self.neurons)
        if n < 2:
            return
        for neuron in self.neurons:
            n_conns = random.randint(1, min(3, n - 1))
            candidates = [j for j in range(n) if j != neuron.id]
            targets = random.sample(candidates, n_conns)
            for t in targets:
                neuron.connect_to(t)

    # ── Layout ──────────────────────────────────────────────────────────

    def layout(self, panel_w: int, panel_h: int):
        """Calcula posiciones en pantalla: receptores a la izquierda, internas en círculo."""
        receptors = [n for n in self.neurons if n.is_receptor]
        internals = [n for n in self.neurons if not n.is_receptor]

        left_x = 65
        if receptors:
            spacing = (panel_h - 60) / (len(receptors) + 1)
            for i, n in enumerate(receptors):
                n.pos = (left_x, int(30 + spacing * (i + 1)))

        cx = panel_w // 2 + 70
        cy = panel_h // 2
        r = min(panel_w // 3, panel_h // 2 - 55)
        if internals:
            for i, n in enumerate(internals):
                angle = 2 * math.pi * i / len(internals) - math.pi / 2
                n.pos = (
                    int(cx + r * math.cos(angle)),
                    int(cy + r * math.sin(angle)),
                )

    # ── Dinámica ─────────────────────────────────────────────────────────

    def sense(self, stimuli: dict[str, float]):
        """Alimenta los valores del entorno en las neuronas receptoras."""
        for n in self.neurons:
            if n.is_receptor and n.receptor_type in stimuli:
                n.energy = min(1.0, n.energy + stimuli[n.receptor_type] * 0.12)

    def update(self, decay: float = 0.005, gamma: float = 0.05):
        """Un paso: decaimiento + resonancia + normalización."""
        for n in self.neurons:
            n.energy = max(0.0, n.energy - decay)

        deltas = [0.0] * len(self.neurons)
        for n in self.neurons:
            for tid, w in n.connections.items():
                if tid < len(self.neurons):
                    d = gamma * w * n.energy * self.neurons[tid].energy
                    deltas[tid] += d
                    deltas[n.id] -= d * 0.5

        for n in self.neurons:
            n.energy = max(0.0, n.energy + deltas[n.id])

        total = self.total_energy
        if total > self.energy_max and total > 0:
            factor = self.energy_max / total
            for n in self.neurons:
                n.energy *= factor

    # ── Adición dinámica ─────────────────────────────────────────────────

    def add_neuron(self, is_receptor: bool = False,
                   receptor_type: str | None = None,
                   panel_w: int = 480, panel_h: int = 620):
        nid = len(self.neurons)
        n = Neuron(nid, is_receptor=is_receptor, receptor_type=receptor_type)
        n.energy = 0.15
        if self.neurons:
            targets = random.sample(range(len(self.neurons)), min(2, len(self.neurons)))
            for t in targets:
                n.connect_to(t)
                self.neurons[t].connect_to(nid)
        self.neurons.append(n)
        self.layout(panel_w, panel_h)
        if is_receptor and receptor_type and receptor_type not in self.stimulus_types:
            self.stimulus_types.append(receptor_type)

    # ── Señal motora ─────────────────────────────────────────────────────

    def motor_signal(self) -> float:
        """Energía media de las neuronas internas → señal motora."""
        internals = [n for n in self.neurons if not n.is_receptor]
        if not internals:
            return 0.0
        return sum(n.energy for n in internals) / len(internals)

    @property
    def total_energy(self) -> float:
        return sum(n.energy for n in self.neurons)

    @property
    def n_receptors(self) -> int:
        return sum(1 for n in self.neurons if n.is_receptor)
