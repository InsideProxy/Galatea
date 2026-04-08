# Galatea

**Simulación de un sistema cognitivo artificial mínimo**

Galatea es un organismo artificial inspirado en estructuras biológicas primitivas (análogas a hidrozoarios). Su dinámica interna se basa en la evolución de estados representacionales bajo restricciones energéticas, acoplamiento con el entorno y plasticidad estructural.

> No es un modelo de inteligencia artificial estándar. Es la simulación de un sistema vivo artificial para estudiar la emergencia de conducta, organización funcional y clases cognitivas desde una base proto-biológica.

---

## Estructura del sistema

### Matriz de representación (Noesis)

El estado interno del sistema es una red neuronal plana donde cada neurona puede ser:

- **Interna** — procesa información por resonancia
- **Receptora somática** — conectada a un tipo de estímulo del entorno

La energía total está acotada globalmente (`E_max`). Si se supera, el sistema normaliza.

### Dinámica

- **Resonancia**: los nodos coactivos se refuerzan mutuamente
- **Decaimiento**: pérdida energética pasiva constante
- **Señal motora**: energía media de las neuronas internas → desplazamiento en el mundo

### Sistema somático

Tipos de estímulos disponibles:

| Estímulo | Campo en el mundo |
|---|---|
| Luz | Fuente puntual móvil, oscilación sinusoidal |
| Temperatura | Zonas calientes y frías |
| Químico | Focos de atracción química |
| Tacto | Activación por proximidad a bordes |
| Gravedad | Gradiente vertical constante |

---

## Instalación

```bash
git clone https://github.com/TU_USUARIO/galatea.git
cd galatea
pip install pygame matplotlib
```

Requiere Python 3.10+.

---

## Uso

### Simulación interactiva (Pygame)

```bash
python sim_interactiva.py
```

Al arrancar pide configuración en la terminal:
1. Número total de neuronas
2. Cuántas conectadas a receptores somáticos
3. Tipos de estímulos activos

**Controles:**

| Tecla | Acción |
|---|---|
| `ESPACIO` | Pausa / reanuda |
| `R` | Reset — nueva configuración |
| `N` | Añade neurona interna en vivo |
| `P` | Añade receptor somático en vivo |
| `+` / `-` | Acelera / frena la simulación |
| `Q` / `ESC` | Salir |

### Simulación básica (consola)

```bash
python simulacion.py
```

### Visualización estática

```bash
python visualizar.py
```

Genera `galatea_fase1.png` con energía por nodo, trayectoria y luz del entorno.

---

## Estructura de archivos

```
galatea/
├── stimuli.py      — Metadatos de estímulos y función de color
├── network.py      — Red neuronal plana (NeuralNetwork + Neuron)
├── world.py        — Mundo 2D con campos de estímulos espaciales
├── renderer.py     — Motor de renderizado pygame
├── neuron.py       — Neuron + Micrograph (Fase 1)
├── noesis.py       — Node + NoesisMatrix (Fase 1)
├── environment.py  — Entorno básico (Fase 1)
├── soma.py         — Percepción y acción básica (Fase 1)
└── dynamics.py     — Resonancia y decaimiento (Fase 1)
sim_interactiva.py  — Simulación interactiva principal
simulacion.py       — Simulación por consola
visualizar.py       — Visualización matplotlib
Bitácora.md         — Diario de diseño del sistema
```

---

## Versiones

- **v0.1** — Sistema determinista: movimiento dirigido únicamente por señal motora y estímulos
- **v0.2** — Movimiento browniano: deriva aleatoria base siempre activa, independiente de la energía neuronal

---

## Fases de desarrollo

- [x] Fase 1 — Energía + nodos básicos
- [x] Fase 2 — Resonancia
- [x] Fase 3 — Sistema somático multi-estímulo
- [x] Fase 4 — Simulación interactiva (Pygame)
- [ ] Fase 5 — Plasticidad sináptica (Hebb)
- [ ] Fase 6 — Plasticidad estructural
- [ ] Fase 7 — Nodo de Valencias (homeostasis)
- [ ] Fase 8 — Memoria

---

## Contexto teórico

Galatea se enmarca en el proyecto **Ariadna**, una investigación sobre semántica teleológica y sistemas cognitivos artificiales. El diseño se inspira en:

- Teoría de sistemas dinámicos
- Biología mínima (organismos sin sistema nervioso centralizado)
- Principios de conservación energética aplicados a la cognición

---

## Licencia

MIT — libre para usar, modificar y distribuir.
