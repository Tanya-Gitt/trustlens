import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import { motion } from 'framer-motion';
import { Shield, Search, BarChart3, Building2 } from 'lucide-react';

const navItems = [
  { path: '/',          label: 'Home',      icon: Shield    },
  { path: '/analyze',   label: 'Analyze',   icon: Search    },
  { path: '/companies', label: 'Companies', icon: Building2 },
  { path: '/stats',     label: 'Stats',     icon: BarChart3 },
];

const Header: React.FC = () => {
  const location = useLocation();

  return (
    <header className="sticky top-0 z-50 glass border-b border-white/[0.06]">
      <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
        {/* Logo */}
        <Link to="/" className="flex items-center gap-3 group">
          <motion.div
            whileHover={{ scale: 1.08, rotate: 5 }}
            transition={{ type: 'spring', stiffness: 400 }}
            className="p-2 rounded-xl"
            style={{ background: 'linear-gradient(135deg,#2563EB,#06B6D4)' }}
          >
            <Shield size={20} className="text-white" />
          </motion.div>
          <div>
            <span className="text-lg font-bold tracking-tight text-white">TrustLens</span>
            <p className="text-xs text-slate-500 leading-none mt-0.5">Security Analytics</p>
          </div>
        </Link>

        {/* Nav */}
        <nav className="flex items-center gap-1">
          {navItems.map(({ path, label, icon: Icon }) => {
            const active = location.pathname === path ||
              (path === '/analyze' && location.pathname.startsWith('/analyze'));
            return (
              <Link key={path} to={path}>
                <motion.div
                  whileHover={{ scale: 1.04 }}
                  whileTap={{ scale: 0.97 }}
                  className={`relative flex items-center gap-2 px-4 py-2 rounded-xl text-sm font-medium transition-colors
                    ${active ? 'text-white' : 'text-slate-400 hover:text-slate-200'}`}
                >
                  {active && (
                    <motion.div
                      layoutId="nav-pill"
                      className="absolute inset-0 rounded-xl"
                      style={{ background: 'rgba(59,130,246,0.18)', border: '1px solid rgba(59,130,246,0.3)' }}
                      transition={{ type: 'spring', stiffness: 380, damping: 30 }}
                    />
                  )}
                  <Icon size={16} className="relative z-10" />
                  <span className="relative z-10 hidden sm:inline">{label}</span>
                </motion.div>
              </Link>
            );
          })}
        </nav>
      </div>
    </header>
  );
};

export default Header;
