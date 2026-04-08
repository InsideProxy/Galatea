"""
Matriz Noética: el estado interno completo de Galatea.
Contiene nodos cognitivos de distintos tipos y gestiona
la restricción energética global.
"""

from galatea.neuron import Micrograph


NODE_TYPES = ("valencias", "imaginario", "procedural")


class Node:
    """
    Nodo cognitivo: un micrografo tipificado dentro de la matriz noética.
    """

    def __init__(self, name: str, node_type: str, num_neurons: int = 4):
        if node_type not in NODE_TYPES:
            raise ValueError(f"Tipo de nodo desconocido: {node_type}. Tipos válidos: {NODE_TYPES}")
        self.name = name
        self.type = node_type
        self.micrograph = Micrograph(name, num_neurons=num_neurons)

    @property
    def energy(self) -> float:
        return self.micrograph.total_energy

    @energy.setter
    def energy(self, value: float):
        # Distribuye el valor entre las neuronas del micrografo
        per_neuron = value / len(self.micrograph.neurons)
        for neuron in self.micrograph.neurons.values():
            neuron.energy = max(0.0, per_neuron)

    def activate(self, stimulus: float = 0.0):
        self.micrograph.activate(stimulus)

    def decay(self, rate: float = 0.01):
        self.micrograph.decay(rate)

    def __repr__(self):
        return f"Node({self.name}, type={self.type}, E={self.energy:.3f})"


class NoesisMatrix:
    """
    Estado representacional interno de Galatea.
    Gestiona todos los nodos y la restricción energética global.
    """

    def __init__(self, energy_max: float = 1.0):
        self.nodes: dict[str, Node] = {}
        self.energy_max = energy_max
        self._build_default_nodes()

    def _build_default_nodes(self):
        """Crea la configuración inicial mínima de Galatea."""
        self.add_node("valencias", "valencias")
        self.add_node("luz", "imaginario")
        self.add_node("posicion", "imaginario")

    def add_node(self, name: str, node_type: str, num_neurons: int = 4):
        self.nodes[name] = Node(name, node_type, num_neurons)

    def get_node(self, name: str) -> Node:
        if name not in self.nodes:
            raise KeyError(f"Nodo '{name}' no existe en la matriz noética.")
        return self.nodes[name]

    @property
    def total_energy(self) -> float:
        return sum(n.energy for n in self.nodes.values())

    def normalize_energy(self):
        """
        Si la energía total supera el máximo, escala todos los nodos
        para conservar el límite energético.
        """
        total = self.total_energy
        if total > self.energy_max and total > 0:
            factor = self.energy_max / total
            for node in self.nodes.values():
                node.energy *= factor

    def decay_all(self, rate: float = 0.01):
        for node in self.nodes.values():
            node.decay(rate)

    def state_summary(self) -> dict:
        return {name: round(node.energy, 4) for name, node in self.nodes.items()}

    def __repr__(self):
        lines = [f"NoesisMatrix (E_max={self.energy_max}, E_total={self.total_energy:.3f})"]
        for node in self.nodes.values():
            lines.append(f"  {node}")
        return "\n".join(lines)
