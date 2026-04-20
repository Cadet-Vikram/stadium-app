import React, { useState } from 'react';
import DigitalTwinSim from '../components/DigitalTwinSim';
import { useSocket } from '../hooks/useSocket';
import { 
  AreaChart, Area, XAxis, YAxis, Tooltip, ResponsiveContainer 
} from 'recharts';
import { 
    Users, TrendingUp, Cpu,
    Bell, Map as MapIcon, Radio, Play, Shield, Activity,
    Send, Volume2, RefreshCw, Wifi
} from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import { getWebSocketURL, WS_ENDPOINTS } from '../services/api';

void motion;

const mockChartData = [
  { time: '17:00', flow: 4000 },
  { time: '17:30', flow: 12000 },
  { time: '18:00', flow: 28000 },
  { time: '18:30', flow: 45000 },
  { time: '19:00', flow: 52000 },
  { time: '19:30', flow: 48000 },
];

const AdminDashboard = () => {
  const { data: crowdData, connected } = useSocket(getWebSocketURL(WS_ENDPOINTS.CROWD_PULSE));
  const { data: ALERT_DATA } = useSocket(getWebSocketURL(WS_ENDPOINTS.ALERTS));
  const { data: HEATMAP_DATA } = useSocket(getWebSocketURL(WS_ENDPOINTS.HEATMAP));
  
  const [scenario, setScenario] = useState("normal");
  const [isPredictive, setIsPredictive] = useState(false);
  const [modal, setModal] = useState({ show: false, title: "", msg: "" });
  const [broadcastModal, setBroadcastModal] = useState(false);
  const [broadcastMessage, setBroadcastMessage] = useState("");
  const [targetZone, setTargetZone] = useState("all");
  
  const [alerts, setAlerts] = useState([
      { id: 1, type: 'INCIDENT', msg: 'Blocked Corridor: South Wing Sec 12', time: '2m ago', severity: 'high' },
      { id: 2, type: 'CROWD', msg: 'Queue Surge at Gate 3', time: '5m ago', severity: 'medium' }
  ]);
  
  const stats = {
    occupancy: crowdData?.total_stadium_users || 52400,
    velocity: "0.8m/s",
    incidents: alerts.filter(a => a.severity === 'high').length,
    efficiency: crowdData ? Math.round((1 - crowdData.overall_density) * 100 * 0.92) : 92.4
  };

  const triggerModal = (title, msg) => {
      setModal({ show: true, title, msg });
  };

  void ALERT_DATA;
  void HEATMAP_DATA;

  const triggerBroadcast = (zone) => {
      const messages = {
          "NORTH": "Gate A is crowded, please use Gate B for faster entry.",
          "SOUTH": "South Concourse queue building. Consider redirecting to North.",
          "FOOD": "Food court busy. Consider alternative food stalls in stands.",
          "ALL": "Stadium reaching peak capacity. Please follow staff guidance."
      };
      setBroadcastMessage(messages[zone] || "Please follow stadium guidance.");
      setTargetZone(zone);
      setBroadcastModal(true);
  };

  const sendBroadcast = () => {
      setAlerts(prev => [{ 
          id: Date.now(), 
          type: 'BROADCAST', 
          msg: `Broadcast to ${targetZone}: ${broadcastMessage.substring(0, 50)}...`, 
          time: 'Just now', 
          severity: 'low' 
      }, ...prev]);
      setBroadcastModal(false);
      setBroadcastMessage("");
      triggerModal("Broadcast Sent", `Message sent to ${targetZone === 'all' ? 'all zones' : targetZone}.`);
  };

  const startDemo = () => {
      setScenario("rush");
      setIsPredictive(true);
      setAlerts(prev => [{ 
          id: Date.now(), 
          type: 'SYSTEM', 
          msg: 'DEMO MODE: Match Rush Scenario Initialized', 
          time: 'Just now', 
          severity: 'low' 
      }, ...prev]);
      triggerModal("Demo Mode Active", "Scenario Initialized: Crowd surge building in North Sector.");
  };

  const clearSimulation = () => {
      setScenario("normal");
      setIsPredictive(false);
      setAlerts([]);
      triggerModal("Simulation Reset", "All stadium gates have been opened. Simulation reset to baseline.");
  };

  return (
    <div style={{ padding: '30px', background: 'var(--bg-dark)', minHeight: '100vh', width: '100vw', color: '#fff' }}>
      
      {/* Top Controller Bar */}
      <header style={{ marginBottom: '30px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div>
          <h1 style={{ fontSize: '22px', fontWeight: '900', letterSpacing: '-1px' }}>
            MISSION<span style={{ color: 'var(--primary)' }}>CONTROL</span>
          </h1>
          <p style={{ color: 'var(--text-muted)', fontSize: '11px' }}>LIVE STADIUM INTELLIGENCE COMMAND</p>
        </div>
        
        <div style={{ display: 'flex', gap: '12px', alignItems: 'center' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '6px', fontSize: '11px', color: connected ? 'var(--success)' : 'var(--danger)' }}>
                <Wifi size={14} />
                {connected ? 'CONNECTED' : 'OFFLINE'}
            </div>
            <motion.button 
                whileHover={{ scale: 1.05 }} whileTap={{ scale: 0.95 }}
                onClick={startDemo}
                className="neon-button" 
                style={{ background: 'var(--danger)', display: 'flex', alignItems: 'center', gap: '8px', fontSize: '11px', padding: '10px 16px' }}
            >
                <Play size={14} /> SIMULATE RUSH
            </motion.button>
            <div style={{ background: 'rgba(0, 242, 255, 0.1)', padding: '10px 16px', borderRadius: '12px', border: '1px solid var(--primary)', display: 'flex', alignItems: 'center', gap: '8px' }}>
                <Activity color="var(--primary)" size={16} className="pulse-active" />
                <span style={{ color: 'var(--primary)', fontWeight: 'bold', fontSize: '11px' }}>LIVE</span>
            </div>
        </div>
      </header>

      {/* Stats Grid */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '16px', marginBottom: '24px' }}>
        <StatCard 
            title="Total Occupancy" 
            value={stats.occupancy.toLocaleString()} 
            icon={<Users color="var(--primary)" size={18} />} 
            trend="+14%" 
            color="var(--primary)"
        />
        <StatCard 
            title="Crowd Velocity" 
            value={stats.velocity} 
            icon={<TrendingUp color="var(--success)" size={18} />} 
            trend="Fluid" 
            color="var(--success)"
        />
        <StatCard 
            title="Active Incidents" 
            value={stats.incidents} 
            icon={<Shield color="var(--danger)" size={18} />} 
            trend={stats.incidents > 0 ? "Immediate" : "Clear"} 
            color="var(--danger)"
        />
        <StatCard 
            title="Efficiency" 
            value={`${stats.efficiency}%`} 
            icon={<Cpu color="var(--secondary)" size={18} />} 
            trend="Optimal" 
            color="var(--secondary)"
        />
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1.6fr 1fr', gap: '20px' }}>
        
        {/* Main Digital Twin */}
        <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="glass-card" style={{ padding: '0', overflow: 'hidden' }}>
          <div style={{ padding: '16px 20px', display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderBottom: '1px solid var(--border-glass)' }}>
            <h3 style={{ display: 'flex', alignItems: 'center', gap: '10px', fontSize: '14px' }}>
                <MapIcon size={18} color="var(--primary)" /> 
                Stadium Digital Twin
                {isPredictive && <span className="badge info" style={{ marginLeft: '8px' }}>PREDICTIVE</span>}
            </h3>
            <div style={{ display: 'flex', gap: '8px' }}>
                <button 
                    onClick={() => setIsPredictive(!isPredictive)}
                    style={{ 
                        fontSize: '10px', padding: '6px 12px', borderRadius: '6px', 
                        background: isPredictive ? 'var(--future)' : '#333', 
                        border: 'none', cursor: 'pointer', color: '#fff'
                    }}
                >
                    {isPredictive ? 'PREDICTIVE ON' : 'PREDICTIVE OFF'}
                </button>
            </div>
          </div>
          <div style={{ padding: '20px' }}>
            <DigitalTwinSim isPredictiveMode={isPredictive} scenario={scenario} />
          </div>
          
          {/* Quick Actions */}
          <div style={{ padding: '16px 20px', display: 'flex', gap: '10px', borderTop: '1px solid var(--border-glass)', flexWrap: 'wrap' }}>
            <button 
                className="neon-button" 
                style={{ flex: 1, fontSize: '10px', minWidth: '120px' }} 
                onClick={() => triggerBroadcast("NORTH")}
            >
                <Volume2 size={12} style={{ marginRight: '6px' }} /> REDIRECT NORTH
            </button>
            <button 
                className="neon-button" 
                style={{ flex: 1, fontSize: '10px', minWidth: '120px' }} 
                onClick={() => triggerBroadcast("SOUTH")}
            >
                <Volume2 size={12} style={{ marginRight: '6px' }} /> REDIRECT SOUTH
            </button>
            <button 
                className="neon-button" 
                style={{ flex: 1, fontSize: '10px', minWidth: '120px', background: 'var(--warning)', color: '#000' }} 
                onClick={() => triggerBroadcast("FOOD")}
            >
                <Bell size={12} style={{ marginRight: '6px' }} /> ALERT FOOD COURT
            </button>
            <button 
                className="neon-button" 
                style={{ flex: 1, fontSize: '10px', minWidth: '120px', background: 'var(--danger)' }}
                onClick={clearSimulation}
            >
                <RefreshCw size={12} style={{ marginRight: '6px' }} /> RESET
            </button>
          </div>
        </motion.div>

        {/* Right Panel */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
            
            {/* Live Chart */}
            <div className="glass-card" style={{ flex: 1 }}>
                <h3 style={{ fontSize: '12px', marginBottom: '16px', color: 'var(--text-muted)', display: 'flex', alignItems: 'center', gap: '8px' }}>
                    <TrendingUp size={14} /> ATTENDANCE FLOW
                </h3>
                <div style={{ height: '140px' }}>
                    <ResponsiveContainer width="100%" height="100%">
                        <AreaChart data={mockChartData}>
                            <defs>
                                <linearGradient id="colorFlow" x1="0" y1="0" x2="0" y2="1">
                                    <stop offset="5%" stopColor="var(--primary)" stopOpacity={0.4}/>
                                    <stop offset="95%" stopColor="var(--primary)" stopOpacity={0}/>
                                </linearGradient>
                            </defs>
                            <Area type="monotone" dataKey="flow" stroke="var(--primary)" fill="url(#colorFlow)" strokeWidth={2} />
                            <Tooltip 
                                contentStyle={{ background: '#111', border: 'none', fontSize: '11px' }}
                                labelStyle={{ color: 'var(--text-muted)' }}
                            />
                        </AreaChart>
                    </ResponsiveContainer>
                </div>
            </div>

            {/* Zone Status */}
            <div className="glass-card" style={{ flex: 1 }}>
                <h3 style={{ fontSize: '12px', marginBottom: '12px', color: 'var(--text-muted)', display: 'flex', alignItems: 'center', gap: '8px' }}>
                    <Activity size={14} /> ZONE STATUS
                </h3>
                {crowdData?.zones ? (
                    Object.entries(crowdData.zones).slice(0, 4).map(([zone, data]) => (
                        <div key={zone} style={{ 
                            display: 'flex', justifyContent: 'space-between', alignItems: 'center',
                            padding: '8px', background: 'var(--bg-elevated)', borderRadius: '8px', marginBottom: '6px'
                        }}>
                            <div>
                                <p style={{ fontSize: '11px', fontWeight: 'bold' }}>{data.name}</p>
                                <p style={{ fontSize: '9px', color: 'var(--text-muted)' }}>{data.current_users} / {data.capacity}</p>
                            </div>
                            <div style={{ textAlign: 'right' }}>
                                <span className={`badge ${data.congestion_level === 'Critical' ? 'danger' : data.congestion_level === 'High' ? 'warning' : 'success'}`}>
                                    {data.congestion_level}
                                </span>
                                <p style={{ fontSize: '9px', color: 'var(--text-muted)', marginTop: '2px' }}>Mood: {data.mood_score}</p>
                            </div>
                        </div>
                    ))
                ) : (
                    <>
                        <ZoneStatus name="North Concourse" users={245} capacity={500} status="Low" mood={78} />
                        <ZoneStatus name="South Concourse" users={312} capacity={500} status="Medium" mood={65} />
                        <ZoneStatus name="East Stands" users={1820} capacity={2000} status="Low" mood={72} />
                        <ZoneStatus name="West Stands" users={1650} capacity={2000} status="Low" mood={75} />
                    </>
                )}
            </div>

            {/* Incident Intelligence */}
            <div className="glass-card" style={{ flex: 1.2 }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '12px' }}>
                    <h3 style={{ fontSize: '12px', display: 'flex', alignItems: 'center', gap: '8px' }}>
                        <Radio size={14} /> INCIDENT INTELLIGENCE
                    </h3>
                    <span style={{ fontSize: '10px', color: 'var(--danger)' }}>{alerts.length} ACTIVE</span>
                </div>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '8px', maxHeight: '200px', overflowY: 'auto' }}>
                    <AnimatePresence>
                        {alerts.map(alert => (
                            <motion.div 
                                key={alert.id}
                                initial={{ x: 20, opacity: 0 }} animate={{ x: 0, opacity: 1 }}
                                style={{ 
                                    padding: '10px', 
                                    background: 'rgba(255,255,255,0.02)', 
                                    borderLeft: `3px solid ${
                                        alert.severity === 'high' ? 'var(--danger)' : 
                                        alert.severity === 'medium' ? 'var(--warning)' : 'var(--success)'
                                    }`,
                                    borderRadius: '6px'
                                }}
                            >
                                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                                    <div>
                                        <p style={{ fontSize: '11px', fontWeight: 'bold' }}>{alert.msg}</p>
                                        <span style={{ fontSize: '9px', color: 'var(--text-muted)' }}>{alert.type} • {alert.time}</span>
                                    </div>
                                    {alert.severity === 'high' && <Bell size={12} color="var(--danger)" className="pulse-active" />}
                                </div>
                            </motion.div>
                        ))}
                    </AnimatePresence>
                </div>
            </div>
        </div>
      </div>

      {/* Broadcast Modal */}
      <AnimatePresence>
        {broadcastModal && (
            <motion.div 
                initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}
                style={{ position: 'fixed', inset: 0, zIndex: 5000, display: 'flex', alignItems: 'center', justifyContent: 'center', background: 'rgba(5,6,20,0.9)' }}
            >
                <motion.div initial={{ scale: 0.9 }} animate={{ scale: 1 }} className="glass-card" style={{ maxWidth: '450px', width: '90%' }}>
                    <h3 style={{ marginBottom: '16px', display: 'flex', alignItems: 'center', gap: '10px' }}>
                        <Send color="var(--primary)" size={20} />
                        Smart Broadcast
                    </h3>
                    
                    <div style={{ marginBottom: '16px' }}>
                        <label style={{ fontSize: '11px', color: 'var(--text-muted)', display: 'block', marginBottom: '6px' }}>TARGET ZONE</label>
                        <select 
                            value={targetZone}
                            onChange={(e) => setTargetZone(e.target.value)}
                            style={{ 
                                width: '100%', padding: '10px', background: 'var(--bg-elevated)', 
                                border: '1px solid var(--border-glass)', borderRadius: '8px', 
                                color: '#fff', fontSize: '13px'
                            }}
                        >
                            <option value="all">All Zones</option>
                            <option value="NORTH">North Concourse</option>
                            <option value="SOUTH">South Concourse</option>
                            <option value="EAST">East Stands</option>
                            <option value="WEST">West Stands</option>
                            <option value="FOOD">Food Court</option>
                        </select>
                    </div>
                    
                    <div style={{ marginBottom: '20px' }}>
                        <label style={{ fontSize: '11px', color: 'var(--text-muted)', display: 'block', marginBottom: '6px' }}>MESSAGE</label>
                        <textarea 
                            value={broadcastMessage}
                            onChange={(e) => setBroadcastMessage(e.target.value)}
                            rows={3}
                            style={{ 
                                width: '100%', padding: '12px', background: 'var(--bg-elevated)', 
                                border: '1px solid var(--border-glass)', borderRadius: '8px', 
                                color: '#fff', fontSize: '13px', resize: 'none'
                            }}
                        />
                    </div>
                    
                    <div style={{ display: 'flex', gap: '10px' }}>
                        <button 
                            className="neon-button" 
                            style={{ flex: 1, background: 'var(--bg-elevated)', color: '#fff' }}
                            onClick={() => setBroadcastModal(false)}
                        >
                            Cancel
                        </button>
                        <button 
                            className="neon-button" 
                            style={{ flex: 1 }}
                            onClick={sendBroadcast}
                        >
                            <Send size={14} style={{ marginRight: '6px' }} /> Send
                        </button>
                    </div>
                </motion.div>
            </motion.div>
        )}
      </AnimatePresence>

      {/* Info Modal */}
      <AnimatePresence>
        {modal.show && (
            <motion.div 
                initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}
                style={{ position: 'fixed', inset: 0, zIndex: 5000, display: 'flex', alignItems: 'center', justifyContent: 'center', background: 'rgba(5,6,20,0.9)' }}
            >
                <motion.div initial={{ scale: 0.9 }} animate={{ scale: 1 }} className="glass-card" style={{ maxWidth: '350px', textAlign: 'center' }}>
                    <Shield size={36} color="var(--primary)" style={{ marginBottom: '12px' }} />
                    <h2 style={{ marginBottom: '8px' }}>{modal.title}</h2>
                    <p style={{ color: 'var(--text-muted)', marginBottom: '20px', fontSize: '13px' }}>{modal.msg}</p>
                    <button className="neon-button" style={{ width: '100%' }} onClick={() => setModal({ ...modal, show: false })}>CONFIRM</button>
                </motion.div>
            </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
};

const StatCard = ({ title, value, icon, trend, color }) => (
    <div className="glass-card">
        <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '8px' }}>
            <div style={{ padding: '8px', background: 'rgba(255,255,255,0.03)', borderRadius: '10px' }}>{icon}</div>
            <span style={{ fontSize: '10px', color: 'var(--success)', fontWeight: 'bold' }}>{trend}</span>
        </div>
        <p style={{ fontSize: '10px', color: 'var(--text-muted)', marginBottom: '4px' }}>{title}</p>
        <h2 style={{ fontSize: '22px', fontWeight: '900', color: color }}>{value}</h2>
    </div>
);

const ZoneStatus = ({ name, users, capacity, status, mood }) => {
    return (
        <div style={{ 
            display: 'flex', justifyContent: 'space-between', alignItems: 'center',
            padding: '8px', background: 'var(--bg-elevated)', borderRadius: '8px', marginBottom: '6px'
        }}>
            <div>
                <p style={{ fontSize: '11px', fontWeight: 'bold' }}>{name}</p>
                <p style={{ fontSize: '9px', color: 'var(--text-muted)' }}>{users} / {capacity}</p>
            </div>
            <div style={{ textAlign: 'right' }}>
                <span className={`badge ${status === 'Critical' ? 'danger' : status === 'High' ? 'warning' : 'success'}`}>
                    {status}
                </span>
                <p style={{ fontSize: '9px', color: 'var(--text-muted)', marginTop: '2px' }}>Mood: {mood}</p>
            </div>
        </div>
    );
};

export default AdminDashboard;
