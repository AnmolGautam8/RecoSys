import React, { useEffect, useMemo, useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';

type ParticleSpec = {
  top: number;
  left: number;
  size: number;
  delay: number;
  opacity: number;
  blur: number;
};

const Particle = ({ spec }: { spec: ParticleSpec }) => (
  <motion.span
    initial={{ opacity: 0.2 }}
    animate={{ opacity: [spec.opacity * 0.7, spec.opacity, spec.opacity * 0.7] }}
    transition={{ duration: 6, repeat: Infinity, ease: 'easeInOut', delay: spec.delay }}
    className="absolute rounded-full pointer-events-none"
    style={{
      width: spec.size,
      height: spec.size,
      top: `${spec.top}%`,
      left: `${spec.left}%`,
      background: 'rgba(229, 9, 20, 0.85)',
      boxShadow: '0 0 20px rgba(229, 9, 20, 0.45)',
      filter: `blur(${spec.blur}px)`,
      borderRadius: '9999px',
    }}
  />
);

const HeroSection: React.FC = () => {
  const [mousePosition, setMousePosition] = useState({ x: 0, y: 0 });
  const [mounted, setMounted] = useState(false);
  
  useEffect(() => setMounted(true), []);

  // Define animation variants
  const containerVariants = {
    initial: {
      rotateX: 0,
      rotateY: 0,
    },
    animate: (custom: { x: number; y: number }) => ({
      rotateX: -custom.y * 0.1,
      rotateY: custom.x * 0.1,
    })
  };

  const spinnerVariants = {
    initial: {
      rotate: 0,
    },
    animate: {
      rotate: 360,
    }
  };

  const particles = useMemo<ParticleSpec[]>(() => {
    return Array.from({ length: 24 }).map((_, i) => ({
      top: Math.random() * 100,
      left: Math.random() * 100,
      size: 6 + Math.random() * 16,
      delay: i * 0.2,
      opacity: 0.2 + Math.random() * 0.4,
      blur: 4 + Math.random() * 8,
    }));
  }, []);

  const handleMouseMove = (e: React.MouseEvent<HTMLDivElement>) => {
    const rect = e.currentTarget.getBoundingClientRect();
    const x = e.clientX - (rect.left + rect.width / 2);
    const y = e.clientY - (rect.top + rect.height / 2);
    setMousePosition({
      x: Math.max(-50, Math.min(50, x / 6)),
      y: Math.max(-50, Math.min(50, y / 6))
    });
  };

  const scrollToCategories = () => {
    const el = document.getElementById('categories');
    if (el) el.scrollIntoView({ behavior: 'smooth', block: 'start' });
  };

  return (
    <section className="relative overflow-hidden">
      <div className="absolute inset-0 bg-[radial-gradient(ellipse_at_top,_rgba(229,9,20,0.15),transparent_60%)]" />

      {/* subtle floating particles */}
      <div className="absolute inset-0 pointer-events-none">
        <AnimatePresence>
          {mounted && particles.map((p, i) => <Particle key={i} spec={p} />)}
        </AnimatePresence>
      </div>

      <div
        onMouseMove={handleMouseMove}
        className="relative container-max py-20 sm:py-28 flex flex-col items-center text-center"
      >
        <motion.div
          variants={containerVariants}
          initial="initial"
          animate="animate"
          custom={mousePosition}
          transition={{
            type: "spring",
            stiffness: 400,
            damping: 30
          }}
          className="w-40 h-40 sm:w-56 sm:h-56 rounded-full bg-gradient-to-br from-accent/30 to-transparent border border-red-900/30 shadow-red-glow flex items-center justify-center mb-8 will-change-transform"
        >
          <motion.div
            variants={spinnerVariants}
            initial="initial"
            animate="animate"
            transition={{ duration: 24, repeat: Infinity, ease: 'linear' }}
            className="w-24 h-24 sm:w-32 sm:h-32 rounded-full bg-gradient-to-tr from-red-500/40 to-red-700/20 blur-[1px]"
          />
        </motion.div>

        <h1 className="text-4xl sm:text-6xl font-extrabold tracking-tight">
          Your <span className="text-accent">AI</span> Recommendation Hub
        </h1>
        <p className="mt-4 max-w-2xl text-gray-300">
          Let AI understand your taste and suggest what you’ll love next.
        </p>

        <button
          onClick={scrollToCategories}
          className="mt-8 inline-flex items-center gap-2 rounded-full px-6 py-3 bg-accent text-white font-medium shadow-red-glow hover:shadow-red-glow-strong transition-all duration-300"
        >
          Start Exploring
          <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor" className="w-5 h-5">
            <path d="M12 5v14m0 0l-5-5m5 5l5-5" stroke="currentColor" strokeWidth="1.5"/>
          </svg>
        </button>
      </div>
    </section>
  );
};

export default HeroSection;
