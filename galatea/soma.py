"""
Sistema somático: percepción y acción.
Convierte estímulos del entorno en activación de nodos,
y estados internos en conducta motora.
"""

import random
from galatea.noesis import NoesisMatrix
from galatea.environment import Environment


# --- PERCEPCIÓN ---

def sense(N: NoesisMatrix, env: Environment):
    """Lee el entorno y activa los nodos sensoriales correspondientes."""
    sense_light(N, env)
    sense_position(N, env)


def sense_light(N: NoesisMatrix, env: Environment):
    """La intensidad de luz activa el nodo imaginario de luz."""
    node = N.get_node("luz")
    node.activate(stimulus=env.light_intensity * 0.2)


def sense_position(N: NoesisMatrix, env: Environment):
    """La posición influye en el nodo imaginario de posición."""
    node = N.get_node("posicion")
    # La distancia al origen modula la activación
    distance = sum(x**2 for x in env.position) ** 0.5
    node.activate(stimulus=min(0.1, distance * 0.01))


# --- ACCIÓN ---

def act(N: NoesisMatrix, env: Environment, threshold: float = 0.1):
    """
    Convierte el estado interno en acción motora.
    Si el nodo de luz tiene suficiente energía, Galatea se mueve.
    """
    luz_energy = N.get_node("luz").energy
    if luz_energy > threshold:
        # Movimiento aleatorio ponderado por energía
        magnitude = luz_energy * 0.5
        delta = [
            random.uniform(-magnitude, magnitude),
            random.uniform(-magnitude, magnitude),
            0.0,
        ]
        env.apply_displacement(delta)
