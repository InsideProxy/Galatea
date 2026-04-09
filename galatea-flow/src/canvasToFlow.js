/**
 * Convierte el formato JSON de Obsidian Canvas
 * al formato de nodos y aristas de React Flow.
 */

const COLOR_MAP = {
  '1': { bg: '#3a1a1a', border: '#e03131' },
  '2': { bg: '#1a2e1a', border: '#2f9e44' },
  '3': { bg: '#0a2030', border: '#0c8599' },
  '4': { bg: '#0a1a30', border: '#1971c2' },
  '5': { bg: '#22123a', border: '#7048e8' },
  '6': { bg: '#3a0a22', border: '#e64980' },
};

function getColors(color) {
  if (!color) return { bg: '#1a1a2e', border: '#4a4a7a' };
  if (color.startsWith('#')) return { bg: '#1a0a2e', border: color };
  return COLOR_MAP[color] || { bg: '#1a1a2e', border: '#4a4a7a' };
}

export function canvasToFlow(canvasData) {
  const nodes = canvasData.nodes.map((n) => {
    const colors = getColors(n.color);
    return {
      id: n.id,
      type: 'galatea',
      position: { x: n.x, y: n.y },
      data: {
        text: n.text || '',
        width: n.width,
        height: n.height,
        colors,
      },
      style: { width: n.width, minHeight: n.height },
    };
  });

  const edges = canvasData.edges.map((e) => ({
    id: e.id,
    source: e.fromNode,
    target: e.toNode,
    sourceHandle: e.fromSide,
    targetHandle: e.toSide,
    type: 'smoothstep',
    animated: false,
    style: { stroke: '#5a5a9a', strokeWidth: 1.5 },
  }));

  return { nodes, edges };
}
