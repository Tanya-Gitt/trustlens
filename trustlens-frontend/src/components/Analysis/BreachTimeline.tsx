import React from 'react';
import { motion } from 'framer-motion';
import { Calendar, ExternalLink, ShieldAlert, Shield } from 'lucide-react';

interface Breach {
  reason: string;
  year?: number;
  points: number;
  details: string[];
  source: string;
  citation?: string;
  verified: boolean;
}

const severityColor = (pts: number) =>
  pts <= -30 ? { bar: '#991B1B', bg: 'rgba(153,27,27,0.15)', border: 'rgba(239,68,68,0.25)', text: '#FCA5A5' }
  : pts <= -15 ? { bar: '#EF4444', bg: 'rgba(239,68,68,0.10)', border: 'rgba(239,68,68,0.2)', text: '#FCA5A5' }
  : pts <= -8  ? { bar: '#F59E0B', bg: 'rgba(245,158,11,0.10)', border: 'rgba(245,158,11,0.25)', text: '#FCD34D' }
  :              { bar: '#3B82F6', bg: 'rgba(59,130,246,0.08)', border: 'rgba(59,130,246,0.2)', text: '#93C5FD' };

export default function BreachTimeline({ breaches }: { breaches: Breach[] }) {
  if (!breaches.length) {
    return (
      <div className="glass rounded-2xl p-12 text-center">
        <Shield size={40} className="mx-auto text-slate-600 mb-4" />
        <h3 className="text-slate-400 font-medium mb-1">No Verified Breaches Found</h3>
        <p className="text-slate-600 text-sm">This domain has no publicly reported incidents in our database.</p>
      </div>
    );
  }

  const sorted = [...breaches].sort((a, b) => (b.year || 0) - (a.year || 0));

  return (
    <div className="space-y-4">
      {sorted.map((breach, i) => {
        const sc = severityColor(breach.points);
        return (
          <motion.div
            key={i}
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: i * 0.08, duration: 0.45, ease: [0.25, 0.46, 0.45, 0.94] }}
            className="rounded-2xl p-5 relative overflow-hidden"
            style={{ background: sc.bg, border: `1px solid ${sc.border}` }}
          >
            {/* Left accent bar */}
            <div
              className="absolute left-0 top-4 bottom-4 w-1 rounded-full"
              style={{ background: sc.bar }}
            />

            <div className="pl-4">
              {/* Header */}
              <div className="flex items-start justify-between gap-4 mb-3">
                <div className="flex items-center gap-2 flex-1 min-w-0">
                  {breach.verified
                    ? <ShieldAlert size={15} style={{ color: sc.bar, flexShrink: 0 }} />
                    : <Shield size={15} className="text-slate-500 shrink-0" />
                  }
                  <h4 className="font-semibold text-white text-sm leading-tight">{breach.reason}</h4>
                </div>
                <div className="flex items-center gap-3 shrink-0">
                  {breach.year && (
                    <div className="flex items-center gap-1 text-xs text-slate-500">
                      <Calendar size={12} />
                      {breach.year}
                    </div>
                  )}
                  <span
                    className="text-xs font-bold px-2.5 py-1 rounded-full"
                    style={{ background: `${sc.bar}30`, color: sc.text }}
                  >
                    {breach.points} pts
                  </span>
                </div>
              </div>

              {/* Details */}
              {breach.details.length > 0 && (
                <ul className="space-y-1 mb-3">
                  {breach.details.map((d, j) => (
                    <li key={j} className="text-xs text-slate-400 flex items-start gap-2">
                      <span className="shrink-0 mt-1 w-1 h-1 rounded-full bg-slate-600 inline-block" />
                      {d}
                    </li>
                  ))}
                </ul>
              )}

              {/* Footer */}
              <div className="flex items-center gap-4 flex-wrap pt-2 border-t border-white/[0.05]">
                <span className="text-xs text-slate-600">{breach.source}</span>
                {breach.citation && (
                  <a
                    href={breach.citation}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="inline-flex items-center gap-1 text-xs text-blue-400 hover:text-blue-300 transition-colors"
                  >
                    <ExternalLink size={11} /> View source
                  </a>
                )}
                <a
                  href={`https://www.google.com/search?q=${encodeURIComponent(breach.reason + ' data breach')}&tbm=nws`}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="inline-flex items-center gap-1 text-xs text-slate-500 hover:text-slate-300 transition-colors"
                >
                  <ExternalLink size={11} /> Search news
                </a>
              </div>
            </div>
          </motion.div>
        );
      })}
    </div>
  );
}
