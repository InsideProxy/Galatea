"""
Simulación principal de Galatea - Fase 1
Ejecuta: python simulacion.py
"""

from galatea.noesis import NoesisMatrix
from galatea.environment import Environment
from galatea.soma import sense, act
from galatea.dynamics import apply_resonance, update_nodes


def run(steps: int = 50, verbose: bool = True):
    # --- Inicialización ---
    N = NoesisMatrix(energy_max=1.0)
    env = Environment(light_intensity=0.7)

    print("=" * 50)
    print("GALATEA - Fase 1: Simulación")
    print("=" * 50)
    print(f"\nEstado inicial:\n{N}")
    print(f"Entorno inicial: {env}\n")
    print("-" * 50)

    history = []

    for t in range(steps):
        # 1. Percepción
        sense(N, env)

        # 2. Dinámica interna
        update_nodes(N)
        apply_resonance(N)

        # 3. Acción
        act(N, env)

        # 4. Actualización del entorno
        env.update()

        # 5. Normalización energética
        N.normalize_energy()

        # Registro
        snapshot = {"t": t, "state": N.state_summary(), "env": str(env)}
        history.append(snapshot)

        if verbose and (t % 10 == 0 or t == steps - 1):
            print(f"t={t:03d} | {N.state_summary()} | {env}")

    print("-" * 50)
    print(f"\nEstado final:\n{N}")
    print(f"Entorno final: {env}")
    return history


if __name__ == "__main__":
    run(steps=50)
