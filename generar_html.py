"""
Convierte Galatea.canvas (Obsidian) a HTML interactivo.
Ejecutar: python generar_html.py
"""

import json
import re
import os

CANVAS_PATH = r"C:\Users\Juan\Documents\Obsidian Vault\GALATEA\Galatea v.0.1.canvas"
OUTPUT_PATH = r"E:\Ariadna\GALATEA\arquitectura_v01.html"

PADDING = 120

# Colores por código Obsidian
COLOR_MAP = {
    "1": {"bg": "#3a1a1a", "border": "#e03131", "header": "#e03131"},
    "2": {"bg": "#1a2e1a", "border": "#2f9e44", "header": "#2f9e44"},
    "3": {"bg": "#0a2030", "border": "#0c8599", "header": "#0c8599"},
    "4": {"bg": "#0a1a30", "border": "#1971c2", "header": "#1971c2"},
    "5": {"bg": "#22123a", "border": "#7048e8", "header": "#7048e8"},
    "6": {"bg": "#3a0a22", "border": "#e64980", "header": "#e64980"},
    "#e100ff": {"bg": "#2a0a38", "border": "#e100ff", "header": "#e100ff"},
    "#bb00ff": {"bg": "#220a30", "border": "#bb00ff", "header": "#bb00ff"},
    None:      {"bg": "#1a1a2e", "border": "#4a4a7a", "header": "#6a6a9a"},
}


def md_to_html(text: str) -> str:
    """Convierte markdown básico a HTML."""
    # Bloques de código
    text = re.sub(r'```(\w*)\n(.*?)```', lambda m:
        f'<pre><code>{html_escape(m.group(2))}</code></pre>',
        text, flags=re.DOTALL)
    # Negrita
    text = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', text)
    # Cursiva
    text = re.sub(r'\*(.*?)\*', r'<em>\1</em>', text)
    # Código inline
    text = re.sub(r'`(.*?)`', r'<code>\1</code>', text)
    # Listas con guión
    lines = text.split('\n')
    out, in_list = [], False
    for line in lines:
        stripped = line.strip()
        if stripped.startswith('- '):
            if not in_list:
                out.append('<ul>')
                in_list = True
            out.append(f'<li>{stripped[2:]}</li>')
        else:
            if in_list:
                out.append('</ul>')
                in_list = False
            out.append(line)
    if in_list:
        out.append('</ul>')
    text = '\n'.join(out)
    # Saltos de línea
    text = text.replace('\n', '<br>')
    return text


def html_escape(s: str) -> str:
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def connection_point(node, side):
    x, y, w, h = node['x'], node['y'], node['width'], node['height']
    if side == 'left':   return (x,         y + h / 2)
    if side == 'right':  return (x + w,     y + h / 2)
    if side == 'top':    return (x + w / 2, y)
    if side == 'bottom': return (x + w / 2, y + h)
    return (x + w / 2, y + h / 2)


def generate(canvas_path, output_path):
    with open(canvas_path, encoding='utf-8') as f:
        data = json.load(f)

    nodes = {n['id']: n for n in data.get('nodes', [])}
    edges = data.get('edges', [])

    # Calcular bounding box
    min_x = min(n['x'] for n in nodes.values())
    min_y = min(n['y'] for n in nodes.values())
    max_x = max(n['x'] + n['width']  for n in nodes.values())
    max_y = max(n['y'] + n['height'] for n in nodes.values())

    ox = -min_x + PADDING   # offset x
    oy = -min_y + PADDING   # offset y
    total_w = max_x - min_x + PADDING * 2
    total_h = max_y - min_y + PADDING * 2

    # ── Nodos HTML ────────────────────────────────────────────────────────
    node_divs = []
    for n in nodes.values():
        color_key = n.get('color')
        colors = COLOR_MAP.get(color_key, COLOR_MAP[None])
        sx = n['x'] + ox
        sy = n['y'] + oy
        w, h = n['width'], n['height']
        text_html = md_to_html(n.get('text', ''))

        node_divs.append(f"""
  <div class="node" style="
    left:{sx}px; top:{sy}px; width:{w}px; min-height:{h}px;
    background:{colors['bg']};
    border-color:{colors['border']};
  ">
    <div class="node-bar" style="background:{colors['header']};"></div>
    <div class="node-body">{text_html}</div>
  </div>""")

    # ── Aristas SVG ───────────────────────────────────────────────────────
    edge_paths = []
    for e in edges:
        fn = nodes.get(e['fromNode'])
        tn = nodes.get(e['toNode'])
        if not fn or not tn:
            continue
        x1, y1 = connection_point(fn, e.get('fromSide', 'right'))
        x2, y2 = connection_point(tn, e.get('toSide', 'left'))
        x1 += ox; y1 += oy
        x2 += ox; y2 += oy

        # Bezier suave
        dx = abs(x2 - x1) * 0.5
        cx1, cy1 = x1 + dx, y1
        cx2, cy2 = x2 - dx, y2

        from_col = COLOR_MAP.get(fn.get('color'), COLOR_MAP[None])['border']
        edge_paths.append(
            f'<path d="M{x1},{y1} C{cx1},{cy1} {cx2},{cy2} {x2},{y2}" '
            f'stroke="{from_col}" stroke-width="2" fill="none" '
            f'marker-end="url(#arrow)" opacity="0.7"/>'
        )

    nodes_html  = '\n'.join(node_divs)
    edges_html  = '\n'.join(edge_paths)

    html = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<title>Galatea — Arquitectura del Sistema</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    background: #0d0d1a;
    color: #d0d0f0;
    font-family: 'Segoe UI', sans-serif;
    overflow: hidden;
    height: 100vh;
    width: 100vw;
  }}
  #header {{
    position: fixed; top: 0; left: 0; right: 0;
    z-index: 100;
    background: rgba(10,10,30,0.92);
    border-bottom: 1px solid #3a3a6a;
    padding: 10px 20px;
    display: flex; align-items: center; gap: 20px;
  }}
  #header h1 {{ font-size: 16px; color: #a0b0ff; letter-spacing: 2px; }}
  #header span {{ font-size: 12px; color: #606080; }}
  #hint {{ font-size: 11px; color: #505070; margin-left: auto; }}
  #viewport {{
    position: fixed; top: 44px; left: 0; right: 0; bottom: 0;
    overflow: hidden; cursor: grab;
  }}
  #viewport.dragging {{ cursor: grabbing; }}
  #canvas {{
    position: absolute;
    width: {total_w}px;
    height: {total_h}px;
    transform-origin: 0 0;
  }}
  svg#edges {{
    position: absolute; top: 0; left: 0;
    width: {total_w}px; height: {total_h}px;
    pointer-events: none;
  }}
  .node {{
    position: absolute;
    border: 1.5px solid;
    border-radius: 8px;
    overflow: hidden;
    font-size: 12px;
    line-height: 1.5;
  }}
  .node-bar {{
    height: 4px;
    width: 100%;
  }}
  .node-body {{
    padding: 12px 14px;
    color: #d8d8f0;
  }}
  .node-body strong {{ color: #ffffff; }}
  .node-body code {{
    background: rgba(0,0,0,0.4);
    padding: 1px 4px;
    border-radius: 3px;
    font-family: 'Consolas', monospace;
    font-size: 11px;
    color: #a0f0a0;
  }}
  .node-body pre {{
    background: rgba(0,0,0,0.5);
    padding: 8px;
    border-radius: 4px;
    margin: 6px 0;
    overflow-x: auto;
  }}
  .node-body pre code {{
    background: none;
    padding: 0;
    font-size: 11px;
    color: #b0f0b0;
  }}
  .node-body ul {{
    padding-left: 18px;
    margin: 4px 0;
  }}
  .node-body li {{ margin: 2px 0; }}
  #zoom-controls {{
    position: fixed; bottom: 20px; right: 20px;
    z-index: 100;
    display: flex; flex-direction: column; gap: 6px;
  }}
  .zoom-btn {{
    width: 36px; height: 36px;
    background: rgba(20,20,50,0.9);
    border: 1px solid #4a4a7a;
    border-radius: 6px;
    color: #a0b0ff;
    font-size: 18px;
    cursor: pointer;
    display: flex; align-items: center; justify-content: center;
  }}
  .zoom-btn:hover {{ background: rgba(40,40,80,0.95); }}
</style>
</head>
<body>
<div id="header">
  <h1>GALATEA</h1>
  <span>Arquitectura del Sistema Cognitivo</span>
  <span id="hint">Arrastrar para navegar · Rueda para zoom · Botones ±</span>
</div>

<div id="viewport">
  <div id="canvas">
    <svg id="edges" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <marker id="arrow" markerWidth="8" markerHeight="8"
                refX="6" refY="3" orient="auto">
          <path d="M0,0 L0,6 L8,3 z" fill="#6a6aaa" opacity="0.8"/>
        </marker>
      </defs>
      {edges_html}
    </svg>
    {nodes_html}
  </div>
</div>

<div id="zoom-controls">
  <button class="zoom-btn" onclick="zoom(1.2)">+</button>
  <button class="zoom-btn" onclick="zoom(1/1.2)">−</button>
  <button class="zoom-btn" onclick="resetView()" title="Reset">⌂</button>
</div>

<script>
  const viewport = document.getElementById('viewport');
  const canvas   = document.getElementById('canvas');
  let scale = 0.35, tx = 0, ty = 0;
  let dragging = false, startX, startY, startTx, startTy;

  function applyTransform() {{
    canvas.style.transform = `translate(${{tx}}px,${{ty}}px) scale(${{scale}})`;
  }}

  function zoom(factor) {{
    const cx = viewport.clientWidth  / 2;
    const cy = viewport.clientHeight / 2;
    tx = cx - (cx - tx) * factor;
    ty = cy - (cy - ty) * factor;
    scale *= factor;
    scale = Math.max(0.1, Math.min(3, scale));
    applyTransform();
  }}

  function resetView() {{
    scale = 0.35; tx = 40; ty = 20;
    applyTransform();
  }}

  viewport.addEventListener('wheel', e => {{
    e.preventDefault();
    zoom(e.deltaY < 0 ? 1.1 : 0.9);
  }}, {{ passive: false }});

  viewport.addEventListener('mousedown', e => {{
    dragging = true;
    startX = e.clientX; startY = e.clientY;
    startTx = tx; startTy = ty;
    viewport.classList.add('dragging');
  }});
  document.addEventListener('mousemove', e => {{
    if (!dragging) return;
    tx = startTx + (e.clientX - startX);
    ty = startTy + (e.clientY - startY);
    applyTransform();
  }});
  document.addEventListener('mouseup', () => {{
    dragging = false;
    viewport.classList.remove('dragging');
  }});

  resetView();
</script>
</body>
</html>"""

    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html)
    print(f"Generado: {output_path}")


if __name__ == '__main__':
    generate(CANVAS_PATH, OUTPUT_PATH)
