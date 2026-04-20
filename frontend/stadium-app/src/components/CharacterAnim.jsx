import React from 'react';
import { motion } from 'framer-motion';

void motion;

const CharacterAnim = ({ state = "idle" }) => {
    // states: walking, waiting, idle
    return (
        <div style={{ width: '40px', height: '60px', position: 'relative' }}>
            <motion.svg 
                viewBox="0 0 40 60" 
                style={{ width: '100%', height: '100%' }}
            >
                {/* Head */}
                <motion.circle 
                    cx="20" cy="15" r="8" fill="var(--primary)" 
                    animate={state === "waiting" ? { y: [0, 2, 0] } : {}}
                    transition={{ repeat: Infinity, duration: 1 }}
                />
                {/* Body */}
                <rect x="15" y="25" width="10" height="20" rx="5" fill="#fff" />
                
                {/* Legs (Animated based on state) */}
                <motion.line 
                    x1="18" y1="45" x2="18" y2="55" stroke="#fff" strokeWidth="3" strokeLinecap="round"
                    animate={state === "walking" ? { rotate: [0, 30, 0, -30, 0] } : {}}
                    transition={{ repeat: Infinity, duration: 0.6 }}
                    style={{ originX: '18px', originY: '45px' }}
                />
                <motion.line 
                    x1="22" y1="45" x2="22" y2="55" stroke="#fff" strokeWidth="3" strokeLinecap="round"
                    animate={state === "walking" ? { rotate: [0, -30, 0, 30, 0] } : {}}
                    transition={{ repeat: Infinity, duration: 0.6 }}
                    style={{ originX: '22px', originY: '45px' }}
                />
            </motion.svg>
        </div>
    );
}

export default CharacterAnim;
