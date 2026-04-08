"""
Definición centralizada de tipos de estímulos.
"""

STIMULUS_META: dict[str, dict] = {
    'luz':         {'color': (255, 220,  50), 'label': 'Luz',         'numero': 1},
    'temperatura': {'color': (255,  80,  50), 'label': 'Temperatura', 'numero': 2},
    'quimico':     {'color': ( 80, 220,  80), 'label': 'Químico',     'numero': 3},
    'tacto':       {'color': (180, 100, 255), 'label': 'Tacto',       'numero': 4},
    'gravedad':    {'color': (100, 180, 255), 'label': 'Gravedad',    'numero': 5},
}

STIMULUS_KEYS = list(STIMULUS_META.keys())  # orden canónico


def energy_to_color(e: float) -> tuple[int, int, int]:
    """Mapea energía [0,1] a color: azul oscuro → cian → amarillo → rojo."""
    e = max(0.0, min(1.0, e))
    if e < 0.33:
        t = e / 0.33
        return (int(20 + 30 * t), int(20 + 180 * t), int(40 + 160 * t))
    elif e < 0.66:
        t = (e - 0.33) / 0.33
        return (int(50 + 150 * t), 200, int(200 - 150 * t))
    else:
        t = (e - 0.66) / 0.34
        return (int(200 + 55 * t), int(200 - 150 * t), int(50 - 30 * t))
