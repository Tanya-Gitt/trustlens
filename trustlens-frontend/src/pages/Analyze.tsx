import React, { useState } from 'react';
import { useSearchParams, useNavigate, useParams } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { motion } from 'framer-motion';
import { ArrowLeft, Search, AlertTriangle, Globe, ShieldCheck, ShieldAlert } from 'lucide-react';
import ScoreGauge from '../components/Analysis/ScoreGauge';
import BreachTimeline from '../components/Analysis/BreachTimeline';
import Recommendations from '../components/Analysis/Recommendations';
import { trustLensAPI } from '../services/api';

const ease = [0.25, 0.46, 0.45, 0.94] as const;

const fadeUp = (delay = 0) => ({
  initial: { opacity: 0, y: 24 },
  animate: { opacity: 1, y: 0 },
  transition: { duration: 0.5, ease, delay },
});

const sourceLabel: Record<string, { label: string; color: string }> = {
  verified_database: { label: '✦ Curated Database',       color: '#10B981' },
  hibp_public:       { label: '⬡ HIBP Verified',          color: '#3B82F6' },
  hibp_api:          { label: '⬡ HIBP API',               color: '#3B82F6' },
  web_search:        { label: '⚠ Live Web Search',        color: '#F59E0B' },
  none:              { label: '○ No Data Found',           color: '#64748B' },
};

export default function Analyze() {
  const [searchParams] = useSearchParams();
  const { domain: domainParam } = useParams<{ domain?: string }>();
  const navigate = useNavigate();
  const domain = domainParam || searchParams.get('domain') || '';
  const [input, setInput] = useState(domain);

  const { data: analysis, isLoading, error } = useQuery({
    queryKey: ['analyze', domain],
    queryFn: () => trustLensAPI.analyze(domain).then(r => r.data),
    enabled: !!domain,
  });

  const go = () => {
    const t = input.trim();
    if (t) navigate(`/analyze/${encodeURIComponent(t)}`);
  };

  /* ── Empty state ── */
  if (!domain) return (
    <div className="max-w-2xl mx-auto px-6 py-24 text-center">
      <motion.div {...fadeUp()}>
        <Globe size={48} className="mx-auto text-slate-600 mb-6" />
        <h1 className="text-3xl font-bold text-white mb-4">Analyze a Domain</h1>
        <p className="text-slate-500 mb-10">Enter any domain to see its verified security history and risk score.</p>
        <div className="glass-md rounded-2xl p-1.5">
          <div className="flex items-center gap-3 px-5 py-3">
            <Search size={18} className="text-slate-500" />
            <input
              type="text" value={input}
              onChange={e => setInput(e.target.value)}
              onKeyDown={e => e.key === 'Enter' && go()}
              placeholder="facebook.com, canva.com…"
              className="flex-1 bg-transparent text-white text-base"
            />
            <button
              onClick={go}
              className="px-5 py-2 rounded-xl text-sm font-semibold text-white"
              style={{ background: 'linear-gradient(135deg,#2563EB,#06B6D4)' }}
            >Analyze</button>
          </div>
        </div>
      </motion.div>
    </div>
  );

  /* ── Loading ── */
  if (isLoading) return (
    <div className="min-h-[60vh] flex flex-col items-center justify-center gap-6">
      <div className="relative w-16 h-16">
        <motion.div
          className="absolute inset-0 rounded-full border-2 border-blue-500/30"
          animate={{ scale: [1, 1.4, 1], opacity: [0.6, 0, 0.6] }}
          transition={{ duration: 1.6, repeat: Infinity, ease: 'easeInOut' }}
        />
        <div className="absolute inset-2 rounded-full border-2 border-t-blue-500 border-blue-500/20 animate-spin" />
      </div>
      <p className="text-slate-400">Analyzing <span className="text-white font-medium">{domain}</span>…</p>
    </div>
  );

  /* ── Error ── */
  if (error) return (
    <div className="max-w-xl mx-auto px-6 py-24 text-center">
      <AlertTriangle size={48} className="mx-auto text-red-400 mb-6" />
      <h1 className="text-2xl font-bold text-white mb-3">Analysis Failed</h1>
      <p className="text-slate-400 mb-8">Could not analyze <span className="text-white">{domain}</span>. Please check the domain and try again.</p>
      <button onClick={() => navigate('/')} className="inline-flex items-center gap-2 text-blue-400 hover:text-blue-300">
        <ArrowLeft size={16} /> Back home
      </button>
    </div>
  );

  if (!analysis) return null;

  const src = sourceLabel[analysis.data_source] || sourceLabel.none;
  const isWebSearch = analysis.data_source === 'web_search';

  return (
    <div className="max-w-7xl mx-auto px-6 py-10 space-y-8">

      {/* Back */}
      <motion.button
        {...fadeUp()}
        onClick={() => navigate(-1)}
        className="inline-flex items-center gap-2 text-slate-500 hover:text-slate-300 text-sm transition-colors"
      >
        <ArrowLeft size={16} /> Back
      </motion.button>

      {/* Hero card */}
      <motion.div
        {...fadeUp(0.05)}
        className="glass rounded-3xl p-8 md:p-10"
        style={{ border: '1px solid rgba(255,255,255,0.08)' }}
      >
        <div className="flex flex-col lg:flex-row lg:items-start gap-10">
          {/* Left: info */}
          <div className="flex-1 min-w-0">
            <div className="flex items-center gap-3 mb-3">
              <div
                className="text-xs font-semibold px-3 py-1 rounded-full"
                style={{ background: `${src.color}18`, color: src.color, border: `1px solid ${src.color}30` }}
              >
                {src.label}
              </div>
              {analysis.has_verified_data
                ? <div className="flex items-center gap-1 text-xs text-emerald-400"><ShieldCheck size={13}/> Verified</div>
                : <div className="flex items-center gap-1 text-xs text-amber-400"><ShieldAlert size={13}/> Unverified</div>
              }
            </div>

            <h1 className="text-3xl md:text-4xl font-extrabold text-white mb-1 tracking-tight">
              {analysis.company_name || domain}
            </h1>
            <p className="text-slate-500 text-sm mb-6">{domain}{analysis.industry ? ` · ${analysis.industry}` : ''}</p>

            <p className="text-slate-300 leading-relaxed text-sm max-w-lg mb-6">{analysis.summary}</p>

            {isWebSearch && (
              <div className="flex items-start gap-3 p-4 rounded-xl mb-4"
                   style={{ background: 'rgba(245,158,11,0.08)', border: '1px solid rgba(245,158,11,0.2)' }}>
                <AlertTriangle size={16} className="text-amber-400 shrink-0 mt-0.5" />
                <p className="text-amber-200 text-xs leading-relaxed">{analysis.important_note}</p>
              </div>
            )}

            {analysis.additional_notes && (
              <div className="p-4 rounded-xl"
                   style={{ background: 'rgba(59,130,246,0.06)', border: '1px solid rgba(59,130,246,0.15)' }}>
                <p className="text-blue-300 text-xs leading-relaxed">{analysis.additional_notes}</p>
              </div>
            )}
          </div>

          {/* Right: gauge */}
          <div className="flex justify-center lg:justify-end">
            <ScoreGauge score={analysis.trust_score} trustLevel={analysis.trust_level} />
          </div>
        </div>

        {/* Meta row */}
        <div className="flex flex-wrap gap-6 mt-8 pt-6 border-t border-white/[0.06] text-xs text-slate-500">
          <span>
            Confidence: <span className={`font-semibold ${analysis.confidence === 'HIGH' ? 'text-emerald-400' : analysis.confidence === 'MEDIUM' ? 'text-amber-400' : 'text-orange-400'}`}>
              {analysis.confidence}
            </span>
          </span>
          <span>Model: <span className="text-slate-400">{analysis.scoring_model}</span></span>
          <span>Score: <span className="text-slate-400">100 − {analysis.total_deductions} deductions = {analysis.trust_score}</span></span>
        </div>
      </motion.div>

      {/* Exposed data */}
      {analysis.data_exposed?.length > 0 && (
        <motion.div {...fadeUp(0.12)} className="glass rounded-2xl p-6">
          <h2 className="text-sm font-semibold text-slate-400 uppercase tracking-wider mb-4">Data Exposed in Breaches</h2>
          <div className="flex flex-wrap gap-2">
            {analysis.data_exposed.map((item: string, i: number) => (
              <motion.span
                key={i}
                initial={{ opacity: 0, scale: 0.85 }}
                animate={{ opacity: 1, scale: 1 }}
                transition={{ delay: 0.15 + i * 0.04 }}
                className="px-3 py-1.5 rounded-lg text-xs font-medium text-slate-300"
                style={{ background: 'rgba(255,255,255,0.06)', border: '1px solid rgba(255,255,255,0.09)' }}
              >
                {item.replace(/_/g, ' ')}
              </motion.span>
            ))}
          </div>
        </motion.div>
      )}

      {/* Timeline + Recommendations */}
      <div className="grid lg:grid-cols-3 gap-6">
        <motion.div {...fadeUp(0.16)} className="lg:col-span-2">
          <h2 className="text-sm font-semibold text-slate-400 uppercase tracking-wider mb-4">Breach History</h2>
          <BreachTimeline breaches={analysis.deduction_breakdown || []} />
        </motion.div>
        <motion.div {...fadeUp(0.22)}>
          <h2 className="text-sm font-semibold text-slate-400 uppercase tracking-wider mb-4">What To Do</h2>
          <Recommendations advice={analysis.advice || []} />
        </motion.div>
      </div>
    </div>
  );
}
