import { useEffect, useRef } from 'react';

export default function ParticleBg() {
    const canvasRef = useRef(null);

    useEffect(() => {
        const canvas = canvasRef.current;
        if (!canvas) return;
        if (window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;

        const ctx = canvas.getContext("2d");
        if (!ctx) return;

        const glyphs = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789";
        const particles = [];
        const count = 64;
        let width = 0;
        let height = 0;
        let animationFrameId;

        function resetParticle(p, initial = false) {
            p.char = glyphs[Math.floor(Math.random() * glyphs.length)];
            p.size = 10 + Math.random() * 9;
            p.x = Math.random() * width;
            p.y = initial ? Math.random() * height : height + 40 + Math.random() * 120;
            p.vx = (Math.random() - 0.5) * 0.22;
            p.vy = 0.18 + Math.random() * 0.45;
            p.opacity = 0.2 + Math.random() * 0.45;
        }

        function resizeCanvas() {
            width = window.innerWidth;
            height = window.innerHeight;
            const dpr = window.devicePixelRatio || 1;
            canvas.width = Math.floor(width * dpr);
            canvas.height = Math.floor(height * dpr);
            canvas.style.width = `${width}px`;
            canvas.style.height = `${height}px`;
            ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
        }

        resizeCanvas();
        window.addEventListener("resize", resizeCanvas);

        for (let i = 0; i < count; i++) {
            const p = {};
            resetParticle(p, true);
            particles.push(p);
        }

        function render() {
            ctx.clearRect(0, 0, width, height);
            for (const p of particles) {
                p.x += p.vx;
                p.y -= p.vy;
                if (p.y < -40 || p.x < -80 || p.x > width + 80) {
                    resetParticle(p, false);
                }
                ctx.font = `${p.size}px Inter, Segoe UI, sans-serif`;
                ctx.fillStyle = `rgba(180, 166, 255, ${p.opacity})`;
                ctx.fillText(p.char, p.x, p.y);
            }
            animationFrameId = requestAnimationFrame(render);
        }

        render();

        // Cleanup function saat komponen dihancurkan (best practice React)
        return () => {
            window.removeEventListener("resize", resizeCanvas);
            cancelAnimationFrame(animationFrameId);
        };
    }, []);

    return <canvas id="particle-bg" ref={canvasRef} aria-hidden="true"></canvas>;
}