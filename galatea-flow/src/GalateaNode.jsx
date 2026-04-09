import { useState } from 'react';
import { Handle, Position, NodeResizer } from '@xyflow/react';

const SIDES = [Position.Top, Position.Bottom, Position.Left, Position.Right];

function mdToHtml(text) {
  return text
    .replace(/```[\w]*\n([\s\S]*?)```/g, '<pre><code>$1</code></pre>')
    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
    .replace(/\*(.*?)\*/g, '<em>$1</em>')
    .replace(/`(.*?)`/g, '<code>$1</code>')
    .replace(/^- (.+)$/gm, '<li>$1</li>')
    .replace(/(<li>.*<\/li>)/gs, '<ul>$1</ul>')
    .replace(/\n/g, '<br>');
}

export default function GalateaNode({ data, selected }) {
  const [editing, setEditing] = useState(false);
  const [text, setText] = useState(data.text);
  const { colors } = data;

  return (
    <>
      <NodeResizer
        minWidth={160}
        minHeight={60}
        isVisible={selected}
        lineStyle={{ stroke: colors.border }}
        handleStyle={{ fill: colors.border }}
      />

      {SIDES.map((side) => (
        <Handle
          key={side}
          type="source"
          position={side}
          style={{ background: colors.border, width: 8, height: 8 }}
        />
      ))}
      {SIDES.map((side) => (
        <Handle
          key={`t-${side}`}
          type="target"
          position={side}
          style={{ background: colors.border, width: 8, height: 8 }}
        />
      ))}

      <div
        style={{
          background: colors.bg,
          border: `1.5px solid ${colors.border}`,
          borderRadius: 8,
          overflow: 'hidden',
          height: '100%',
          display: 'flex',
          flexDirection: 'column',
        }}
      >
        {/* Barra de color */}
        <div style={{ height: 4, background: colors.border, flexShrink: 0 }} />

        {/* Cuerpo */}
        {editing ? (
          <textarea
            autoFocus
            value={text}
            onChange={(e) => setText(e.target.value)}
            onBlur={() => {
              data.text = text;
              setEditing(false);
            }}
            style={{
              flex: 1,
              background: 'transparent',
              border: 'none',
              color: '#d8d8f0',
              fontSize: 12,
              lineHeight: 1.5,
              padding: '10px 14px',
              resize: 'none',
              outline: 'none',
              fontFamily: 'Segoe UI, sans-serif',
            }}
          />
        ) : (
          <div
            onDoubleClick={() => setEditing(true)}
            style={{
              flex: 1,
              padding: '10px 14px',
              fontSize: 12,
              lineHeight: 1.5,
              color: '#d8d8f0',
              overflow: 'auto',
              cursor: 'default',
            }}
            dangerouslySetInnerHTML={{ __html: mdToHtml(text) }}
          />
        )}
      </div>
    </>
  );
}
