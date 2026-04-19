import React, { useEffect, useState } from 'react';
import { motion } from 'framer-motion';

interface ScoreGaugeProps {
  score: number;
  trustLevel: string;
}

function useCountUp(target: number, duration = 1400) {
  const [val, setVal] = useState(0);
  useEffect(() => {
    const start = Date.now();
    const tick = () => {
      const elapsed = Date.now() - start;
      const p = Math.min(elapsed / duration, 1);
      const eased = 1 - Math.pow(1 - p, 3);
      setVal(Math.round(target * eased));
      if (p < 1) requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  }, [target, duration]);
  return val;
}

const ScoreGauge: React.FC<ScoreGaugeProps> = ({ score, trustLevel }) => {
  const s = Math.min(Math.max(score, 0), 100);
  const displayScore = useCountUp(s);

  const color = s >= 85 ? '#059669'
    : s >= 70 ? '#10B981'
    : s >= 50 ? '#F59E0B'
    : s >= 25 ? '#EF4444'
    : '#991B1B';

  const glowColor = s >= 70 ? 'rgba(16,185,129,0.35)'
    : s >= 50 ? 'rgba(245,158,11,0.35)'
    : 'rgba(239,68,68,0.35)';

  const badgeGradient = s >= 85
    ? 'linear-gradient(135deg,#065F46,#059669)'
    : s >= 70
    ? 'linear-gradient(135deg,#065F46,#10B981)'
    : s >= 50
    ? 'linear-gradient(135deg,#92400E,#F59E0B)'
    : s >= 25
    ? 'linear-gradient(135deg,#991B1B,#EF4444)'
    : 'linear-gradient(135deg,#450A0A,#991B1B)';

  // SVG arc math
  const W = 240, H = 140;
  const cx = W / 2, cy = H - 22, r = 95;
  const toRad = (d: number) => (d * Math.PI) / 180;

  const sx = cx + r * Math.cos(toRad(180));
  const sy = cy + r * Math.sin(toRad(180));
  const ex = cx + r * Math.cos(toRad(0));
  const ey = cy + r * Math.sin(toRad(0));

  const fillAngle = 180 + (s / 100) * 180;
  const fx = cx + r * Math.cos(toRad(fillAngle));
  const fy = cy + r * Math.sin(toRad(fillAngle));

  const bgPath  = `M ${sx} ${sy} A ${r} ${r} 0 0 1 ${ex} ${ey}`;
  const fillPath = s > 0
    ? `M ${sx} ${sy} A ${r} ${r} 0 0 1 ${s >= 100 ? ex - 0.001 : fx} ${s >= 100 ? ey : fy}`
    : null;

  return (
    <div className="flex flex-col items-center gap-3">
      <div className="relative">
        {/* Glow behind gauge */}
        {fillPath && (
          <div
            className="absolute inset-0 rounded-full pointer-events-none"
            style={{ boxShadow: `0 8px 60px ${glowColor}`, borderRadius: '50%' }}
          />
        )}
        <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`}>
          {/* Track */}
          <path d={bgPath} fill="none" stroke="rgba(255,255,255,0.08)" strokeWidth={18} strokeLinecap="round" />

          {/* Animated fill */}
          {fillPath && (
            <motion.path
              d={fillPath}
              fill="none"
              stroke={color}
              strokeWidth={18}
              strokeLinecap="round"
              initial={{ pathLength: 0 }}
              animate={{ pathLength: 1 }}
              transition={{ duration: 1.4, ease: [0.34, 1.06, 0.64, 1] }}
              style={{ filter: `drop-shadow(0 0 8px ${color}80)` }}
            />
          )}

          {/* Score number */}
          <text
            x={cx} y={cy - 22}
            textAnchor="middle"
            fontSize="42"
            fontWeight="800"
            fill={color}
            fontFamily="Inter, system-ui, sans-serif"
            style={{ filter: `drop-shadow(0 0 12px ${color}60)` }}
          >
            {displayScore}
          </text>
          <text
            x={cx} y={cy - 5}
            textAnchor="middle"
            fontSize="13"
            fill="rgba(148,163,184,0.7)"
            fontFamily="Inter, system-ui, sans-serif"
          >
            / 100
          </text>

          {/* End labels */}
          <text x={sx - 6} y={cy + 18} textAnchor="middle" fontSize="11" fill="rgba(100,116,139,0.8)">0</text>
          <text x={ex + 6} y={cy + 18} textAnchor="middle" fontSize="11" fill="rgba(100,116,139,0.8)">100</text>
        </svg>
      </div>

      {/* Risk badge */}
      <motion.span
        initial={{ opacity: 0, scale: 0.8 }}
        animate={{ opacity: 1, scale: 1 }}
        transition={{ delay: 0.6, type: 'spring', stiffness: 300 }}
        className="px-5 py-1.5 rounded-full text-xs font-bold tracking-widest text-white uppercase"
        style={{ background: badgeGradient, boxShadow: `0 4px 20px ${glowColor}` }}
      >
        {trustLevel}
      </motion.span>
    </div>
  );
};

export default ScoreGauge;
