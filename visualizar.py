"""
Visualización de la simulación de Galatea.
Ejecuta: python visualizar.py
"""

import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec

from galatea.noesis import NoesisMatrix
from galatea.environment import Environment
from galatea.soma import sense, act
from galatea.dynamics import apply_resonance, update_nodes


def run_and_collect(steps: int = 100):
    N = NoesisMatrix(energy_max=1.0)
    env = Environment(light_intensity=0.7)

    time = []
    energy_history = {name: [] for name in N.nodes}
    positions = []
    light_history = []

    for t in range(steps):
        sense(N, env)
        update_nodes(N)
        apply_resonance(N)
        act(N, env)
        env.update()
        N.normalize_energy()

        time.append(t)
        for name, node in N.nodes.items():
            energy_history[name].append(node.energy)
        positions.append(list(env.position))
        light_history.append(env.light_intensity)

    return time, energy_history, positions, light_history


def plot(steps: int = 100):
    time, energies, positions, light = run_and_collect(steps)

    fig = plt.figure(figsize=(14, 8))
    fig.suptitle("Galatea — Simulación Fase 1", fontsize=14, fontweight="bold")
    gs = gridspec.GridSpec(2, 2, figure=fig, hspace=0.4, wspace=0.35)

    colors = {
        "valencias": "#e05252",
        "luz":       "#f0a500",
        "posicion":  "#4a90d9",
    }

    # --- Gráfica 1: Energía por nodo ---
    ax1 = fig.add_subplot(gs[0, :])
    for name, vals in energies.items():
        ax1.plot(time, vals, label=name, color=colors.get(name, "gray"), linewidth=2)
    ax1.set_title("Energía de los nodos a lo largo del tiempo")
    ax1.set_xlabel("Paso temporal")
    ax1.set_ylabel("Energía")
    ax1.set_ylim(-0.02, 1.05)
    ax1.legend()
    ax1.grid(True, alpha=0.3)

    # --- Gráfica 2: Trayectoria espacial ---
    ax2 = fig.add_subplot(gs[1, 0])
    xs = [p[0] for p in positions]
    ys = [p[1] for p in positions]
    sc = ax2.scatter(xs, ys, c=time, cmap="plasma", s=20, zorder=3)
    ax2.plot(xs, ys, alpha=0.3, color="gray", linewidth=0.8)
    ax2.plot(xs[0], ys[0], "go", markersize=8, label="inicio")
    ax2.plot(xs[-1], ys[-1], "rs", markersize=8, label="fin")
    plt.colorbar(sc, ax=ax2, label="tiempo")
    ax2.set_title("Trayectoria de Galatea")
    ax2.set_xlabel("X")
    ax2.set_ylabel("Y")
    ax2.legend()
    ax2.grid(True, alpha=0.3)

    # --- Gráfica 3: Luz del entorno ---
    ax3 = fig.add_subplot(gs[1, 1])
    ax3.plot(time, light, color="#f0a500", linewidth=2)
    ax3.set_title("Intensidad de luz del entorno")
    ax3.set_xlabel("Paso temporal")
    ax3.set_ylabel("Luz")
    ax3.set_ylim(-0.05, 1.05)
    ax3.grid(True, alpha=0.3)

    plt.savefig("galatea_fase1.png", dpi=150, bbox_inches="tight")
    plt.close()
    print("Imagen guardada: galatea_fase1.png")

    import subprocess
    subprocess.Popen(["start", "galatea_fase1.png"], shell=True)


if __name__ == "__main__":
    plot(steps=100)
