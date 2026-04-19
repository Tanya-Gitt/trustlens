import { BrowserRouter as Router, Routes, Route, useLocation } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { AnimatePresence, motion } from 'framer-motion';
import Header from './components/Layout/Header';
import Home from './pages/Home';
import Analyze from './pages/Analyze';
import Companies from './pages/Companies';
import Stats from './pages/Stats';
import './App.css';

const queryClient = new QueryClient();

const orbs = [
  { w: 700, h: 700, top: '-15%', left: '-10%',  color: 'rgba(37,99,235,0.18)',  blur: 140 },
  { w: 500, h: 500, top: '5%',   right: '-8%',  color: 'rgba(6,182,212,0.12)',  blur: 120 },
  { w: 400, h: 400, bottom:'-5%',left: '35%',   color: 'rgba(124,58,237,0.10)', blur: 130 },
];

function AnimatedRoutes() {
  const location = useLocation();
  return (
    <AnimatePresence mode="wait" initial={false}>
      <motion.div
        key={location.pathname.split('/')[1] || 'home'}
        initial={{ opacity: 0, y: 16 }}
        animate={{ opacity: 1, y: 0 }}
        exit={{ opacity: 0, y: -8 }}
        transition={{ duration: 0.32, ease: [0.25, 0.46, 0.45, 0.94] }}
      >
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/analyze" element={<Analyze />} />
          <Route path="/analyze/:domain" element={<Analyze />} />
          <Route path="/companies" element={<Companies />} />
          <Route path="/stats" element={<Stats />} />
        </Routes>
      </motion.div>
    </AnimatePresence>
  );
}

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <Router>
        <div className="min-h-screen relative">
          {/* Ambient gradient orbs */}
          <div className="fixed inset-0 pointer-events-none overflow-hidden" style={{ zIndex: 0 }}>
            {orbs.map((o, i) => (
              <div
                key={i}
                className="absolute rounded-full"
                style={{
                  width: o.w, height: o.h,
                  top: o.top, left: (o as any).left, right: (o as any).right, bottom: (o as any).bottom,
                  background: o.color,
                  filter: `blur(${o.blur}px)`,
                }}
              />
            ))}
          </div>

          <div className="relative" style={{ zIndex: 1 }}>
            <Header />
            <AnimatedRoutes />
          </div>
        </div>
      </Router>
    </QueryClientProvider>
  );
}

export default App;
