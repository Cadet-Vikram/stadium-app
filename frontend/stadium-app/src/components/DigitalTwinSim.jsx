import React, { useEffect, useRef } from 'react';

const DigitalTwinSim = ({ isPredictiveMode = false, scenario = "normal", accessibilityMode = false }) => {
    const canvasRef = useRef(null);

    useEffect(() => {
        const canvas = canvasRef.current;
        if (!canvas) return;
        const ctx = canvas.getContext('2d');
        let frameId;

        // Configuration
        const agents = Array.from({ length: scenario === "rush" ? 220 : 120 }, () => ({
            x: Math.random() * canvas.width,
            y: Math.random() * canvas.height,
            vx: (Math.random() - 0.5) * 0.6,
            vy: (Math.random() - 0.5) * 0.6,
            color: Math.random() > 0.9 ? '#ff0055' : '#00f2ff'
        }));

        const blockagePoint = { x: 260, y: 130, r: 8 };

        const render = () => {
            // Draw Background
            ctx.fillStyle = '#050614';
            ctx.fillRect(0, 0, canvas.width, canvas.height);
            
            // Draw Stadium Architecture (Subtle)
            ctx.strokeStyle = 'rgba(255, 255, 255, 0.05)';
            ctx.beginPath(); ctx.ellipse(200, 150, 160, 110, 0, 0, Math.PI * 2); ctx.stroke();

            // Draw INCIDENT / BLOCKAGE (Feature 7)
            if (scenario === 'rush') {
                const pulse = 10 + Math.sin(Date.now() * 0.005) * 5;
                ctx.fillStyle = 'rgba(255, 0, 85, 0.2)';
                ctx.beginPath(); ctx.arc(blockagePoint.x, blockagePoint.y, pulse + 10, 0, Math.PI * 2); ctx.fill();
                ctx.fillStyle = '#ff0055';
                ctx.beginPath(); ctx.arc(blockagePoint.x, blockagePoint.y, 4, 0, Math.PI * 2); ctx.fill();
                ctx.font = '700 8px Inter';
                ctx.fillText("BLOCKAGE DETECTED", blockagePoint.x - 20, blockagePoint.y - 15);
            }

            // Draw Accessibility Elevators (Feature 6)
            if (accessibilityMode) {
                ctx.strokeStyle = 'var(--primary)';
                ctx.setLineDash([2, 5]);
                ctx.beginPath(); ctx.arc(100, 150, 20, 0, Math.PI * 2); ctx.stroke();
                ctx.beginPath(); ctx.arc(300, 150, 20, 0, Math.PI * 2); ctx.stroke();
                ctx.setLineDash([]);
            }

            // Draw Predictive Layer (Ghost)
            if (isPredictiveMode) {
                ctx.fillStyle = 'rgba(189, 0, 255, 0.1)';
                ctx.beginPath(); ctx.ellipse(200, 150, 170, 120, 0, 0, Math.PI * 2); ctx.fill();
            }

            // DRAW AGENTS (Feature 9: Dots avoid incidents)
            agents.forEach(a => {
                // Movement
                a.x += a.vx; a.y += a.vy;

                // Bounce off walls
                if (a.x < 0 || a.x > canvas.width) a.vx *= -1;
                if (a.y < 0 || a.y > canvas.height) a.vy *= -1;

                // Feature 9 Logic: Avoid the Blockage
                if (scenario === 'rush') {
                    const dx = a.x - blockagePoint.x;
                    const dy = a.y - blockagePoint.y;
                    const dist = Math.sqrt(dx*dx + dy*dy);
                    if (dist < 40) {
                        // Steering force away from blockage
                        a.vx += dx * 0.002;
                        a.vy += dy * 0.002;
                    }
                }

                ctx.fillStyle = isPredictiveMode ? 'var(--future)' : a.color;
                ctx.beginPath(); ctx.arc(a.x, a.y, 1.5, 0, Math.PI * 2); ctx.fill();
            });

            frameId = requestAnimationFrame(render);
        };
        render();
        return () => cancelAnimationFrame(frameId);
    }, [isPredictiveMode, scenario, accessibilityMode]);

    return (
        <div style={{ position: 'relative', width: '100%', height: '280px', background: '#050614' }}>
            <canvas ref={canvasRef} width={400} height={280} style={{ width: '100%', height: '100%' }} />
            <div style={{ position: 'absolute', bottom: 10, left: 15, fontSize: '9px', color: 'rgba(255,255,255,0.3)', fontWeight: 'bold' }}>
                LIVE TWIN LITE | {scenario === 'rush' ? 'RUSH MODE ACTIVE' : 'STEADY FLOW'}
            </div>
        </div>
    );
};

export default DigitalTwinSim;
