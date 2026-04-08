"""
Galatea — Simulación Interactiva
=================================
Ejecutar: python sim_interactiva.py

Controles en la ventana:
  ESPACIO  → pausar / reanudar
  R        → reset (vuelve a pedir configuración)
  N        → añadir neurona interna
  P        → añadir neurona receptora
  + / -    → aumentar / reducir velocidad
  Q / ESC  → salir
"""

from galatea.network  import NeuralNetwork
from galatea.world    import World
from galatea.renderer import Renderer, WORLD_W, WORLD_H, NEURAL_W, NEURAL_H
from galatea.stimuli  import STIMULUS_KEYS

# ── Tipos de estímulo disponibles ────────────────────────────────────────────

DESCRIPTIONS = {
    'luz':         '1. Luz          — campo lumínico oscilante con fuente móvil',
    'temperatura': '2. Temperatura  — zonas calientes y frías en el espacio',
    'quimico':     '3. Químico      — gradientes de atracción química',
    'tacto':       '4. Tacto        — proximidad a los bordes del mundo',
    'gravedad':    '5. Gravedad     — campo gravitacional vertical',
}


# ── Input de configuración ────────────────────────────────────────────────────

def pedir_entero(mensaje: str, minimo: int, maximo: int) -> int:
    while True:
        try:
            v = int(input(mensaje))
            if minimo <= v <= maximo:
                return v
            print(f"  → Introduce un número entre {minimo} y {maximo}.")
        except ValueError:
            print("  → Introduce un número entero.")


def pedir_configuracion() -> tuple[int, int, list[str]]:
    print()
    print("╔══════════════════════════════════════════════════╗")
    print("║       GALATEA — Configuración inicial            ║")
    print("╚══════════════════════════════════════════════════╝")

    n = pedir_entero(
        "\nNúmero total de neuronas (mín 3, recomendado 6-25): ",
        minimo=3, maximo=100
    )

    r = pedir_entero(
        f"Neuronas conectadas a receptores somáticos (1 – {n-1}): ",
        minimo=1, maximo=n - 1
    )

    print("\nTipos de estímulos disponibles:")
    for desc in DESCRIPTIONS.values():
        print(f"  {desc}")

    while True:
        raw = input("\nSelecciona (ej: 1,3  o  1,2,4  o  'todos'): ").strip()
        if raw.lower() in ('todos', 'all'):
            indices = list(range(1, 6))
        else:
            try:
                indices = [int(x.strip()) for x in raw.split(',') if x.strip()]
            except ValueError:
                print("  → Formato incorrecto. Usa números separados por comas.")
                continue

        stimulus_types = [STIMULUS_KEYS[i - 1] for i in indices if 1 <= i <= 5]
        if not stimulus_types:
            print("  → Elige al menos un tipo de estímulo.")
            continue

        # Si hay más receptores que tipos de estímulo, repetir tipos
        while len(stimulus_types) < r:
            stimulus_types = (stimulus_types * 4)[:r]

        break

    print()
    print("──────────────────────────────────────────────────")
    print(f"  Neuronas totales:     {n}")
    print(f"  Receptores somáticos: {r}")
    print(f"  Estímulos:            {', '.join(stimulus_types)}")
    print("──────────────────────────────────────────────────")
    input("\n  Presiona ENTER para iniciar la simulación...")

    return n, r, stimulus_types


# ── Construcción del sistema ──────────────────────────────────────────────────

def construir(n_neurons: int, n_receptors: int,
              stimulus_types: list[str]) -> tuple[NeuralNetwork, World]:
    network = NeuralNetwork(n_neurons, n_receptors, stimulus_types)
    network.layout(NEURAL_W, NEURAL_H)
    world = World(WORLD_W, WORLD_H, stimulus_types)
    return network, world


# ── Bucle principal ───────────────────────────────────────────────────────────

def run():
    n_neurons, n_receptors, stimulus_types = pedir_configuracion()
    network, world = construir(n_neurons, n_receptors, stimulus_types)

    renderer = Renderer()
    paused   = False
    speed    = 1
    t        = 0

    while True:
        ev = renderer.handle_events()

        if ev['quit']:
            break

        if ev['pause']:
            paused = not paused

        if ev['reset']:
            # Pide nueva configuración en la terminal (ventana sigue abierta)
            renderer.flip()  # mantener ventana visible
            n_neurons, n_receptors, stimulus_types = pedir_configuracion()
            network, world = construir(n_neurons, n_receptors, stimulus_types)
            t = 0
            paused = False

        if ev['speed_up']:
            speed = min(8, speed + 1)
        if ev['speed_down']:
            speed = max(1, speed - 1)

        if ev['add_neuron']:
            network.add_neuron(panel_w=NEURAL_W, panel_h=NEURAL_H)
            print(f"[N] Neurona interna añadida → total: {len(network.neurons)}")

        if ev['add_receptor']:
            # Cicla por los tipos de estímulo disponibles
            idx = network.n_receptors % len(network.stimulus_types)
            stype = network.stimulus_types[idx]
            network.add_neuron(is_receptor=True, receptor_type=stype,
                               panel_w=NEURAL_W, panel_h=NEURAL_H)
            # Asegurarse de que el mundo procesa ese estímulo
            if stype not in world.stimulus_types:
                world.stimulus_types.append(stype)
            print(f"[P] Receptor '{stype}' añadido → total: {len(network.neurons)}")

        # ── Paso de simulación ────────────────────────────────────────────
        if not paused:
            for _ in range(speed):
                stimuli = world.get_stimuli()
                network.sense(stimuli)
                network.update()
                world.move(network.motor_signal(), stimuli)
                world.update()
                t += 1

        # ── Render ────────────────────────────────────────────────────────
        stimuli = world.get_stimuli()
        renderer.draw_world(world, stimuli)
        renderer.draw_neural(network)
        renderer.draw_bar(world, network, stimuli, paused, speed, t)
        renderer.flip(fps=60)

    renderer.quit()
    print("\nSimulación finalizada.")


if __name__ == '__main__':
    run()
