import { useState, useCallback, useRef } from 'react';
import {
  ReactFlow,
  Background,
  Controls,
  MiniMap,
  addEdge,
  useNodesState,
  useEdgesState,
  Panel,
} from '@xyflow/react';
import '@xyflow/react/dist/style.css';

import GalateaNode from './GalateaNode';
import { canvasToFlow } from './canvasToFlow';
import dataV02 from './galatea_v02.json';
import dataV01 from './galatea_v01.json';

const nodeTypes = { galatea: GalateaNode };

const VERSIONS = {
  'v0.2 (actual)': dataV02,
  'v0.1': dataV01,
};

const COLOR_OPTIONS = [
  { label: 'Default', color: null },
  { label: 'Rojo',    color: '1' },
  { label: 'Verde',   color: '2' },
  { label: 'Cian',    color: '3' },
  { label: 'Azul',    color: '4' },
  { label: 'Violeta', color: '5' },
  { label: 'Rosa',    color: '6' },
];

function loadVersion(key) {
  return canvasToFlow(VERSIONS[key]);
}

export default function App() {
  const [version, setVersion] = useState('v0.2 (actual)');
  const initial = loadVersion('v0.2 (actual)');
  const [nodes, setNodes, onNodesChange] = useNodesState(initial.nodes);
  const [edges, setEdges, onEdgesChange] = useEdgesState(initial.edges);
  const idRef = useRef(1000);

  function handleVersion(v) {
    setVersion(v);
    const { nodes: n, edges: e } = loadVersion(v);
    setNodes(n);
    setEdges(e);
  }

  const onConnect = useCallback(
    (params) =>
      setEdges((eds) =>
        addEdge({ ...params, type: 'smoothstep', style: { stroke: '#5a5a9a', strokeWidth: 1.5 } }, eds)
      ),
    [setEdges]
  );

  function addNode(colorCode) {
    const id = `new_${idRef.current++}`;
    const { nodes: dummy } = canvasToFlow({
      nodes: [{ id, x: 0, y: 0, width: 300, height: 150, color: colorCode, text: '' }],
      edges: [],
    });
    const colors = dummy[0].data.colors;
    setNodes((ns) => [
      ...ns,
      {
        id,
        type: 'galatea',
        position: { x: Math.random() * 400 + 200, y: Math.random() * 300 + 200 },
        data: { text: 'Nuevo nodo\n\nDoble clic para editar.', width: 300, height: 150, colors },
        style: { width: 300, minHeight: 150 },
      },
    ]);
  }

  function exportJSON() {
    const canvasNodes = nodes.map((n) => ({
      id: n.id,
      type: 'text',
      x: Math.round(n.position.x),
      y: Math.round(n.position.y),
      width: n.style?.width || 300,
      height: n.style?.minHeight || 150,
      text: n.data.text,
    }));
    const canvasEdges = edges.map((e) => ({
      id: e.id,
      fromNode: e.source,
      toNode: e.target,
      fromSide: e.sourceHandle || 'right',
      toSide: e.targetHandle || 'left',
    }));
    const blob = new Blob(
      [JSON.stringify({ nodes: canvasNodes, edges: canvasEdges }, null, 2)],
      { type: 'application/json' }
    );
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = `galatea_${version.replace(/[^a-z0-9]/gi, '_')}.canvas`;
    a.click();
  }

  return (
    <div style={{ width: '100vw', height: '100vh', background: '#0d0d1a' }}>
      <ReactFlow
        nodes={nodes}
        edges={edges}
        onNodesChange={onNodesChange}
        onEdgesChange={onEdgesChange}
        onConnect={onConnect}
        nodeTypes={nodeTypes}
        fitView
      >
        <Background color="#2a2a4a" gap={24} />
        <Controls style={{ background: '#1a1a2e', border: '1px solid #3a3a6a' }} />
        <MiniMap
          style={{ background: '#0d0d1a', border: '1px solid #3a3a6a' }}
          nodeColor={(n) => n.data?.colors?.border || '#4a4a7a'}
        />

        <Panel position="top-left">
          <div style={panelStyle}>
            <span style={{ color: '#a0b0ff', fontWeight: 'bold', fontSize: 14, letterSpacing: 2 }}>
              GALATEA
            </span>

            <div>
              <label style={labelStyle}>Versión</label>
              <select value={version} onChange={(e) => handleVersion(e.target.value)} style={selectStyle}>
                {Object.keys(VERSIONS).map((v) => (
                  <option key={v} value={v}>{v}</option>
                ))}
              </select>
            </div>

            <div>
              <label style={labelStyle}>Añadir nodo</label>
              <div style={{ display: 'flex', flexWrap: 'wrap', gap: 4, marginTop: 4 }}>
                {COLOR_OPTIONS.map(({ label, color }) => (
                  <button key={label} onClick={() => addNode(color)} style={btnStyle(color)}>
                    {label}
                  </button>
                ))}
              </div>
            </div>

            <button onClick={exportJSON} style={exportStyle}>
              ↓ Exportar .canvas
            </button>

            <span style={{ color: '#404060', fontSize: 10 }}>
              Doble clic → editar · Arrastrar borde → conectar
            </span>
          </div>
        </Panel>
      </ReactFlow>
    </div>
  );
}

const panelStyle = {
  background: 'rgba(10,10,30,0.93)',
  border: '1px solid #3a3a6a',
  borderRadius: 8,
  padding: '12px 16px',
  display: 'flex',
  flexDirection: 'column',
  gap: 10,
  minWidth: 220,
};

const labelStyle = { color: '#606080', fontSize: 11 };

const selectStyle = {
  width: '100%',
  marginTop: 4,
  background: '#1a1a2e',
  border: '1px solid #3a3a6a',
  color: '#d0d0f0',
  borderRadius: 5,
  padding: '4px 8px',
  fontSize: 12,
};

const exportStyle = {
  background: '#1a2e3a',
  border: '1px solid #0c8599',
  color: '#0c8599',
  borderRadius: 5,
  padding: '6px 10px',
  cursor: 'pointer',
  fontSize: 12,
};

const BORDER_COLORS = { '1': '#e03131', '2': '#2f9e44', '3': '#0c8599', '4': '#1971c2', '5': '#7048e8', '6': '#e64980' };

function btnStyle(color) {
  const border = color ? BORDER_COLORS[color] || color : '#4a4a7a';
  return {
    background: 'transparent',
    border: `1px solid ${border}`,
    color: border,
    borderRadius: 4,
    padding: '3px 7px',
    cursor: 'pointer',
    fontSize: 11,
  };
}
