"""
Dinámica interna: resonancia y plasticidad.
Fase 1: resonancia básica entre nodos.
Fase 2 (futura): plasticidad sináptica y estructural.
"""

from galatea.noesis import NoesisMatrix, Node


def resonance(node_i: Node, node_j: Node, gamma: float = 0.05):
    """
    Transferencia energética por resonancia entre dos nodos.
    El nodo con más energía cede parte al otro.
    """
    delta = gamma * node_i.energy * node_j.energy
    node_j.energy += delta
    node_i.energy = max(0.0, node_i.energy - delta * 0.5)


def apply_resonance(N: NoesisMatrix, gamma: float = 0.05):
    """
    Aplica resonancia entre todos los pares de nodos activos.
    Solo se acoplan nodos con energía > 0.
    """
    nodes = list(N.nodes.values())
    for i in range(len(nodes)):
        for j in range(i + 1, len(nodes)):
            if nodes[i].energy > 0 and nodes[j].energy > 0:
                resonance(nodes[i], nodes[j], gamma)


def update_nodes(N: NoesisMatrix, decay_rate: float = 0.005):
    """Actualiza todos los nodos: decaimiento energético."""
    N.decay_all(rate=decay_rate)
