"""
Motor de renderizado pygame de Galatea.
Panel izquierdo: mundo (Galatea + estímulos).
Panel derecho: red neuronal en vivo.
Barra inferior: estadísticas y controles.
"""

import math
import pygame
from galatea.stimuli import energy_to_color, STIMULUS_META

# ── Paleta ────────────────────────────────────────────────────────────────────
BG_WORLD  = (8,  10, 22)
BG_NEURAL = (12, 14, 32)
BG_BAR    = (4,   5, 14)
WHITE     = (220, 225, 255)
GRAY      = (90,  95, 130)
ACCENT    = (80, 160, 255)

# ── Dimensiones ───────────────────────────────────────────────────────────────
WORLD_W  = 720
WORLD_H  = 620
NEURAL_W = 480
NEURAL_H = 620
BAR_H    = 100
TOTAL_W  = WORLD_W + NEURAL_W   # 1200
TOTAL_H  = WORLD_H + BAR_H      # 720


class Renderer:

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((TOTAL_W, TOTAL_H))
        pygame.display.set_caption("Galatea — Simulación Interactiva")
        self.clock = pygame.time.Clock()

        self.font_sm = pygame.font.SysFont("consolas", 12)
        self.font_md = pygame.font.SysFont("consolas", 15, bold=True)
        self.font_lg = pygame.font.SysFont("consolas", 19, bold=True)

        # Superficie reutilizable para transparencias
        self._conn_surf = pygame.Surface((NEURAL_W, NEURAL_H), pygame.SRCALPHA)
        self._world_overlay = pygame.Surface((WORLD_W, WORLD_H), pygame.SRCALPHA)

    # ── MUNDO ────────────────────────────────────────────────────────────────

    def draw_world(self, world, stimuli: dict[str, float]):
        surf = pygame.Surface((WORLD_W, WORLD_H))
        surf.fill(BG_WORLD)

        self._draw_stimulus_fields(surf, world, stimuli)
        self._draw_trail(surf, world)
        self._draw_galatea(surf, world, stimuli)
        self._draw_world_labels(surf, world, stimuli)

        self.screen.blit(surf, (0, 0))
        pygame.draw.rect(self.screen, GRAY, (0, 0, WORLD_W, WORLD_H), 1)

    def _draw_stimulus_fields(self, surf, world, stimuli):
        overlay = self._world_overlay
        overlay.fill((0, 0, 0, 0))

        if 'luz' in stimuli:
            cx, cy = int(world.luz_pos[0]), int(world.luz_pos[1])
            intensity = stimuli['luz']
            for i in range(8, 0, -1):
                r = int(220 * i / 8)
                alpha = int(intensity * 55 * (1 - i / 8))
                pygame.draw.circle(overlay, (255, 220, 50, alpha), (cx, cy), r)

        if 'quimico' in stimuli:
            for src in world.quimico_sources:
                cx, cy = int(src[0]), int(src[1])
                for i in range(6, 0, -1):
                    r = int(130 * i / 6)
                    alpha = int(stimuli['quimico'] * 45 * (1 - i / 6))
                    pygame.draw.circle(overlay, (80, 220, 80, alpha), (cx, cy), r)

        if 'temperatura' in stimuli:
            for z in world.temp_zones:
                cx, cy = int(z['pos'][0]), int(z['pos'][1])
                col = (255, 80, 50) if z['sign'] > 0 else (80, 100, 255)
                for i in range(5, 0, -1):
                    r = int(160 * i / 5)
                    alpha = int(28 * (1 - i / 5))
                    pygame.draw.circle(overlay, (*col, alpha), (cx, cy), r)

        if 'tacto' in stimuli and stimuli['tacto'] > 0.04:
            alpha = int(stimuli['tacto'] * 110)
            pygame.draw.rect(overlay, (180, 100, 255, alpha),
                             (0, 0, WORLD_W, WORLD_H), 28)

        if 'gravedad' in stimuli:
            for band in range(8):
                y_start = int(band * WORLD_H / 8)
                h_band  = WORLD_H // 8
                alpha = int(band * 7 * stimuli['gravedad'])
                pygame.draw.rect(overlay, (100, 180, 255, alpha),
                                 (0, y_start, WORLD_W, h_band))

        surf.blit(overlay, (0, 0))

    def _draw_trail(self, surf, world):
        n = len(world.trail)
        if n < 2:
            return
        trail_surf = self._world_overlay
        trail_surf.fill((0, 0, 0, 0))
        for i, (tx, ty) in enumerate(world.trail):
            ratio = i / n
            alpha = int(ratio * 180)
            r = max(1, int(1 + ratio * 3))
            pygame.draw.circle(trail_surf, (100, 200, 255, alpha),
                               (int(tx), int(ty)), r)
        surf.blit(trail_surf, (0, 0))

    def _draw_galatea(self, surf, world, stimuli):
        x, y = int(world.pos[0]), int(world.pos[1])

        # Color de destello según estímulo dominante
        glow_col = (80, 160, 255)
        if stimuli:
            dominant = max(stimuli, key=stimuli.get)
            glow_col = STIMULUS_META.get(dominant, {}).get('color', glow_col)

        # Aura exterior
        aura = self._world_overlay
        aura.fill((0, 0, 0, 0))
        for ring in range(6, 0, -1):
            r = 18 + ring * 9
            alpha = int(25 - ring * 3)
            pygame.draw.circle(aura, (*glow_col, max(0, alpha)), (x, y), r)
        surf.blit(aura, (0, 0))

        # Cuerpo
        pygame.draw.circle(surf, (160, 210, 255), (x, y), 14)
        pygame.draw.circle(surf, (230, 245, 255), (x, y), 9)
        # Núcleo
        pygame.draw.circle(surf, glow_col, (x, y), 5)
        # Contorno
        pygame.draw.circle(surf, WHITE, (x, y), 14, 1)

        # Indicador de velocidad
        vx, vy = world.vel
        vmag = math.sqrt(vx**2 + vy**2)
        if vmag > 0.15:
            ex = x + int(vx / vmag * 20)
            ey = y + int(vy / vmag * 20)
            pygame.draw.line(surf, (255, 255, 180), (x, y), (ex, ey), 2)

    def _draw_world_labels(self, surf, world, stimuli):
        # Etiqueta de la fuente de luz
        if 'luz' in stimuli:
            lx, ly = int(world.luz_pos[0]), int(world.luz_pos[1])
            pygame.draw.circle(surf, (255, 220, 50), (lx, ly), 5)
            label = self.font_sm.render("LUZ", True, (255, 220, 50))
            surf.blit(label, (lx + 8, ly - 8))

        # Etiqueta fuentes químicas
        if 'quimico' in stimuli:
            for src in world.quimico_sources:
                pygame.draw.circle(surf, (80, 220, 80),
                                   (int(src[0]), int(src[1])), 5)

        # Título panel
        t = self.font_md.render("MUNDO", True, GRAY)
        surf.blit(t, (8, 6))

    # ── RED NEURONAL ─────────────────────────────────────────────────────────

    def draw_neural(self, network):
        surf = pygame.Surface((NEURAL_W, NEURAL_H))
        surf.fill(BG_NEURAL)

        t = self.font_md.render("RED NEURONAL", True, GRAY)
        surf.blit(t, (NEURAL_W // 2 - t.get_width() // 2, 6))

        self._draw_connections(surf, network)
        self._draw_neurons(surf, network)
        self._draw_neural_legend(surf, network)

        self.screen.blit(surf, (WORLD_W, 0))
        pygame.draw.rect(self.screen, GRAY, (WORLD_W, 0, NEURAL_W, NEURAL_H), 1)

    def _draw_connections(self, surf, network):
        conn = self._conn_surf
        conn.fill((0, 0, 0, 0))
        for n in network.neurons:
            for tid, weight in n.connections.items():
                if tid >= len(network.neurons):
                    continue
                target = network.neurons[tid]
                alpha = int(weight * 90)
                col = (*energy_to_color(n.energy), alpha)
                thickness = max(1, int(weight * 2))
                pygame.draw.line(conn, col, n.pos, target.pos, thickness)
        surf.blit(conn, (0, 0))

    def _draw_neurons(self, surf, network):
        glow = self._conn_surf
        glow.fill((0, 0, 0, 0))

        for n in network.neurons:
            x, y = n.pos
            col = energy_to_color(n.energy)
            r = 11 + int(n.energy * 7)

            # Halo
            pygame.draw.circle(glow, (*col, 35), (x, y), r * 2)
            pygame.draw.circle(glow, (*col, 20), (x, y), r * 3)

        surf.blit(glow, (0, 0))

        for n in network.neurons:
            x, y = n.pos
            col = energy_to_color(n.energy)
            r = 11 + int(n.energy * 7)

            pygame.draw.circle(surf, col, (x, y), r)

            # Borde: amarillo para receptores, blanco para internas
            border_col = (255, 230, 60) if n.is_receptor else (140, 150, 200)
            border_w   = 3 if n.is_receptor else 1
            pygame.draw.circle(surf, border_col, (x, y), r, border_w)

            # Etiqueta
            if n.is_receptor and n.receptor_type:
                meta = STIMULUS_META.get(n.receptor_type, {})
                label_col = meta.get('color', WHITE)
                lbl = self.font_sm.render(n.receptor_type[:3].upper(), True, label_col)
                surf.blit(lbl, (x - lbl.get_width() // 2, y + r + 3))
            else:
                lbl = self.font_sm.render(str(n.id), True, (70, 80, 120))
                surf.blit(lbl, (x - lbl.get_width() // 2, y - lbl.get_height() // 2))

    def _draw_neural_legend(self, surf, network):
        x, y = 8, NEURAL_H - 85
        lines = [
            ("● receptor  ○ interna", GRAY),
            (f"Neuronas:   {len(network.neurons)}", WHITE),
            (f"Receptores: {network.n_receptors}", WHITE),
            (f"E total:    {network.total_energy:.3f}", WHITE),
            (f"Motor:      {network.motor_signal():.3f}", ACCENT),
        ]
        for i, (text, col) in enumerate(lines):
            surf.blit(self.font_sm.render(text, True, col), (x, y + i * 16))

    # ── BARRA INFERIOR ────────────────────────────────────────────────────────

    def draw_bar(self, world, network, stimuli, paused, speed, t):
        surf = pygame.Surface((TOTAL_W, BAR_H))
        surf.fill(BG_BAR)
        pygame.draw.line(surf, GRAY, (0, 0), (TOTAL_W, 0), 1)

        # Stats
        vx, vy = world.vel
        stats = (f"t={t:05d}   "
                 f"E={network.total_energy:.2f}   "
                 f"motor={network.motor_signal():.2f}   "
                 f"vel=({vx:+.1f},{vy:+.1f})")
        surf.blit(self.font_md.render(stats, True, WHITE), (10, 8))

        # Estímulos
        stim_str = "   ".join(
            f"{k[:3].upper()}:{v:.2f}" for k, v in stimuli.items()
        ) if stimuli else "—"
        surf.blit(self.font_sm.render("Estím: " + stim_str, True, GRAY), (10, 30))

        # Controles
        ctrl = "[ESPACIO] pausa   [R] reset   [N] +neurona   [P] +receptor   [+/-] velocidad   [Q] salir"
        ctrl_col = (255, 180, 50) if paused else GRAY
        surf.blit(self.font_sm.render(ctrl, True, ctrl_col), (10, 52))

        # Estado pausa / velocidad
        status = "⏸ PAUSADO" if paused else f"▶  x{speed}"
        status_col = (255, 180, 50) if paused else (80, 220, 100)
        surf.blit(self.font_md.render(status, True, status_col), (10, 70))

        self.screen.blit(surf, (0, WORLD_H))

    # ── BUCLE ─────────────────────────────────────────────────────────────────

    def handle_events(self) -> dict[str, bool]:
        ev = dict(quit=False, pause=False, reset=False,
                  add_neuron=False, add_receptor=False,
                  speed_up=False, speed_down=False)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                ev['quit'] = True
            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_q, pygame.K_ESCAPE):
                    ev['quit'] = True
                elif event.key == pygame.K_SPACE:
                    ev['pause'] = True
                elif event.key == pygame.K_r:
                    ev['reset'] = True
                elif event.key == pygame.K_n:
                    ev['add_neuron'] = True
                elif event.key == pygame.K_p:
                    ev['add_receptor'] = True
                elif event.key in (pygame.K_PLUS, pygame.K_EQUALS, pygame.K_KP_PLUS):
                    ev['speed_up'] = True
                elif event.key in (pygame.K_MINUS, pygame.K_KP_MINUS):
                    ev['speed_down'] = True
        return ev

    def flip(self, fps: int = 60):
        pygame.display.flip()
        self.clock.tick(fps)

    def quit(self):
        pygame.quit()
