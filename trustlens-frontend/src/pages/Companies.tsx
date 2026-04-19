import React, { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { motion } from 'framer-motion';
import { Search, Building2, AlertTriangle, ArrowRight, ChevronUp, ChevronDown } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import { trustLensAPI } from '../services/api';

const ease = [0.25, 0.46, 0.45, 0.94] as const;

const rc = (risk: string) =>
  risk.includes('CRITICAL') ? { bg: 'rgba(153,27,27,0.25)', border: 'rgba(239,68,68,0.35)', text: '#FCA5A5', dot: '#EF4444' }
  : risk.includes('HIGH')   ? { bg: 'rgba(239,68,68,0.12)', border: 'rgba(239,68,68,0.25)', text: '#FCA5A5', dot: '#EF4444' }
  : risk.includes('MODERATE')? { bg: 'rgba(245,158,11,0.10)', border: 'rgba(245,158,11,0.28)', text: '#FCD34D', dot: '#F59E0B' }
  : risk.includes('LOW')    ? { bg: 'rgba(16,185,129,0.08)', border: 'rgba(16,185,129,0.25)', text: '#6EE7B7', dot: '#10B981' }
  :                           { bg: 'rgba(5,150,105,0.10)',  border: 'rgba(5,150,105,0.28)',  text: '#34D399', dot: '#059669' };

export default function Companies() {
  const [search, setSearch] = useState('');
  const [sort, setSort] = useState<'asc' | 'desc'>('asc');
  const navigate = useNavigate();

  const { data: companiesData, isLoading } = useQuery({
    queryKey: ['companies'],
    queryFn: () => trustLensAPI.companies().then(r => r.data),
  });

  const companies = companiesData?.companies || [];
  const filtered = companies
    .filter((c: any) =>
      c.company_name.toLowerCase().includes(search.toLowerCase()) ||
      c.domain.toLowerCase().includes(search.toLowerCase())
    )
    .sort((a: any, b: any) =>
      sort === 'asc'
        ? a.historical_risk_score - b.historical_risk_score
        : b.historical_risk_score - a.historical_risk_score
    );

  return (
    <div className="max-w-7xl mx-auto px-6 py-12">
      {/* Header */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, ease }}
        className="mb-10"
      >
        <h1 className="text-3xl font-extrabold text-white mb-2">Company Database</h1>
        <p className="text-slate-500">
          {companies.length} companies with verified breach data.
        </p>
      </motion.div>

      {/* Controls */}
      <motion.div
        initial={{ opacity: 0, y: 16 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.45, ease, delay: 0.06 }}
        className="flex flex-col sm:flex-row gap-4 mb-8"
      >
        <div className="relative flex-1">
          <Search size={16} className="absolute left-4 top-1/2 -translate-y-1/2 text-slate-500" />
          <input
            type="text"
            value={search}
            onChange={e => setSearch(e.target.value)}
            placeholder="Search companies or domains…"
            className="w-full glass rounded-xl py-3 pl-10 pr-4 text-sm text-white"
          />
        </div>
        <button
          onClick={() => setSort(s => s === 'asc' ? 'desc' : 'asc')}
          className="flex items-center gap-2 glass rounded-xl px-5 py-3 text-sm text-slate-300 hover:text-white transition-colors shrink-0"
        >
          {sort === 'asc' ? <ChevronUp size={15}/> : <ChevronDown size={15}/>}
          Score: {sort === 'asc' ? 'Lowest first' : 'Highest first'}
        </button>
      </motion.div>

      {/* Grid */}
      {isLoading ? (
        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-5">
          {Array.from({ length: 9 }).map((_, i) => (
            <div key={i} className="glass rounded-2xl h-44 animate-pulse" />
          ))}
        </div>
      ) : (
        <motion.div
          className="grid md:grid-cols-2 lg:grid-cols-3 gap-5"
          initial="hidden"
          animate="show"
          variants={{ show: { transition: { staggerChildren: 0.05 } } }}
        >
          {filtered.map((company: any) => {
            const c = rc(company.risk_level);
            return (
              <motion.div
                key={company.domain}
                variants={{
                  hidden: { opacity: 0, y: 24 },
                  show:   { opacity: 1, y: 0, transition: { duration: 0.45, ease } },
                }}
                whileHover={{ y: -5, scale: 1.02 }}
                onClick={() => navigate(`/analyze/${company.domain}`)}
                className="rounded-2xl p-6 cursor-pointer group relative overflow-hidden"
                style={{ background: c.bg, border: `1px solid ${c.border}` }}
              >
                <div className="relative z-10">
                  <div className="flex items-start justify-between mb-4">
                    <div className="flex items-center gap-3">
                      <div
                        className="w-9 h-9 rounded-xl flex items-center justify-center shrink-0"
                        style={{ background: 'rgba(255,255,255,0.06)' }}
                      >
                        <Building2 size={17} className="text-slate-400" />
                      </div>
                      <div className="min-w-0">
                        <h3 className="font-bold text-white text-sm leading-tight truncate">{company.company_name}</h3>
                        <p className="text-xs text-slate-500 truncate">{company.domain}</p>
                      </div>
                    </div>
                    <span
                      className="text-xs font-bold px-2.5 py-1 rounded-full shrink-0 ml-2"
                      style={{ background: `${c.dot}25`, color: c.text }}
                    >
                      {company.risk_level}
                    </span>
                  </div>

                  <div className="flex items-baseline gap-1.5 mb-3">
                    <span className="text-3xl font-extrabold" style={{ color: c.text }}>
                      {company.historical_risk_score}
                    </span>
                    <span className="text-slate-500 text-sm">/ 100</span>
                  </div>

                  <div className="w-full h-1 rounded-full mb-4" style={{ background: 'rgba(255,255,255,0.06)' }}>
                    <div
                      className="h-full rounded-full transition-all duration-700"
                      style={{ width: `${company.historical_risk_score}%`, background: c.dot }}
                    />
                  </div>

                  <div className="flex items-center justify-between text-xs text-slate-500">
                    <div className="flex items-center gap-3">
                      <span className="flex items-center gap-1">
                        <AlertTriangle size={11} /> {company.breach_count} breach{company.breach_count !== 1 ? 'es' : ''}
                      </span>
                      {company.industry && <span className="text-slate-600 truncate max-w-24">{company.industry}</span>}
                    </div>
                    <span className="flex items-center gap-1 text-blue-400 group-hover:gap-2 transition-all font-medium">
                      Analyze <ArrowRight size={12} />
                    </span>
                  </div>
                </div>
              </motion.div>
            );
          })}
        </motion.div>
      )}

      {!isLoading && filtered.length === 0 && (
        <div className="text-center py-20">
          <Building2 size={40} className="mx-auto text-slate-700 mb-4" />
          <p className="text-slate-500">No companies match "<span className="text-white">{search}</span>"</p>
        </div>
      )}
    </div>
  );
}
