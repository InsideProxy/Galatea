"""
Unidades básicas: Neurona y Micrografo.
Cada micrografo es una red de neuronas que forma un nodo cognitivo.
"""


class Neuron:
    def __init__(self, neuron_id: str, energy: float = 0.0):
        self.id = neuron_id
        self.energy = energy
        self.connections: dict[str, float] = {}  # {neuron_id: weight}

    def connect(self, other: "Neuron", weight: float = 1.0):
        self.connections[other.id] = weight

    def disconnect(self, other: "Neuron"):
        self.connections.pop(other.id, None)

    def __repr__(self):
        return f"Neuron({self.id}, e={self.energy:.3f})"


class Micrograph:
    """
    Red neuronal local que implementa un nodo cognitivo.
    La actividad emerge de la interacción entre sus neuronas.
    """

    def __init__(self, name: str, num_neurons: int = 4, init_energy: float = 0.1):
        self.name = name
        self.neurons: dict[str, Neuron] = {}
        for i in range(num_neurons):
            nid = f"{name}_n{i}"
            self.neurons[nid] = Neuron(nid, energy=init_energy)

    @property
    def total_energy(self) -> float:
        return sum(n.energy for n in self.neurons.values())

    def activate(self, stimulus: float = 0.0):
        """Distribuye un estímulo externo por las neuronas del micrografo."""
        for neuron in self.neurons.values():
            neuron.energy += stimulus / len(self.neurons)

    def decay(self, rate: float = 0.01):
        """Decaimiento energético natural."""
        for neuron in self.neurons.values():
            neuron.energy = max(0.0, neuron.energy - rate)

    def __repr__(self):
        return f"Micrograph({self.name}, neurons={len(self.neurons)}, E={self.total_energy:.3f})"
