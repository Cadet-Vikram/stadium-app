import React from 'react';
import { motion } from 'framer-motion';

void motion;

const Heatmap = ({ hotspots }) => {
  return (
    <div className="heatmap-container">
      <div 
        style={{ 
          position: 'absolute', 
          width: '100%', 
          height: '100%', 
          backgroundImage: 'url("https://img.freepik.com/free-vector/aerial-view-sports-stadium_1284-24580.jpg")', 
          backgroundSize: 'cover',
          opacity: 0.3,
          filter: 'grayscale(100%) invert(100%)'
        }}
      />
      {hotspots.map((spot, i) => (
        <motion.div
          key={i}
          className={`blob ${spot.intensity > 0.8 ? 'high' : spot.intensity > 0.5 ? 'medium' : ''}`}
          initial={{ scale: 0, opacity: 0 }}
          animate={{ 
            scale: spot.intensity * 2, 
            opacity: 1,
            x: `${spot.x}%`,
            y: `${spot.y}%`
          }}
          transition={{ duration: 1 }}
          style={{
            position: 'absolute',
            left: `${spot.x}%`,
            top: `${spot.y}%`,
            width: '120px',
            height: '120px',
            marginLeft: '-60px',
            marginTop: '-60px'
          }}
        />
      ))}
      <div style={{ position: 'absolute', bottom: 10, left: 10, fontSize: '12px', color: '#fff', background: 'rgba(0,0,0,0.5)', padding: '5px 10px', borderRadius: '5px' }}>
        LIVE CROWD DENSITY SIMULATION
      </div>
    </div>
  );
};

export default Heatmap;
