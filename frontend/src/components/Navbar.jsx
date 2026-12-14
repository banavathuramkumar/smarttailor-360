import React, { useEffect, useState } from 'react';
import { LayoutDashboard, Menu, X } from 'lucide-react';
import { AnimatePresence, motion } from 'framer-motion';

const NAV_LINKS = [
  { id: 'features', label: 'Features' },
  { id: 'how-it-works', label: 'How It Works' },
  { id: 'categories', label: 'Garments' },
];

export default function Navbar({ currentView, onNavigate }) {
  const [mobileOpen, setMobileOpen] = useState(false);
  const [hoveredNav, setHoveredNav] = useState(null);
  const [scrolled, setScrolled] = useState(false);

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 18);
    onScroll();
    window.addEventListener('scroll', onScroll, { passive: true });
    return () => window.removeEventListener('scroll', onScroll);
  }, []);

  const scrollToSection = (sectionId) => {
    setMobileOpen(false);
    if (currentView !== 'landing') {
      onNavigate('landing');
      setTimeout(() => {
        document.getElementById(sectionId)?.scrollIntoView({ behavior: 'smooth', block: 'start' });
      }, 90);
    } else {
      document.getElementById(sectionId)?.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  };

  return (
    <motion.header
      initial={{ y: -24, opacity: 0 }}
      animate={{ y: 0, opacity: 1 }}
      transition={{ duration: 0.45, ease: 'easeOut' }}
      className="pointer-events-none fixed inset-x-0 top-0 z-50 bg-gradient-to-b from-[#060B19]/95 via-[#060B19]/55 to-transparent pt-3 pb-2"
    >
      <div className="pointer-events-auto mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <div
          className={`relative overflow-hidden rounded-2xl border transition-all duration-300 backdrop-blur-xl ${
            scrolled
              ? 'border-cyan-500/35 bg-[#060B19]/88 shadow-[0_12px_40px_-10px_rgba(34,211,238,0.28)]'
              : 'border-slate-700/50 bg-[#060B19]/70 shadow-2xl shadow-cyan-950/30'
          }`}
        >
          {/* Subtle top highlight shimmer */}
          <div className="pointer-events-none absolute inset-x-10 top-0 h-px bg-gradient-to-r from-transparent via-cyan-400/50 to-transparent" />

          <div className="flex items-center justify-between px-4 py-2.5 sm:px-6">
            {/* Left: Logo (clicks to Home) */}
            <motion.button
              type="button"
              whileHover={{ scale: 1.03 }}
              whileTap={{ scale: 0.97 }}
              onClick={() => {
                setMobileOpen(false);
                onNavigate('landing');
                window.scrollTo({ top: 0, behavior: 'smooth' });
              }}
              className="group flex cursor-pointer items-center gap-2.5 text-left"
              title="Go to Home"
            >
              <img
                src="/logo.png"
                alt="SmartTailor 360 Logo"
                className="h-9 w-9 object-contain drop-shadow-[0_0_12px_rgba(34,211,238,0.5)] transition-transform duration-300 group-hover:rotate-3 sm:h-10 sm:w-10"
              />
              <span className="font-display text-base font-bold tracking-tight text-white sm:text-lg">
                SmartTailor{' '}
                <span className="bg-gradient-to-r from-cyan-300 to-blue-400 bg-clip-text text-transparent">
                  360
                </span>
              </span>
            </motion.button>

            {/* Right: All Navigation Buttons */}
            <nav
              className="hidden items-center gap-1.5 text-sm font-medium text-slate-300 md:flex"
              onMouseLeave={() => setHoveredNav(null)}
            >
              {NAV_LINKS.map((item) => (
                <button
                  key={item.id}
                  type="button"
                  onMouseEnter={() => setHoveredNav(item.id)}
                  onClick={() => scrollToSection(item.id)}
                  className="relative cursor-pointer rounded-xl px-3.5 py-2 transition-colors hover:text-white"
                >
                  {hoveredNav === item.id && (
                    <motion.span
                      layoutId="nav-hover-pill"
                      transition={{ type: 'spring', stiffness: 420, damping: 32 }}
                      className="absolute inset-0 -z-10 rounded-xl border border-cyan-400/25 bg-cyan-500/10"
                    />
                  )}
                  {item.label}
                </button>
              ))}

              <motion.button
                type="button"
                whileHover={{ scale: 1.03 }}
                whileTap={{ scale: 0.97 }}
                onClick={() => {
                  setMobileOpen(false);
                  onNavigate('dashboard');
                }}
                className={`ml-2 flex cursor-pointer items-center gap-1.5 rounded-xl border px-4 py-2 transition-all ${
                  currentView === 'dashboard'
                    ? 'border-cyan-400/70 bg-gradient-to-r from-cyan-500/20 to-blue-500/20 text-cyan-200 shadow-lg shadow-cyan-500/15'
                    : 'border-slate-700/80 bg-slate-900/75 text-slate-200 hover:border-cyan-400/50 hover:bg-slate-800/80 hover:text-white'
                }`}
              >
                <LayoutDashboard className="h-4 w-4 text-cyan-400" />
                My Reports
              </motion.button>
            </nav>

            {/* Mobile Menu Toggle */}
            <motion.button
              type="button"
              whileTap={{ scale: 0.92 }}
              onClick={() => setMobileOpen((o) => !o)}
              className="flex cursor-pointer items-center justify-center rounded-xl border border-slate-700/80 bg-slate-900/70 p-2 text-slate-200 transition hover:border-cyan-400/50 hover:text-white md:hidden"
              aria-label="Toggle Menu"
            >
              {mobileOpen ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
            </motion.button>
          </div>

          {/* Responsive Mobile Navigation Drawer */}
          <AnimatePresence>
            {mobileOpen && (
              <motion.div
                initial={{ height: 0, opacity: 0 }}
                animate={{ height: 'auto', opacity: 1 }}
                exit={{ height: 0, opacity: 0 }}
                transition={{ duration: 0.24, ease: 'easeInOut' }}
                className="overflow-hidden border-t border-slate-800/80 px-4 pb-4 pt-2 md:hidden"
              >
                <div className="flex flex-col gap-1.5 text-sm font-medium text-slate-200">
                  {NAV_LINKS.map((item, idx) => (
                    <motion.button
                      key={item.id}
                      type="button"
                      initial={{ x: -10, opacity: 0 }}
                      animate={{ x: 0, opacity: 1 }}
                      transition={{ delay: idx * 0.04 }}
                      onClick={() => scrollToSection(item.id)}
                      className="cursor-pointer rounded-xl px-3 py-2.5 text-left transition hover:bg-cyan-500/10 hover:text-white"
                    >
                      {item.label}
                    </motion.button>
                  ))}
                  <motion.button
                    type="button"
                    initial={{ x: -10, opacity: 0 }}
                    animate={{ x: 0, opacity: 1 }}
                    transition={{ delay: 0.12 }}
                    onClick={() => {
                      setMobileOpen(false);
                      onNavigate('dashboard');
                    }}
                    className="mt-1 flex cursor-pointer items-center gap-2 rounded-xl border border-cyan-500/35 bg-cyan-500/10 px-3 py-2.5 text-left text-cyan-300"
                  >
                    <LayoutDashboard className="h-4 w-4" />
                    My Reports
                  </motion.button>
                </div>
              </motion.div>
            )}
          </AnimatePresence>
        </div>
      </div>
    </motion.header>
  );
}
