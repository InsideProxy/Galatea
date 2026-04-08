# Bitácora de Diseño — Galatea

---

## Sesión 1 — 2026-04-08

### Punto de partida

Documento de diseño conceptual: `Proyecto GALATEA` (carpeta GALATEA).
Define a Galatea como un organismo artificial mínimo inspirado en hidrozoarios, con dinámica energética, resonancia y plasticidad.

---

### Fase 1 — Estructura básica (simulación estática)

**Objetivo:** implementar los componentes mínimos del documento de diseño.

**Archivos creados:**

```
galatea/
├── __init__.py
├── neuron.py       — Neuron + Micrograph
├── noesis.py       — Node + NoesisMatrix
├── environment.py  — Entorno con luz oscilante
├── soma.py         — Percepción y acción básica
└── dynamics.py     — Resonancia y decaimiento energético
simulacion.py       — Bucle de simulación por consola
```

**Decisiones de diseño:**

- Cada nodo cognitivo es un micrografo neuronal (red local de neuronas).
- La matriz noética contiene tres nodos iniciales: `valencias`, `luz`, `posición`.
- La energía total está acotada por `E_max = 1.0`. Si se supera, se normaliza.
- La resonancia refuerza nodos coactivos: el más activo tiende a dominar.
- El decaimiento es pasivo y constante.

**Resultado observado:**

El nodo `luz` monopoliza la energía. `valencias` llega a cero. Conducta emergente: el sistema se orienta hacia el estímulo más intenso sin que esto esté programado explícitamente.

---

### Fase 1b — Visualización estática

**Archivos creados:**

```
visualizar.py       — 3 gráficas matplotlib: energía, trayectoria, luz
```

**Problema encontrado:** `plt.show()` bloquea el programa en Windows.
**Solución:** guardar PNG y abrirlo con el visor nativo (`subprocess.Popen`).

---

### Fase 2 — Simulación interactiva con Pygame

**Objetivo:** entorno visual en tiempo real, red neuronal visible, parámetros variables.

**Dependencia instalada:** `pygame 2.6.1` (vía Anaconda Python 3.13).

**Archivos creados:**

```
galatea/
├── stimuli.py      — Metadatos de estímulos + función energy_to_color
├── network.py      — Red neuronal plana (NeuralNetwork + Neuron)
├── world.py        — Mundo 2D con campos de estímulos espaciales
└── renderer.py     — Motor pygame (mundo + red + barra de stats)
sim_interactiva.py  — Entrada de configuración + bucle interactivo
```

**Arquitectura de la red neuronal (rediseño):**

Se abandona la estructura de micrografos anidados en favor de una **red plana** donde:
- Cada neurona puede ser **interna** o **receptora somática**.
- Las receptoras se conectan directamente a campos del entorno.
- La señal motora es la energía media de las neuronas internas.

**Tipos de estímulos implementados:**

| Clave | Campo en el mundo |
|---|---|
| `luz` | Fuente puntual móvil, oscilación sinusoidal |
| `temperatura` | Dos zonas fijas (caliente/fría) |
| `quimico` | Dos focos de atracción química |
| `tacto` | Activación por proximidad a los bordes |
| `gravedad` | Gradiente vertical constante |

**Layout de la ventana (1200 × 720 px):**

```
┌─────────────────────┬──────────────┐
│  MUNDO (720×620)    │  RED (480×620)│
│  Galatea + campos   │  Neuronas +  │
│  de estímulo        │  conexiones  │
├─────────────────────┴──────────────┤
│  BARRA (stats + controles)  1200×100│
└────────────────────────────────────┘
```

**Controles en tiempo real:**

| Tecla | Acción |
|---|---|
| `ESPACIO` | Pausa / reanuda |
| `R` | Reset — nueva configuración desde terminal |
| `N` | Añade neurona interna en vivo |
| `P` | Añade receptor somático en vivo |
| `+` / `-` | Acelera o frena la simulación |
| `Q` / `ESC` | Salir |

**Configuración inicial (pedir al arrancar):**

1. Número total de neuronas
2. Número conectadas a receptores somáticos
3. Tipos de estímulos activos (selección múltiple)

---

---

### Corrección — Movimiento de Galatea

**Problema:** Galatea no se movía al iniciar la simulación.

**Causa:** la señal motora (energía media de neuronas internas) era demasiado débil al arranque para superar el umbral de movimiento. La velocidad base dependía enteramente de esa señal, que empieza cerca de cero.

**Solución (3 cambios en `world.py` y `network.py`):**

1. **Movimiento browniano base** — añadido en `world.py`: Galatea tiene siempre una deriva aleatoria activa (`random.gauss(0, 0.8)`) independiente de la energía neuronal. Representa actividad motora espontánea mínima.

2. **Velocidad base aumentada** — `speed = 1.5 + motor_signal * 3.0` en lugar de `motor_signal * 2.8`. Garantiza desplazamiento visible incluso con señal motora débil.

3. **Energía inicial de neuronas aumentada** — de `uniform(0.05, 0.2)` a `uniform(0.15, 0.4)`. La red arranca con más actividad, generando señal motora útil desde el primer paso.

**Resultado:** movimiento visible desde el inicio. El ruido browniano da vida al organismo incluso en ausencia de estímulos fuertes; los estímulos orientan y amplifican ese movimiento.

---

### Pendientes / próximas fases

- [ ] **Plasticidad sináptica**: pesos de conexión que cambian con la coactivación (Hebb).
- [ ] **Plasticidad estructural**: creación y eliminación automática de conexiones.
- [ ] **Nodo de Valencias**: regulación homeostática que evite que un nodo monopolice la energía.
- [ ] **Instintos como operadores**: fototaxis, quimiotaxis, etc.
- [ ] **Memoria**: registro de estados pasados que modulen la conducta presente.
- [ ] **Exportar datos**: guardar series temporales de energía y trayectoria para análisis.
