import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { motion } from 'framer-motion';
import { Shield, AlertTriangle, CheckCircle, TrendingUp, ArrowRight, Search, Zap } from 'lucide-react';
import { trustLensAPI } from '../services/api';

const ease = [0.25, 0.46, 0.45, 0.94] as const;

const fadeUp = {
  initial: { opacity: 0, y: 28 },
  animate: { opacity: 1, y: 0 },
};

const stagger = {
  animate: { transition: { staggerChildren: 0.09 } },
};

const riskColor = (risk: string) =>
  risk.includes('CRITICAL') ? { bg: 'rgba(153,27,27,0.3)', border: 'rgba(239,68,68,0.4)', text: '#FCA5A5' }
  : risk.includes('HIGH')   ? { bg: 'rgba(153,27,27,0.2)', border: 'rgba(239,68,68,0.3)', text: '#FCA5A5' }
  : risk.includes('MODERATE')? { bg: 'rgba(120,53,15,0.3)', border: 'rgba(245,158,11,0.4)', text: '#FCD34D' }
  : risk.includes('LOW')    ? { bg: 'rgba(6,78,59,0.3)',   border: 'rgba(16,185,129,0.4)', text: '#6EE7B7' }
  :                           { bg: 'rgba(6,78,59,0.4)',   border: 'rgba(5,150,105,0.5)', text: '#34D399' };

export default function Home() {
  const navigate = useNavigate();
  const [searchTerm, setSearchTerm] = useState('');

  const { data: statsData } = useQuery({
    queryKey: ['stats'],
    queryFn: () => trustLensAPI.stats().then(r => r.data),
  });

  const { data: companiesData } = useQuery({
    queryKey: ['companies'],
    queryFn: () => trustLensAPI.companies().then(r => r.data),
  });

  const go = () => {
    const t = searchTerm.trim();
    if (t) navigate(`/analyze/${encodeURIComponent(t)}`);
  };

  const totalCompanies = statsData?.data_coverage?.total_companies_with_verified_data ?? '—';
  const totalBreaches  = statsData?.data_coverage?.total_verified_breaches ?? '—';
  const totalIndustries = statsData?.data_coverage?.companies_by_industry
    ? Object.keys(statsData.data_coverage.companies_by_industry).length : '—';

  const stats = [
    { value: totalCompanies, label: 'Verified Companies', icon: Shield,       color: '#3B82F6' },
    { value: totalBreaches,  label: 'Documented Breaches', icon: AlertTriangle, color: '#EF4444' },
    { value: totalIndustries,label: 'Industries Covered',  icon: TrendingUp,   color: '#10B981' },
    { value: '0%',           label: 'Fabricated Data',     icon: CheckCircle,  color: '#A78BFA' },
  ];

  const allCompanies = companiesData?.companies || [];
  const topRisk = [...allCompanies]
    .sort((a: any, b: any) => a.historical_risk_score - b.historical_risk_score)
    .slice(0, 3);

  return (
    <div className="max-w-7xl mx-auto px-6 py-16 space-y-24">

      {/* Hero */}
      <motion.div
        className="text-center max-w-4xl mx-auto"
        variants={stagger}
        initial="initial"
        animate="animate"
      >
        <motion.div
          variants={fadeUp}
          transition={{ duration: 0.5, ease }}
          className="inline-flex items-center gap-2 px-4 py-2 rounded-full glass-md text-sm text-blue-400 font-medium mb-8"
        >
          <Zap size={14} className="text-blue-400" />
          Powered by HIBP · 974 verified breaches
        </motion.div>

        <motion.h1
          variants={fadeUp}
          transition={{ duration: 0.55, ease }}
          className="text-5xl md:text-7xl font-extrabold tracking-tight leading-[1.05] mb-6"
        >
          Know who you can{' '}
          <span className="gradient-text">trust</span>
          <br />with your data.
        </motion.h1>

        <motion.p
          variants={fadeUp}
          transition={{ duration: 0.55, ease }}
          className="text-lg md:text-xl text-slate-400 max-w-2xl mx-auto mb-12 leading-relaxed"
        >
          Real breach data. Transparent scoring. No guessing.
          Search any company to see their verified security track record.
        </motion.p>

        {/* Search */}
        <motion.div
          variants={fadeUp}
          transition={{ duration: 0.5, ease }}
          className="relative max-w-2xl mx-auto group"
        >
          <div className="glass-md rounded-2xl p-1.5 focus-within:ring-2 focus-within:ring-blue-500/40 transition-all duration-300"
               style={{ boxShadow: '0 8px 40px rgba(0,0,0,0.4)' }}>
            <div className="flex items-center gap-3 px-5 py-3">
              <Search size={20} className="text-slate-500 shrink-0" />
              <input
                type="text"
                value={searchTerm}
                onChange={e => setSearchTerm(e.target.value)}
                onKeyDown={e => e.key === 'Enter' && go()}
                placeholder="Enter a domain — facebook.com, canva.com…"
                className="flex-1 bg-transparent text-white text-lg placeholder:text-slate-500"
              />
              <motion.button
                whileHover={{ scale: 1.04 }}
                whileTap={{ scale: 0.97 }}
                onClick={go}
                className="px-6 py-2.5 rounded-xl text-sm font-semibold text-white shrink-0"
                style={{ background: 'linear-gradient(135deg,#2563EB,#06B6D4)' }}
              >
                Analyze
              </motion.button>
            </div>
          </div>
        </motion.div>
      </motion.div>

      {/* Stats */}
      <motion.div
        className="grid grid-cols-2 lg:grid-cols-4 gap-4"
        variants={stagger}
        initial="initial"
        whileInView="animate"
        viewport={{ once: true, margin: '-60px' }}
      >
        {stats.map((s, i) => (
          <motion.div
            key={i}
            variants={fadeUp}
            transition={{ duration: 0.5, ease }}
            whileHover={{ y: -4, scale: 1.02 }}
            className="glass rounded-2xl p-6"
          >
            <div className="flex items-center justify-between mb-4">
              <div
                className="p-2.5 rounded-xl"
                style={{ background: `${s.color}18`, border: `1px solid ${s.color}30` }}
              >
                <s.icon size={20} style={{ color: s.color }} />
              </div>
            </div>
            <div className="text-3xl font-bold text-white mb-1">{s.value}</div>
            <div className="text-sm text-slate-500">{s.label}</div>
          </motion.div>
        ))}
      </motion.div>

      {/* Highest risk */}
      {topRisk.length > 0 && (
        <section>
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.5, ease }}
            className="flex items-center justify-between mb-8"
          >
            <div>
              <h2 className="text-2xl font-bold text-white">Highest Risk Right Now</h2>
              <p className="text-slate-500 mt-1">Companies with the worst verified breach records</p>
            </div>
            <motion.button
              whileHover={{ x: 4 }}
              onClick={() => navigate('/companies')}
              className="flex items-center gap-1 text-sm text-blue-400 hover:text-blue-300 font-medium"
            >
              View all <ArrowRight size={15} />
            </motion.button>
          </motion.div>

          <motion.div
            className="grid md:grid-cols-3 gap-5"
            variants={stagger}
            initial="initial"
            whileInView="animate"
            viewport={{ once: true, margin: '-40px' }}
          >
            {topRisk.map((company: any, i: number) => {
              const rc = riskColor(company.risk_level);
              return (
                <motion.div
                  key={company.domain}
                  variants={fadeUp}
                  transition={{ duration: 0.5, ease }}
                  whileHover={{ y: -6, scale: 1.02 }}
                  onClick={() => navigate(`/analyze/${company.domain}`)}
                  className="glass rounded-2xl p-6 cursor-pointer group relative overflow-hidden"
                  style={{ border: `1px solid ${rc.border}` }}
                >
                  <div
                    className="absolute inset-0 opacity-0 group-hover:opacity-100 transition-opacity duration-300 pointer-events-none"
                    style={{ background: `radial-gradient(circle at 50% 0%, ${rc.bg}, transparent 70%)` }}
                  />
                  <div className="relative z-10">
                    <div className="flex items-start justify-between mb-5">
                      <div>
                        <h3 className="font-bold text-lg text-white">{company.company_name}</h3>
                        <p className="text-xs text-slate-500 mt-0.5">{company.domain}</p>
                      </div>
                      <span
                        className="text-xs font-bold px-3 py-1 rounded-full shrink-0"
                        style={{ background: rc.bg, color: rc.text, border: `1px solid ${rc.border}` }}
                      >
                        {company.risk_level}
                      </span>
                    </div>
                    <div className="flex items-baseline gap-1.5 mb-2">
                      <span className="text-4xl font-extrabold" style={{ color: rc.text }}>
                        {company.historical_risk_score}
                      </span>
                      <span className="text-slate-500 text-sm">/ 100</span>
                    </div>
                    <div className="w-full h-1.5 rounded-full mb-5" style={{ background: 'rgba(255,255,255,0.06)' }}>
                      <motion.div
                        className="h-full rounded-full"
                        style={{ background: rc.text }}
                        initial={{ width: 0 }}
                        whileInView={{ width: `${company.historical_risk_score}%` }}
                        viewport={{ once: true }}
                        transition={{ duration: 1, delay: i * 0.1, ease: 'easeOut' }}
                      />
                    </div>
                    <div className="flex justify-between text-xs text-slate-400">
                      <span>{company.breach_count} breach{company.breach_count !== 1 ? 'es' : ''}</span>
                      <span className="flex items-center gap-1 text-blue-400 font-medium">
                        Analyze <ArrowRight size={12} />
                      </span>
                    </div>
                  </div>
                </motion.div>
              );
            })}
          </motion.div>
        </section>
      )}

      {/* How it works */}
      <motion.section
        initial={{ opacity: 0, y: 24 }}
        whileInView={{ opacity: 1, y: 0 }}
        viewport={{ once: true }}
        transition={{ duration: 0.6, ease }}
      >
        <h2 className="text-2xl font-bold text-white text-center mb-12">How TrustLens Works</h2>
        <div className="grid md:grid-cols-3 gap-6">
          {[
            {
              icon: Shield, color: '#3B82F6',
              title: 'Verified Data Only',
              desc: 'Every breach sourced from FTC, court records, HIBP, and public company disclosures. Zero fabrications.',
            },
            {
              icon: CheckCircle, color: '#10B981',
              title: 'Transparent Scoring',
              desc: 'Every deduction is cited and explained. 8-factor model: severity, recency, scale, encryption, fines, ransomware, delay.',
            },
            {
              icon: AlertTriangle, color: '#A78BFA',
              title: 'Honest Uncertainty',
              desc: 'If we have no data, confidence is flagged LOW. Unknown ≠ safe. We never guess.',
            },
          ].map((item, i) => (
            <motion.div
              key={i}
              whileHover={{ y: -4 }}
              className="glass rounded-2xl p-8 text-center group"
            >
              <div
                className="inline-flex p-4 rounded-2xl mb-5 group-hover:scale-110 transition-transform duration-300"
                style={{ background: `${item.color}18`, border: `1px solid ${item.color}30` }}
              >
                <item.icon size={26} style={{ color: item.color }} />
              </div>
              <h3 className="font-semibold text-white text-lg mb-3">{item.title}</h3>
              <p className="text-slate-400 text-sm leading-relaxed">{item.desc}</p>
            </motion.div>
          ))}
        </div>
      </motion.section>
    </div>
  );
}
