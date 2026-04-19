import React from 'react';
import { motion } from 'framer-motion';
import { Shield, Key, Bell, AlertCircle, CheckCircle, Lock } from 'lucide-react';

const ICONS = [Shield, Lock, Key, Bell, AlertCircle, CheckCircle];

export default function Recommendations({ advice }: { advice: string[] }) {
  const tips = advice?.length ? advice : [
    'Use unique 16+ character passwords',
    'Enable hardware key or app-based MFA',
    'Monitor accounts for suspicious activity',
    'Use a reputable password manager',
    'Check haveibeenpwned.com for your email',
  ];

  return (
    <div className="glass rounded-2xl p-6 space-y-3">
      <div className="flex items-center gap-2 mb-5">
        <div className="p-2 rounded-xl" style={{ background: 'rgba(59,130,246,0.15)', border: '1px solid rgba(59,130,246,0.25)' }}>
          <Shield size={16} className="text-blue-400" />
        </div>
        <h3 className="font-semibold text-white text-sm">Security Advice</h3>
      </div>

      {tips.map((tip, i) => {
        const Icon = ICONS[i % ICONS.length];
        return (
          <motion.div
            key={i}
            initial={{ opacity: 0, x: 16 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: 0.3 + i * 0.07, duration: 0.4, ease: [0.25, 0.46, 0.45, 0.94] }}
            className="flex items-start gap-3 p-3 rounded-xl hover:bg-white/[0.04] transition-colors duration-200"
          >
            <div
              className="p-1.5 rounded-lg shrink-0 mt-0.5"
              style={{ background: 'rgba(59,130,246,0.12)', border: '1px solid rgba(59,130,246,0.2)' }}
            >
              <Icon size={13} className="text-blue-400" />
            </div>
            <p className="text-slate-400 text-xs leading-relaxed">{tip}</p>
          </motion.div>
        );
      })}
    </div>
  );
}
