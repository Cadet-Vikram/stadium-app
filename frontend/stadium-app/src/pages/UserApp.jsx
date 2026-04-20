import React, { useState } from 'react';
import DigitalTwinSim from '../components/DigitalTwinSim';
import CharacterAnim from '../components/CharacterAnim';
import { useSocket } from '../hooks/useSocket';
import { getWebSocketURL, WS_ENDPOINTS } from '../services/api';
import { MapPin, Clock, Mic, TrendingUp, Accessibility, Users as GroupIcon, Utensils, Phone, CheckCircle, ArrowRight, Wifi, Car, Ticket, Star, Zap, X, Info, AlertTriangle } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

void motion;

const UserApp = () => {
    const { data: crowdData, connected: crowdConnected } = useSocket(getWebSocketURL(WS_ENDPOINTS.CROWD_PULSE));
    const [isPredictive, setIsPredictive] = useState(false);
    const [showVoice, setShowVoice] = useState(false);
    const [voiceQuery, setVoiceQuery] = useState('');
    const [voiceResponse, setVoiceResponse] = useState('');
    const [points] = useState(580);
    const [accessibilityMode, setAccessibilityMode] = useState(false);
    const [demoMode, setDemoMode] = useState(false);
    const [loading, setLoading] = useState(false);
    const [activeTab, setActiveTab] = useState('home');
    const [smartRecommendation, setSmartRecommendation] = useState(null);
    const [customModal, setCustomModal] = useState({ show: false, title: '', msg: '', type: 'info' });
    const scenario = demoMode ? 'rush' : 'normal';
    const pulseScore = demoMode
        ? 88
        : crowdData
            ? Math.round((crowdData.overall_density || 0) * 100)
            : 32;
    const crowdMood = demoMode
        ? 35
        : crowdData
            ? Math.round(crowdData.overall_mood || 75)
            : 75;
    const lowCongestionAreas = demoMode
        ? [{ name: 'Gate B' }, { name: 'North Concourse' }]
        : crowdData?.low_congestion_areas || [];
    const predictedBottlenecks = demoMode
        ? [{ zone: 'South Gate', eta_minutes: 8 }]
        : crowdData?.predicted_bottlenecks || [];

    const seatInfo = { section: '205', row: '12', seat: 'A', nearest_gate: 'Gate C', nearest_restroom: 'East Stand Restroom A', nearest_food: 'Asian Cuisine', best_exit: 'East Gate' };
    const queueData = { recommended_facility: { name: 'East Stand Restroom A', current_wait_minutes: 2 }, savings_minutes: 6 };
    const exitPlan = { recommended_exit: 'East Gate Exit', stagger_time: '20:08', parking_guidance: 'Parking Lot A is 7 mins walk' };
    const foodPredictions = [{ stall_name: 'Burger King', current_wait: 8, predicted_wait_at_arrival: 3, savings_if_order_now: 5 }];

    const fetchSmartRecommendation = () => {
        setLoading(true);
        setTimeout(() => {
            setSmartRecommendation({ recommendation_type: 'leave_now', message: 'Leave now to reach your seat before kickoff! Gate C is 5 mins away.', reward_points: 50 });
            setLoading(false);
        }, 1000);
    };

    const handleVoiceAI = () => {
        if (!voiceQuery) return;
        setVoiceResponse('Analyzing stadium data...');
        setTimeout(() => {
            setVoiceResponse('All elevators in the West Wing are active. Gate B has 60% less crowd. Nearest empty restroom is East Stand Restroom A (2 min wait).');
        }, 1000);
    };

    const triggerModal = (title, msg, type = 'info') => setCustomModal({ show: true, title, msg, type });

    const renderHome = () => (
        <div>
            <div onClick={() => setDemoMode(!demoMode)} style={{ background: demoMode ? 'var(--danger)' : '#111', color: '#fff', textAlign: 'center', padding: '10px', fontSize: '11px', fontWeight: 'bold', letterSpacing: '1px', cursor: 'pointer', borderRadius: '12px', marginBottom: '16px' }}>
                {demoMode ? 'SIMULATING MATCH RUSH' : 'TAP TO START DEMO'}
            </div>
            <div className="glass-card" style={{ marginBottom: '15px', display: 'flex', alignItems: 'center', gap: '15px', borderColor: pulseScore > 75 ? 'var(--danger)' : 'var(--border-glass)' }}>
                <div style={{ width: '50px', height: '50px', borderRadius: '15px', background: pulseScore > 75 ? 'rgba(255,0,85,0.15)' : 'rgba(0,242,255,0.15)', display: 'flex', justifyContent: 'center', alignItems: 'center' }}>
                    <TrendingUp color={pulseScore > 75 ? 'var(--danger)' : 'var(--primary)'} size={24} />
                </div>
                <div style={{ flex: 1 }}>
                    <p style={{ fontSize: '10px', color: 'var(--text-muted)', fontWeight: 'bold' }}>LIVE CONGESTION PULSE</p>
                    <div style={{ display: 'flex', alignItems: 'flex-end', gap: '8px' }}>
                        <h2 style={{ fontSize: '36px', fontWeight: '900', lineHeight: 1 }}>{pulseScore}%</h2>
                        <span style={{ fontSize: '11px', color: pulseScore > 75 ? 'var(--danger)' : 'var(--success)', fontWeight: 'bold', marginBottom: '4px' }}>{pulseScore > 75 ? 'CRITICAL' : 'OPTIMAL'}</span>
                    </div>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginTop: '8px' }}>
                        <span style={{ fontSize: '10px', color: 'var(--text-muted)' }}>MOOD:</span>
                        <div style={{ flex: 1, height: '4px', background: 'var(--bg-elevated)', borderRadius: '2px' }}>
                            <div style={{ width: `${crowdMood}%`, height: '100%', background: crowdMood > 60 ? 'var(--success)' : crowdMood > 40 ? 'var(--warning)' : 'var(--danger)', borderRadius: '2px', transition: '0.3s' }} />
                        </div>
                        <span style={{ fontSize: '10px', color: crowdMood > 60 ? 'var(--success)' : 'var(--warning)' }}>{crowdMood > 60 ? 'Relaxed' : crowdMood > 40 ? 'Busy' : 'Stressful'}</span>
                    </div>
                </div>
            </div>
            {lowCongestionAreas.length > 0 && (
                <motion.div initial={{ opacity: 0, y: -10 }} animate={{ opacity: 1, y: 0 }} className="glass-card" style={{ background: 'rgba(0,255,136,0.08)', borderColor: 'rgba(0,255,136,0.2)', marginBottom: '15px', padding: '12px' }}>
                    <p style={{ fontSize: '10px', color: 'var(--success)', fontWeight: 'bold', marginBottom: '8px' }}>LOW CONGESTION AREAS</p>
                    <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
                        {lowCongestionAreas.slice(0, 3).map((area, i) => <span key={i} className="badge success">{area.name}</span>)}
                    </div>
                </motion.div>
            )}
            {predictedBottlenecks.length > 0 && (
                <motion.div initial={{ opacity: 0, y: -10 }} animate={{ opacity: 1, y: 0 }} className="glass-card" style={{ background: 'rgba(255,204,0,0.08)', borderColor: 'rgba(255,204,0,0.2)', marginBottom: '15px', padding: '12px' }}>
                    <p style={{ fontSize: '10px', color: 'var(--warning)', fontWeight: 'bold', marginBottom: '8px' }}>PREDICTED BOTTLENECKS</p>
                    {predictedBottlenecks.slice(0, 2).map((b, i) => (
                        <div key={i} style={{ display: 'flex', justifyContent: 'space-between', fontSize: '11px' }}>
                            <span style={{ color: 'var(--text-secondary)' }}>{b.zone}</span>
                            <span style={{ color: 'var(--warning)' }}>in {b.eta_minutes} min</span>
                        </div>
                    ))}
                </motion.div>
            )}
            <div style={{ marginBottom: '15px' }}>
                {smartRecommendation ? (
                    <motion.div key={smartRecommendation.recommendation_type} initial={{ opacity: 0, x: 20 }} animate={{ opacity: 1, x: 0 }} className="glass-card" style={{ background: 'rgba(0,242,255,0.1)', borderColor: 'var(--primary)' }}>
                        <CharacterAnim state="walking" />
                        <div style={{ flex: 1 }}>
                            <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '4px' }}>
                                <h4 style={{ color: 'var(--success)', fontSize: '14px', fontWeight: 'bold' }}>AI: LEAVE NOW</h4>
                                {smartRecommendation.reward_points && <span className="badge info">+{smartRecommendation.reward_points} XP</span>}
                            </div>
                            <p style={{ fontSize: '12px', color: 'var(--text-secondary)' }}>{smartRecommendation.message}</p>
                        </div>
                        <ArrowRight color="var(--text-muted)" size={20} />
                    </motion.div>
                ) : (
                    <div className="glass-card" style={{ textAlign: 'center', padding: '20px', cursor: 'pointer', border: '1px dashed var(--border-glass)' }} onClick={fetchSmartRecommendation}>
                        <Zap color="var(--primary)" size={24} style={{ marginBottom: '8px' }} />
                        <p style={{ fontSize: '12px', color: 'var(--text-muted)' }}>{loading ? 'Analyzing...' : 'Tap for Smart Recommendation'}</p>
                    </div>
                )}
            </div>
            <section className="glass-card" style={{ marginBottom: '15px', padding: '5px' }}>
                <div style={{ padding: '10px 15px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <span style={{ fontSize: '12px', fontWeight: 'bold' }}>Digital Twin Lite</span>
                    <button onClick={() => setIsPredictive(!isPredictive)} style={{ background: isPredictive ? 'var(--future)' : '#1a1a2e', border: '1px solid var(--future)', color: isPredictive ? '#fff' : 'var(--future)', borderRadius: '10px', padding: '5px 12px', fontSize: '9px', fontWeight: 'bold', cursor: 'pointer' }}>
                        {isPredictive ? 'PREDICTIVE MODE' : 'LIVE'}
                    </button>
                </div>
                <DigitalTwinSim isPredictiveMode={isPredictive} scenario={scenario} accessibilityMode={accessibilityMode} />
            </section>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '10px', marginBottom: '20px' }}>
                <div className="glass-card" onClick={() => triggerModal('Queue IQ', `Best Option: ${queueData.recommended_facility.name} (${queueData.recommended_facility.current_wait_minutes} min)\nSavings: ${queueData.savings_minutes} mins`, 'info')} style={{ textAlign: 'center', padding: '15px', cursor: 'pointer' }}>
                    <Clock color="var(--primary)" size={20} style={{ margin: '0 auto 8px' }} />
                    <p style={{ fontSize: '9px', color: 'var(--text-muted)', fontWeight: 'bold' }}>QUEUE IQ</p>
                    <h4 style={{ fontSize: '16px' }}>{queueData.recommended_facility.current_wait_minutes} min</h4>
                </div>
                <div className="glass-card" onClick={() => triggerModal('Group Sync', "Group The Robinsons: All members tracked. Meeting at Gate C in 8 mins.", 'info')} style={{ textAlign: 'center', padding: '15px', cursor: 'pointer' }}>
                    <GroupIcon color="var(--secondary)" size={20} style={{ margin: '0 auto 8px' }} />
                    <p style={{ fontSize: '9px', color: 'var(--text-muted)', fontWeight: 'bold' }}>GROUP</p>
                    <h4 style={{ fontSize: '16px' }}>On Track</h4>
                </div>
                <div className="glass-card" onClick={() => triggerModal('Exit Planner', `Recommended: ${exitPlan.recommended_exit}\nStagger: ${exitPlan.stagger_time}`, 'info')} style={{ textAlign: 'center', padding: '15px', cursor: 'pointer' }}>
                    <Car color="var(--future)" size={20} style={{ margin: '0 auto 8px' }} />
                    <p style={{ fontSize: '9px', color: 'var(--text-muted)', fontWeight: 'bold' }}>EXIT PLAN</p>
                    <h4 style={{ fontSize: '16px' }}>Ready</h4>
                </div>
            </div>
        </div>
    );

    const renderSeat = () => (
        <div>
            <div className="glass-card" style={{ marginBottom: '15px' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '16px' }}>
                    <Ticket color="var(--primary)" size={24} />
                    <div>
                        <h3 style={{ fontSize: '18px', fontWeight: 'bold' }}>Your Seat</h3>
                        <p style={{ fontSize: '12px', color: 'var(--text-muted)' }}>Section {seatInfo.section} - Row {seatInfo.row} - Seat {seatInfo.seat}</p>
                    </div>
                </div>
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '10px' }}>
                    <div style={{ padding: '12px', background: 'var(--bg-elevated)', borderRadius: '12px', textAlign: 'center' }}>
                        <MapPin color="var(--primary)" size={16} style={{ marginBottom: '4px' }} />
                        <p style={{ fontSize: '10px', color: 'var(--text-muted)' }}>Nearest Gate</p>
                        <p style={{ fontSize: '14px', fontWeight: 'bold' }}>{seatInfo.nearest_gate}</p>
                    </div>
                    <div style={{ padding: '12px', background: 'var(--bg-elevated)', borderRadius: '12px', textAlign: 'center' }}>
                        <Phone color="var(--success)" size={16} style={{ marginBottom: '4px' }} />
                        <p style={{ fontSize: '10px', color: 'var(--text-muted)' }}>Best Exit</p>
                        <p style={{ fontSize: '14px', fontWeight: 'bold' }}>{seatInfo.best_exit}</p>
                    </div>
                </div>
            </div>
            <div className="glass-card" style={{ marginBottom: '15px' }}>
                <h4 style={{ fontSize: '14px', marginBottom: '12px' }}>Nearest Facilities</h4>
                <div style={{ display: 'flex', justifyContent: 'space-between', padding: '10px', background: 'var(--bg-elevated)', borderRadius: '10px', marginBottom: '8px' }}>
                    <span style={{ fontSize: '12px' }}>{seatInfo.nearest_restroom}</span>
                    <span className="badge success">2 min</span>
                </div>
                <div style={{ display: 'flex', justifyContent: 'space-between', padding: '10px', background: 'var(--bg-elevated)', borderRadius: '10px' }}>
                    <span style={{ fontSize: '12px' }}>{seatInfo.nearest_food}</span>
                    <span className="badge warning">5 min</span>
                </div>
            </div>
            <div className="glass-card">
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                        <Accessibility color={accessibilityMode ? 'var(--future)' : 'var(--text-muted)'} size={24} />
                        <div>
                            <h4 style={{ fontSize: '14px' }}>Accessibility Mode</h4>
                            <p style={{ fontSize: '10px', color: 'var(--text-muted)' }}>Step-free routes</p>
                        </div>
                    </div>
                    <button onClick={() => setAccessibilityMode(!accessibilityMode)} style={{ width: '50px', height: '28px', borderRadius: '14px', background: accessibilityMode ? 'var(--future)' : 'var(--bg-elevated)', border: 'none', cursor: 'pointer', position: 'relative' }}>
                        <div style={{ width: '22px', height: '22px', borderRadius: '50%', background: '#fff', position: 'absolute', top: '3px', left: accessibilityMode ? '25px' : '3px', transition: '0.3s' }} />
                    </button>
                </div>
            </div>
        </div>
    );

    const renderFood = () => (
        <div>
            <div className="glass-card" style={{ marginBottom: '15px' }}>
                <h3 style={{ fontSize: '16px', marginBottom: '12px' }}>Predictive Food Ordering</h3>
                <p style={{ fontSize: '11px', color: 'var(--text-muted)', marginBottom: '16px' }}>Order now to skip the queue!</p>
                {foodPredictions.map((food, i) => (
                    <div key={i} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '12px', background: 'var(--bg-elevated)', borderRadius: '10px', marginBottom: '8px' }}>
                        <div>
                            <p style={{ fontSize: '13px', fontWeight: 'bold' }}>{food.stall_name}</p>
                            <p style={{ fontSize: '10px', color: 'var(--text-muted)' }}>{food.current_wait}min - {food.predicted_wait_at_arrival}min</p>
                        </div>
                        <span className="badge success">Save {food.savings_if_order_now}min</span>
                    </div>
                ))}
            </div>
        </div>
    );

    const renderSOS = () => (
        <div>
            <div className="glass-card" style={{ marginBottom: '15px', borderColor: 'rgba(255,0,85,0.3)' }}>
                <h3 style={{ fontSize: '16px', marginBottom: '12px', color: 'var(--danger)' }}>Lost Person Assistance</h3>
                <button className="neon-button" style={{ width: '100%', background: 'var(--danger)', marginBottom: '12px' }} onClick={() => triggerModal('SOS Activated', 'Staff notified. Help in 3-5 mins.', 'danger')}>ACTIVATE SOS</button>
                <button className="neon-button" style={{ width: '100%', background: 'var(--secondary)' }} onClick={() => triggerModal('Meet Me Here', 'Safe zone created.', 'success')}>CREATE MEET ME HERE</button>
            </div>
            <div className="glass-card">
                <h4 style={{ fontSize: '14px', marginBottom: '12px' }}>Nearby Staff</h4>
                <div style={{ display: 'flex', alignItems: 'center', gap: '12px', padding: '12px', background: 'var(--bg-elevated)', borderRadius: '12px' }}>
                    <div style={{ width: '36px', height: '36px', borderRadius: '50%', background: 'var(--primary)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '12px', fontWeight: 'bold' }}>S1</div>
                    <div style={{ flex: 1 }}>
                        <p style={{ fontSize: '12px', fontWeight: 'bold' }}>Security Officer</p>
                        <p style={{ fontSize: '10px', color: 'var(--text-muted)' }}>50m away - 2 min</p>
                    </div>
                    <Phone color="var(--primary)" size={16} />
                </div>
            </div>
        </div>
    );

    const renderRewards = () => (
        <div>
            <div className="glass-card" style={{ marginBottom: '15px', textAlign: 'center' }}>
                <Star color="var(--warning)" size={40} style={{ marginBottom: '12px' }} />
                <h2 style={{ fontSize: '48px', fontWeight: '900' }}>{points}</h2>
                <p style={{ color: 'var(--text-muted)', marginBottom: '8px' }}>Reward Points</p>
                <span className="badge warning">GOLD TIER</span>
            </div>
            <div className="glass-card">
                <h4 style={{ fontSize: '14px', marginBottom: '12px' }}>Recent Rewards</h4>
                {[{ action: 'AI Route Adopted', points: 50 }, { action: 'Queue Hopping', points: 25 }, { action: 'Low Crowd Route', points: 30 }].map((item, i) => (
                    <div key={i} style={{ display: 'flex', alignItems: 'center', gap: '12px', padding: '12px', background: 'var(--bg-elevated)', borderRadius: '12px', marginBottom: '8px' }}>
                        <CheckCircle color="var(--success)" size={20} />
                        <div style={{ flex: 1 }}>
                            <p style={{ fontSize: '12px', fontWeight: 'bold' }}>{item.action}</p>
                        </div>
                        <span style={{ color: 'var(--success)', fontWeight: 'bold' }}>+{item.points}</span>
                    </div>
                ))}
            </div>
        </div>
    );

    return (
        <div style={{ maxWidth: '440px', margin: '0 auto', background: 'var(--bg-dark)', minHeight: '100vh', paddingBottom: '120px' }}>
            <header style={{ padding: '20px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <div>
                    <h1 style={{ fontSize: '24px', fontWeight: '900', color: 'var(--primary)' }}>STADIUM AI</h1>
                    <p style={{ color: 'var(--text-muted)', fontSize: '10px' }}>SEC {seatInfo.section} - ROW {seatInfo.row} {accessibilityMode ? 'A11Y' : ''}</p>
                </div>
                <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '4px', fontSize: '10px', color: crowdConnected ? 'var(--success)' : 'var(--danger)' }}>
                        <Wifi size={12} />{crowdConnected ? 'LIVE' : 'OFFLINE'}
                    </div>
                    <motion.div whileTap={{ scale: 0.9 }} onClick={() => setAccessibilityMode(!accessibilityMode)} style={{ background: accessibilityMode ? 'var(--future)' : 'var(--bg-elevated)', padding: '10px', borderRadius: '12px', cursor: 'pointer' }}>
                        <Accessibility size={18} color="#fff" />
                    </motion.div>
                </div>
            </header>
            <main style={{ padding: '0 15px' }}>
                {activeTab === 'home' && renderHome()}
                {activeTab === 'seat' && renderSeat()}
                {activeTab === 'food' && renderFood()}
                {activeTab === 'sos' && renderSOS()}
                {activeTab === 'rewards' && renderRewards()}
            </main>
            <nav className="bottom-nav">
                <div className={`bottom-nav-item ${activeTab === 'home' ? 'active' : ''}`} onClick={() => setActiveTab('home')}><MapPin size={20} /><span>Home</span></div>
                <div className={`bottom-nav-item ${activeTab === 'seat' ? 'active' : ''}`} onClick={() => setActiveTab('seat')}><Ticket size={20} /><span>Seat</span></div>
                <div className="bottom-nav-item fab" onClick={() => setShowVoice(true)}><Mic size={24} color="#000" /></div>
                <div className={`bottom-nav-item ${activeTab === 'food' ? 'active' : ''}`} onClick={() => setActiveTab('food')}><Utensils size={20} /><span>Food</span></div>
                <div className={`bottom-nav-item ${activeTab === 'sos' ? 'active' : ''}`} onClick={() => setActiveTab('sos')}><Phone size={20} /><span>SOS</span></div>
            </nav>
            <AnimatePresence>
                {customModal.show && (
                    <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="modal-overlay" onClick={() => setCustomModal({ show: false })}>
                        <motion.div initial={{ scale: 0.9 }} animate={{ scale: 1 }} className="modal-content" onClick={e => e.stopPropagation()}>
                            <div style={{ textAlign: 'center', marginBottom: '20px' }}>
                                {customModal.type === 'success' && <CheckCircle color="var(--success)" size={40} />}
                                {customModal.type === 'danger' && <AlertTriangle color="var(--danger)" size={40} />}
                                {customModal.type === 'info' && <Info color="var(--primary)" size={40} />}
                            </div>
                            <h3 style={{ textAlign: 'center', marginBottom: '10px' }}>{customModal.title}</h3>
                            <p style={{ textAlign: 'center', fontSize: '13px', color: 'var(--text-muted)', whiteSpace: 'pre-line' }}>{customModal.msg}</p>
                            <button className="neon-button" style={{ width: '100%', marginTop: '20px' }} onClick={() => setCustomModal({ show: false })}>Close</button>
                        </motion.div>
                    </motion.div>
                )}
            </AnimatePresence>
            <AnimatePresence>
                {showVoice && (
                    <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} style={{ position: 'fixed', inset: 0, zIndex: 2000 }}>
                        <div style={{ position: 'absolute', inset: 0, background: 'rgba(5,6,20,0.95)' }} onClick={() => setShowVoice(false)} />
                        <motion.div initial={{ y: 300 }} animate={{ y: 0 }} style={{ position: 'absolute', bottom: 0, left: 0, right: 0, background: '#0a0b1e', borderRadius: '30px 30px 0 0', padding: '30px' }}>
                            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
                                <h2 style={{ fontSize: '18px', color: '#fff' }}>Stadium Assistant</h2>
                                <X color="var(--text-muted)" size={24} style={{ cursor: 'pointer' }} onClick={() => setShowVoice(false)} />
                            </div>
                            <textarea placeholder="Ask: Where is the nearest empty restroom?" value={voiceQuery} onChange={(e) => setVoiceQuery(e.target.value)} rows={3} style={{ width: '100%', background: 'rgba(255,255,255,0.05)', border: '1px solid var(--border-glass)', borderRadius: '16px', padding: '16px', color: '#fff', fontSize: '14px', outline: 'none', resize: 'none' }} />
                            <button className="neon-button" style={{ width: '100%', marginTop: '16px', padding: '16px' }} onClick={handleVoiceAI}>Ask AI Assistant</button>
                            {voiceResponse && (
                                <div className="glass-card" style={{ marginTop: '16px', padding: '16px' }}>
                                    <p style={{ fontSize: '13px', color: 'var(--primary)' }}>{voiceResponse}</p>
                                </div>
                            )}
                        </motion.div>
                    </motion.div>
                )}
            </AnimatePresence>
        </div>
    );
};

export default UserApp;
