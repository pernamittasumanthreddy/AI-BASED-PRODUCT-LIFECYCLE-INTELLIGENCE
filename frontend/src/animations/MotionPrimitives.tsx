import React, { useEffect, useRef, useState } from "react";
import { motion, useInView } from "framer-motion";

export function SectionReveal({
  children,
  className = "",
  delay = 0,
  y = 26,
}: {
  children: React.ReactNode;
  className?: string;
  delay?: number;
  y?: number;
}) {
  return (
    <motion.div
      initial={{ opacity: 0, y }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true, amount: 0.16 }}
      transition={{ duration: 0.72, delay, ease: [0.22, 1, 0.36, 1] }}
      className={className}
    >
      {children}
    </motion.div>
  );
}

export function AnimatedCounter({
  target,
  decimals = 0,
  suffix = "",
  prefix = "",
}: {
  target: number;
  decimals?: number;
  suffix?: string;
  prefix?: string;
}) {
  const ref = useRef<HTMLSpanElement | null>(null);
  const inView = useInView(ref, { once: true, amount: 0.5 });
  const [display, setDisplay] = useState(0);

  useEffect(() => {
    if (!inView) return;
    let raf = 0;
    const duration = 1200;
    const start = performance.now();
    const tick = (now: number) => {
      const t = Math.min(1, (now - start) / duration);
      const eased = 1 - Math.pow(1 - t, 3);
      setDisplay(target * eased);
      if (t < 1) raf = requestAnimationFrame(tick);
    };
    raf = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(raf);
  }, [inView, target]);

  return (
    <span ref={ref} className="tabular-nums">
      {prefix}
      {display.toLocaleString("en-US", {
        minimumFractionDigits: decimals,
        maximumFractionDigits: decimals,
      })}
      {suffix}
    </span>
  );
}

export function RefurbBeforeAfterSlider({
  beforeSrc = "/assets/refurb-before.jpg",
  afterSrc = "/assets/refurb-after.jpg",
}: {
  beforeSrc?: string;
  afterSrc?: string;
}) {
  const [split, setSplit] = useState(52);
  const containerRef = useRef<HTMLDivElement | null>(null);
  const dragging = useRef(false);

  const updateFromClientX = (clientX: number) => {
    const rect = containerRef.current?.getBoundingClientRect();
    if (!rect) return;
    const pct = ((clientX - rect.left) / rect.width) * 100;
    setSplit(Math.max(5, Math.min(95, pct)));
  };

  return (
    <div className="space-y-3">
      <div
        ref={containerRef}
        className="relative aspect-[16/9] w-full overflow-hidden rounded-3xl border border-beige-300/70 dark:border-charcoal-700 shadow-2xl select-none cursor-ew-resize bg-charcoal-900"
        onPointerDown={(e) => {
          dragging.current = true;
          updateFromClientX(e.clientX);
          (e.target as HTMLElement).setPointerCapture?.(e.pointerId);
        }}
        onPointerMove={(e) => {
          if (dragging.current) updateFromClientX(e.clientX);
        }}
        onPointerUp={() => {
          dragging.current = false;
        }}
        onPointerCancel={() => {
          dragging.current = false;
        }}
      >
        {/* After (Restored) Base */}
        <img
          src={afterSrc}
          alt="Refurbished laptop with clean copper cooling assembly and seated battery"
          className="absolute inset-0 w-full h-full object-cover pointer-events-none"
          draggable={false}
        />
        {/* Before (Aged) Clipped Layer */}
        <div
          className="absolute inset-0 overflow-hidden pointer-events-none"
          style={{ clipPath: `inset(0 ${100 - split}% 0 0)` }}
        >
          <img
            src={beforeSrc}
            alt="Aged laptop prior to refurbishment showing dusty cooling fan and worn battery"
            className="w-full h-full object-cover"
            draggable={false}
          />
        </div>

        {/* Labels */}
        <span className="absolute top-4 left-4 px-3 py-1 rounded-full bg-charcoal-950/75 text-ivory-100 text-xs font-mono tracking-wider uppercase backdrop-blur-sm">
          Before · Aged Unit
        </span>
        <span className="absolute top-4 right-4 px-3 py-1 rounded-full bg-forest-800/90 text-ivory-50 text-xs font-mono tracking-wider uppercase backdrop-blur-sm">
          After · Certified Refurbished
        </span>

        {/* Divider line + handle */}
        <div
          className="absolute top-0 bottom-0 w-0.5 bg-ivory-100 shadow-lg pointer-events-none"
          style={{ left: `${split}%` }}
        >
          <div className="absolute top-1/2 -translate-y-1/2 -translate-x-1/2 w-11 h-11 rounded-full bg-ivory-50 border-2 border-copper-500 shadow-xl flex items-center justify-center text-forest-900 font-mono text-xs font-bold">
            ↔
          </div>
        </div>
      </div>
      <div className="flex items-center justify-between text-xs text-sage-500 dark:text-sage-300 px-1">
        <span>Drag across the frame to compare worn vs. certified refurbished state</span>
        <input
          type="range"
          min={5}
          max={95}
          value={Math.round(split)}
          onChange={(e) => setSplit(Number(e.target.value))}
          aria-label="Refurbishment comparison slider"
          className="w-36 accent-copper-500"
        />
      </div>
    </div>
  );
}
