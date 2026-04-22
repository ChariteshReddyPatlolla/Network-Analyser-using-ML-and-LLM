import React, { useState, useEffect } from 'react';
import { Activity, Wifi, BarChart3, Upload, ActivitySquare, AlertCircle, Zap, ShieldAlert, CheckCircle2, Download } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

import { cn } from './lib/utils';

// Helper component for UI
const Card = ({ children, className }) => (
  <div className={cn("bg-zinc-900/50 backdrop-blur-md border border-white/5 shadow-2xl rounded-2xl p-6", className)}>
    {children}
  </div>
);

const historyData = Array.from({ length: 10 }).map((_, i) => ({
  time: `10:${i}0`,
  latency: Math.floor(Math.random() * 50) + 10,
  bandwidth: Math.floor(Math.random() * 100) + 200,
}));

export default function App() {
  const [activeTab, setActiveTab] = useState('Dashboard');
  const [fetchingRealData, setFetchingRealData] = useState(false);
  const [formData, setFormData] = useState({
    Latency: 25,
    Bandwidth: 150,
    PacketLoss: 0.5,
    Jitter: 5,
    Throughput: 140,
    SignalStrength: -65,
    NetworkType: '5G'
  });

  const [loading, setLoading] = useState(false);
  const [prediction, setPrediction] = useState(null);
  const [analysis, setAnalysis] = useState(null);
  const [error, setError] = useState(null);

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: name === 'NetworkType' ? value : parseFloat(value) || 0
    }));
  };

  const fetchRealData = async () => {
    setFetchingRealData(true);
    setError(null);
    try {
      const res = await fetch('http://localhost:8000/api/realtime_data');
      if (!res.ok) throw new Error("Failed to fetch real PC data");
      const data = await res.json();
      setFormData(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setFetchingRealData(false);
    }
  };

  const handleAnalyze = async () => {
    setLoading(true);
    setError(null);
    setPrediction(null);
    setAnalysis(null);
    setActiveTab('Insights'); // Switch to insights tab on analysis
    
    try {
      // 1. Get Prediction
      const predRes = await fetch('http://localhost:8000/api/predict', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(formData),
      });
      
      if (!predRes.ok) throw new Error("Failed to get prediction");
      const predData = await predRes.json();
      setPrediction(predData);

      // 2. Get Analysis
      const analysisRes = await fetch('http://localhost:8000/api/analyze', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(formData),
      });

      if (!analysisRes.ok) throw new Error("Failed to get analysis");
      const analysisData = await analysisRes.json();
      setAnalysis(analysisData.insights);

    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const getStatusColor = (status) => {
    if (status === 'Good') return 'text-emerald-400 bg-emerald-400/10 border-emerald-400/20';
    if (status === 'Moderate') return 'text-amber-400 bg-amber-400/10 border-amber-400/20';
    return 'text-rose-400 bg-rose-400/10 border-rose-400/20';
  };

  const getStatusIcon = (status) => {
    if (status === 'Good') return <CheckCircle2 className="w-6 h-6 text-emerald-400" />;
    if (status === 'Moderate') return <AlertCircle className="w-6 h-6 text-amber-400" />;
    return <ShieldAlert className="w-6 h-6 text-rose-400" />;
  };

  const navItems = [
    { icon: Activity, label: 'Dashboard' },
    { icon: Upload, label: 'Upload Data' },
    { icon: BarChart3, label: 'Insights' }
  ];

  return (
    <div className="flex h-screen bg-black text-zinc-100 overflow-hidden font-sans">
      
      {/* Sidebar */}
      <div className="w-64 bg-zinc-950 border-r border-white/5 p-4 flex flex-col hidden md:flex">
        <div className="flex items-center gap-3 px-2 mb-10">
          <div className="w-8 h-8 rounded-lg bg-blue-600 flex items-center justify-center">
            <ActivitySquare className="w-5 h-5 text-white" />
          </div>
          <span className="font-bold text-lg tracking-tight">NetIntel</span>
        </div>
        
        <nav className="flex-1 space-y-2">
          {navItems.map((item, idx) => (
            <button 
              key={idx} 
              onClick={() => setActiveTab(item.label)}
              className={cn(
                "w-full flex items-center gap-3 px-4 py-3 rounded-xl transition-all duration-200",
                activeTab === item.label ? "bg-white/10 text-white" : "text-zinc-400 hover:bg-white/5 hover:text-white"
              )}>
              <item.icon className="w-5 h-5" />
              <span className="font-medium">{item.label}</span>
            </button>
          ))}
        </nav>
      </div>

      {/* Main Content */}
      <div className="flex-1 flex flex-col h-full overflow-y-auto relative">
        <div className="absolute top-0 left-1/2 -translate-x-1/2 w-[800px] h-[400px] bg-blue-600/20 rounded-full blur-[120px] pointer-events-none" />

        {/* Top Navbar */}
        <header className="h-20 flex items-center justify-between px-8 z-10 shrink-0">
          <div>
            <h1 className="text-2xl font-bold">Network Intelligence</h1>
            <p className="text-sm text-zinc-400">Live analytics and optimization</p>
          </div>
          <div className="flex items-center gap-4">
            <div className="flex items-center gap-2 px-3 py-1.5 rounded-full bg-emerald-500/10 border border-emerald-500/20 text-emerald-400 text-sm font-medium">
              <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse" />
              System Active
            </div>
          </div>
        </header>

        {/* Dashboard Content */}
        <main className="p-8 z-10 max-w-7xl mx-auto w-full flex-1">
          <AnimatePresence mode="wait">
            
            {activeTab === 'Dashboard' && (
              <motion.div key="dashboard" initial={{ opacity: 0, x: -20 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: 20 }} className="space-y-8">
                {/* Metrics Overview */}
                <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
                  {[
                    { label: 'Current Latency', value: `${formData.Latency}ms`, icon: Activity, trend: 'Live', positive: formData.Latency < 50 },
                    { label: 'Bandwidth', value: `${formData.Bandwidth} Mbps`, icon: Wifi, trend: 'Live', positive: formData.Bandwidth > 50 },
                    { label: 'Packet Loss', value: `${formData.PacketLoss}%`, icon: AlertCircle, trend: 'Live', positive: formData.PacketLoss < 1 },
                    { label: 'Throughput', value: `${formData.Throughput} Mbps`, icon: Zap, trend: 'Live', positive: formData.Throughput > 20 },
                  ].map((metric, idx) => (
                    <Card key={idx} className="p-5">
                      <div className="flex items-center justify-between mb-4">
                        <div className="w-10 h-10 rounded-lg bg-blue-500/10 flex items-center justify-center">
                          <metric.icon className="w-5 h-5 text-blue-400" />
                        </div>
                        <span className={cn("text-sm font-medium", metric.positive ? "text-emerald-400" : "text-amber-400")}>
                          {metric.trend}
                        </span>
                      </div>
                      <h3 className="text-3xl font-bold mb-1">{metric.value}</h3>
                      <p className="text-sm text-zinc-400">{metric.label}</p>
                    </Card>
                  ))}
                </div>

                <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
                  <div className="lg:col-span-1 space-y-4">
                    <Card>
                      <h3 className="text-lg font-semibold mb-4 flex items-center justify-between">
                        <span>Network Parameters</span>
                        <button 
                          onClick={fetchRealData} 
                          disabled={fetchingRealData}
                          className="p-2 rounded-lg bg-blue-600/20 hover:bg-blue-600/30 text-blue-400 transition-colors"
                          title="Fetch real PC network data"
                        >
                          <Download className={cn("w-4 h-4", fetchingRealData && "animate-bounce")} />
                        </button>
                      </h3>
                      <div className="space-y-4">
                        <div>
                          <label className="text-xs text-zinc-400 mb-1 block">Network Type</label>
                          <select 
                            name="NetworkType" 
                            value={formData.NetworkType}
                            onChange={handleInputChange}
                            className="w-full bg-black/50 border border-white/10 rounded-lg p-2.5 text-sm focus:border-blue-500 outline-none transition-colors"
                          >
                            <option value="5G">5G Network</option>
                            <option value="4G">4G Network</option>
                            <option value="WiFi">WiFi</option>
                            <option value="Ethernet">Ethernet</option>
                          </select>
                        </div>
                        
                        {['Latency', 'Bandwidth', 'PacketLoss', 'Jitter', 'Throughput', 'SignalStrength'].map(field => (
                          <div key={field}>
                            <div className="flex justify-between text-xs mb-1">
                              <span className="text-zinc-400">{field}</span>
                              <span className="text-blue-400">{formData[field]}</span>
                            </div>
                            <input 
                              type="range" 
                              name={field}
                              min={field === 'SignalStrength' ? -100 : 0}
                              max={field === 'Bandwidth' || field === 'Throughput' ? 1000 : field === 'SignalStrength' ? -30 : 100}
                              step={field === 'PacketLoss' ? 0.1 : 1}
                              value={formData[field]}
                              onChange={handleInputChange}
                              className="w-full accent-blue-500 h-1.5 bg-zinc-800 rounded-full appearance-none cursor-pointer"
                            />
                          </div>
                        ))}

                        <button 
                          onClick={handleAnalyze}
                          disabled={loading}
                          className="w-full mt-6 bg-blue-600 hover:bg-blue-700 text-white font-medium py-3 rounded-xl transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed flex justify-center items-center gap-2"
                        >
                          {loading ? (
                            <span className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                          ) : (
                            <>
                              <ActivitySquare className="w-5 h-5" />
                              Analyze Network
                            </>
                          )}
                        </button>
                      </div>
                    </Card>
                  </div>
                  <div className="lg:col-span-2">
                    <Card className="h-full flex flex-col">
                      <h3 className="text-lg font-semibold mb-4">Live Performance Trend</h3>
                      <div className="flex-1 w-full min-h-[300px]">
                        <ResponsiveContainer width="100%" height="100%">
                          <AreaChart data={historyData}>
                            <defs>
                              <linearGradient id="colorLatency" x1="0" y1="0" x2="0" y2="1">
                                <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.3}/>
                                <stop offset="95%" stopColor="#3b82f6" stopOpacity={0}/>
                              </linearGradient>
                            </defs>
                            <CartesianGrid strokeDasharray="3 3" stroke="#ffffff10" vertical={false} />
                            <XAxis dataKey="time" stroke="#ffffff50" fontSize={12} tickLine={false} axisLine={false} />
                            <YAxis stroke="#ffffff50" fontSize={12} tickLine={false} axisLine={false} />
                            <Tooltip 
                              contentStyle={{ backgroundColor: '#18181b', border: '1px solid #ffffff10', borderRadius: '8px' }}
                              itemStyle={{ color: '#fff' }}
                            />
                            <Area type="monotone" dataKey="latency" stroke="#3b82f6" strokeWidth={2} fillOpacity={1} fill="url(#colorLatency)" />
                          </AreaChart>
                        </ResponsiveContainer>
                      </div>
                    </Card>
                  </div>
                </div>
              </motion.div>
            )}

            {activeTab === 'Insights' && (
              <motion.div key="insights" initial={{ opacity: 0, x: -20 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: 20 }} className="space-y-8">
                {error && (
                   <Card className="border-rose-500/50 bg-rose-500/10 text-rose-200">
                      <AlertCircle className="w-5 h-5 mb-2 inline-block mr-2" />
                      {error}
                   </Card>
                )}
                
                {loading ? (
                  <div className="h-full flex flex-col items-center justify-center text-center p-12">
                    <div className="relative w-24 h-24 mb-8">
                      <div className="absolute inset-0 border-4 border-blue-500/20 rounded-full"></div>
                      <div className="absolute inset-0 border-4 border-blue-500 rounded-full border-t-transparent animate-spin"></div>
                      <div className="absolute inset-0 flex items-center justify-center">
                        <Zap className="w-8 h-8 text-blue-400 animate-pulse" />
                      </div>
                    </div>
                    <h3 className="text-2xl font-bold mb-3 bg-clip-text text-transparent bg-gradient-to-r from-blue-400 to-purple-500">
                      LLM is analyzing your traffic...
                    </h3>
                    <p className="max-w-md text-zinc-400">
                      Please wait while Ollama processes your live network metrics to generate intelligent optimization suggestions. This may take a minute.
                    </p>
                  </div>
                ) : prediction ? (
                  <>
                    <div className="grid grid-cols-2 gap-4 mb-8">
                      <Card className={cn("border flex items-center gap-4", getStatusColor(prediction.status))}>
                         <div className="p-3 rounded-xl bg-white/5">
                           {getStatusIcon(prediction.status)}
                         </div>
                         <div>
                           <p className="text-sm opacity-80">Network Status</p>
                           <h2 className="text-2xl font-bold">{prediction.status}</h2>
                         </div>
                      </Card>
                      
                      <Card className="flex items-center gap-4">
                         <div className="p-3 rounded-xl bg-blue-500/10">
                           <Activity className="w-6 h-6 text-blue-400" />
                         </div>
                         <div>
                           <p className="text-sm text-zinc-400">AI Confidence</p>
                           <h2 className="text-2xl font-bold text-white">{prediction.confidence.toFixed(1)}%</h2>
                         </div>
                      </Card>
                    </div>

                    <Card className="relative overflow-hidden">
                      <div className="absolute top-0 left-0 w-1 h-full bg-gradient-to-b from-blue-500 to-purple-500" />
                      <h3 className="text-lg font-semibold mb-4 flex items-center gap-2">
                        <Zap className="w-5 h-5 text-purple-400" />
                        AI Network Insights
                      </h3>
                      
                      <div className="prose prose-invert max-w-none">
                        {analysis ? (
                           <div className="space-y-4 text-zinc-300 whitespace-pre-wrap leading-relaxed bg-black/30 p-6 rounded-xl border border-white/5 shadow-inner">
                             {analysis}
                           </div>
                        ) : (
                          <div className="flex items-center gap-3 text-zinc-500 p-4">
                            <span className="w-2 h-2 rounded-full bg-zinc-600 animate-bounce" />
                            <span className="w-2 h-2 rounded-full bg-zinc-600 animate-bounce delay-75" />
                            <span className="w-2 h-2 rounded-full bg-zinc-600 animate-bounce delay-150" />
                            <span className="ml-2 text-sm">Generating intelligent insights using Ollama 3...</span>
                          </div>
                        )}
                      </div>
                    </Card>
                  </>
                ) : (
                   <div className="h-full flex flex-col items-center justify-center text-center opacity-50 p-12">
                      <div className="w-20 h-20 rounded-2xl bg-white/5 border border-white/10 flex items-center justify-center mb-6 shadow-2xl">
                        <BarChart3 className="w-10 h-10 text-zinc-400" />
                      </div>
                      <h3 className="text-xl font-medium mb-2">No Analysis Available</h3>
                      <p className="max-w-md text-zinc-400">Go to the Dashboard, configure parameters or fetch real data, and click Analyze Network to generate insights.</p>
                      <button onClick={() => setActiveTab('Dashboard')} className="mt-6 px-4 py-2 bg-blue-600 text-white rounded-lg transition-colors hover:bg-blue-700">Go to Dashboard</button>
                   </div>
                )}
              </motion.div>
            )}

            {activeTab === 'Upload Data' && (
              <motion.div key="upload" initial={{ opacity: 0, x: -20 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: 20 }} className="h-full flex flex-col items-center justify-center">
                 <Card className="max-w-md w-full text-center p-12 border-dashed border-2 border-zinc-700 bg-transparent">
                   <Upload className="w-12 h-12 text-zinc-500 mx-auto mb-4" />
                   <h3 className="text-xl font-medium mb-2">Upload Dataset</h3>
                   <p className="text-sm text-zinc-400 mb-6">Drag and drop your network KPI CSV file here to perform batch analysis.</p>
                   <button className="px-6 py-2 bg-zinc-800 hover:bg-zinc-700 rounded-lg text-sm font-medium transition-colors">
                     Browse Files
                   </button>
                 </Card>
              </motion.div>
            )}
            
          </AnimatePresence>
        </main>
      </div>
    </div>
  );
}
