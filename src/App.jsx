import React, { useState, useEffect, useRef, useCallback } from 'react';
import {
  Mic,
  TrendingUp,
  TrendingDown,
  ChevronRight,
  Bell,
  User,
  Home,
  BarChart2,
  ClipboardList,
  Volume2,
  X,
  CheckCircle2,
  AlertTriangle,
  CloudSun,
  Send,
  Loader2,
  Wifi,
  WifiOff,
  Leaf,
  Thermometer,
  Droplets,
  MapPin,
  Satellite,
  ShieldCheck,
  MicOff,
  StopCircle,
} from 'lucide-react';

// ─── CONFIG ────────────────────────────────────────────────────────────────
const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';
const APP_NAME = "शेतमित्र AI";
const SLOGAN = "Built by Farmers. Powered by AI.";
const LANGUAGES = { MAR: "मराठी", HIN: "हिंदी" };

// ─── SVG LOGO ───────────────────────────────────────────────────────────────
const Logo = ({ className = "w-12 h-12" }) => (
  <svg viewBox="0 0 200 200" className={className} xmlns="http://www.w3.org/2000/svg">
    <path d="M40 140 Q100 110 160 140 L160 170 L40 170 Z" fill="#1a5d2c" />
    <path d="M20 150 Q100 120 180 150 L180 180 L20 180 Z" fill="#2e7d32" />
    <circle cx="100" cy="90" r="25" fill="#f37021" />
    <g stroke="#f37021" strokeWidth="3">
      <line x1="100" y1="55" x2="100" y2="45" />
      <line x1="130" y1="65" x2="140" y2="55" />
      <line x1="70" y1="65" x2="60" y2="55" />
      <line x1="145" y1="90" x2="155" y2="90" />
      <line x1="55" y1="90" x2="45" y2="90" />
    </g>
    <g transform="translate(40, 70) scale(0.6)">
      <circle cx="50" cy="80" r="40" fill="#ffdbac" />
      <path d="M35 95 Q50 105 65 95" fill="none" stroke="#333" strokeWidth="4" />
      <path d="M15 55 Q50 30 85 55 L85 65 L15 65 Z" fill="white" stroke="#ccc" strokeWidth="1" />
      <path d="M10 80 Q10 40 50 40 Q90 40 90 80" fill="none" stroke="#333" strokeWidth="6" />
      <circle cx="10" cy="85" r="8" fill="#333" />
      <circle cx="90" cy="85" r="8" fill="#333" />
      <path d="M10 85 Q30 110 45 105" fill="none" stroke="#333" strokeWidth="3" />
      <path d="M20 120 L80 120 L90 160 L10 160 Z" fill="#f37021" />
    </g>
    <g transform="translate(140, 50) scale(0.5)" fill="#333">
      <rect x="0" y="10" width="40" height="5" rx="2" />
      <circle cx="0" cy="12" r="6" />
      <circle cx="40" cy="12" r="6" />
    </g>
  </svg>
);

// ─── UTILITY COMPONENTS ─────────────────────────────────────────────────────
const StatusBadge = ({ trend }) => {
  if (trend === 'rising' || trend === 'up')
    return <div className="flex items-center text-green-700 bg-green-100 px-3 py-1 rounded-full text-xs font-bold"><TrendingUp size={14} className="mr-1" />वाढ</div>;
  if (trend === 'falling' || trend === 'down')
    return <div className="flex items-center text-red-600 bg-red-100 px-3 py-1 rounded-full text-xs font-bold"><TrendingDown size={14} className="mr-1" />घट</div>;
  return <div className="flex items-center text-orange-600 bg-orange-50 px-3 py-1 rounded-full text-xs font-bold">स्थिर</div>;
};

const NDVIBadge = ({ ndvi }) => {
  if (!ndvi) return null;
  const color = ndvi.health === 'excellent' ? 'text-green-700 bg-green-100'
    : ndvi.health === 'good' ? 'text-emerald-700 bg-emerald-100'
    : ndvi.health === 'fair' ? 'text-yellow-700 bg-yellow-100'
    : 'text-red-700 bg-red-100';
  return (
    <div className={`flex items-center gap-1 px-2 py-1 rounded-full text-xs font-bold ${color}`}>
      <Satellite size={11} />
      NDVI {ndvi.value} · {ndvi.health_marathi}
    </div>
  );
};

const WeatherBadge = ({ weather }) => {
  if (!weather) return null;
  return (
    <div className="flex items-center gap-3 bg-sky-50 border border-sky-100 rounded-xl px-3 py-2 text-xs">
      <span className="flex items-center gap-1 text-sky-700 font-bold">
        <Droplets size={13} />{weather.rainfall_mm}mm
      </span>
      <span className="flex items-center gap-1 text-orange-600 font-bold">
        <Thermometer size={13} />{weather.temperature_c}°C
      </span>
      <span className="text-slate-500 font-medium truncate">{weather.rain_risk?.split('(')[0]}</span>
    </div>
  );
};

const PulsingDot = ({ className = "bg-green-400" }) => (
  <span className="relative flex h-2.5 w-2.5">
    <span className={`animate-ping absolute inline-flex h-full w-full rounded-full opacity-75 ${className}`} />
    <span className={`relative inline-flex rounded-full h-2.5 w-2.5 ${className}`} />
  </span>
);

// ─── AUDIO PLAYER HOOK ──────────────────────────────────────────────────────
function useAudioPlayer() {
  const audioRef = useRef(null);
  const [isPlaying, setIsPlaying] = useState(false);

  const playAudio = useCallback((audio_b64, mime_type = 'audio/mpeg') => {
    if (!audio_b64) return;
    try {
      const byteCharacters = atob(audio_b64);
      const byteNumbers = Array.from(byteCharacters, c => c.charCodeAt(0));
      const byteArray = new Uint8Array(byteNumbers);
      const blob = new Blob([byteArray], { type: mime_type });
      const url = URL.createObjectURL(blob);

      if (audioRef.current) {
        audioRef.current.pause();
        URL.revokeObjectURL(audioRef.current.src);
      }

      const audio = new Audio(url);
      audioRef.current = audio;
      audio.onplay = () => setIsPlaying(true);
      audio.onended = () => { setIsPlaying(false); URL.revokeObjectURL(url); };
      audio.onerror = () => setIsPlaying(false);
      audio.play().catch(() => setIsPlaying(false));
    } catch (e) {
      console.warn('Audio playback error:', e);
    }
  }, []);

  const stopAudio = useCallback(() => {
    if (audioRef.current) {
      audioRef.current.pause();
      setIsPlaying(false);
    }
  }, []);

  return { playAudio, stopAudio, isPlaying };
}

// ─── MAIN APP ─────────────────────────────────────────────────────────────────
const App = () => {
  const [lang, setLang] = useState('MAR');
  const [activeTab, setActiveTab] = useState('home');
  const [location, setLocation] = useState('Nagpur');
  const [showNotification, setShowNotification] = useState(true);

  // Recording state
  const [isRecording, setIsRecording] = useState(false);
  const [recordingSeconds, setRecordingSeconds] = useState(0);
  const mediaRecorderRef = useRef(null);
  const audioChunksRef = useRef([]);
  const recordingTimerRef = useRef(null);

  // API state
  const [isLoading, setIsLoading] = useState(false);
  const [backendOnline, setBackendOnline] = useState(null);
  const [result, setResult] = useState(null);
  const [chatText, setChatText] = useState('');
  const [marketData, setMarketData] = useState([]);
  const [loadingMarket, setLoadingMarket] = useState(false);

  // Audio
  const { playAudio, stopAudio, isPlaying } = useAudioPlayer();

  // ── Backend health check ───────────────────────────────────────────────
  useEffect(() => {
    const check = async () => {
      try {
        const res = await fetch(`${API_URL}/health`, { signal: AbortSignal.timeout(3000) });
        setBackendOnline(res.ok);
      } catch {
        setBackendOnline(false);
      }
    };
    check();
    const interval = setInterval(check, 30000);
    return () => clearInterval(interval);
  }, []);

  // ── Load market data when market tab opens ────────────────────────────
  useEffect(() => {
    if (activeTab === 'market') {
      loadMarketData();
    }
  }, [activeTab, location]);

  const loadMarketData = async () => {
    setLoadingMarket(true);
    try {
      const res = await fetch(`${API_URL}/market?location=${encodeURIComponent(location)}`);
      const data = await res.json();
      if (data.success) setMarketData(data.market_data || []);
    } catch (e) {
      console.warn('Market data fetch failed:', e);
    } finally {
      setLoadingMarket(false);
    }
  };

  // ── Voice recording ───────────────────────────────────────────────────
  const startRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const mediaRecorder = new MediaRecorder(stream, {
        mimeType: MediaRecorder.isTypeSupported('audio/webm') ? 'audio/webm' : 'audio/ogg',
      });
      mediaRecorderRef.current = mediaRecorder;
      audioChunksRef.current = [];

      mediaRecorder.ondataavailable = (e) => {
        if (e.data.size > 0) audioChunksRef.current.push(e.data);
      };

      mediaRecorder.start(100);
      setIsRecording(true);
      setRecordingSeconds(0);

      // Timer
      recordingTimerRef.current = setInterval(() => {
        setRecordingSeconds(s => {
          if (s >= 29) { stopRecording(); return s; } // Max 30s
          return s + 1;
        });
      }, 1000);

    } catch (e) {
      console.warn('Microphone access denied:', e);
      // Fall back to text chat if no mic
      alert('Microphone not available. Please use the text input below.');
    }
  };

  const stopRecording = async () => {
    if (!mediaRecorderRef.current || !isRecording) return;
    clearInterval(recordingTimerRef.current);
    setIsRecording(false);

    const mediaRecorder = mediaRecorderRef.current;
    mediaRecorder.stop();
    mediaRecorder.stream.getTracks().forEach(t => t.stop());

    await new Promise(resolve => { mediaRecorder.onstop = resolve; });

    const audioBlob = new Blob(audioChunksRef.current, { type: 'audio/webm' });
    await sendVoiceQuery(audioBlob);
  };

  // ── API calls ────────────────────────────────────────────────────────
  const sendVoiceQuery = async (audioBlob) => {
    setIsLoading(true);
    setResult(null);
    try {
      const formData = new FormData();
      formData.append('audio', audioBlob, 'recording.webm');
      formData.append('lang', lang);
      formData.append('location', location);

      const res = await fetch(`${API_URL}/voice`, {
        method: 'POST',
        body: formData,
      });

      const data = await res.json();
      setResult(data);
      if (data.audio_b64) playAudio(data.audio_b64, data.mime_type);
    } catch (e) {
      console.error('Voice API error:', e);
      setResult({
        success: false,
        transcript: '',
        response: lang === 'MAR'
          ? 'माफ करा, सध्या सर्व्हर उपलब्ध नाही. कृपया थोड्या वेळाने पुन्हा प्रयत्न करा.'
          : 'क्षमा करें, सर्वर उपलब्ध नहीं है।',
        gis_data: {},
      });
    } finally {
      setIsLoading(false);
    }
  };

  const sendChatQuery = async (text = chatText) => {
    if (!text.trim()) return;
    setIsLoading(true);
    setResult(null);
    try {
      const res = await fetch(`${API_URL}/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text, lang, location, include_audio: true }),
      });
      const data = await res.json();
      setResult(data);
      if (data.audio_b64) playAudio(data.audio_b64, data.mime_type);
      setChatText('');
    } catch (e) {
      console.error('Chat API error:', e);
    } finally {
      setIsLoading(false);
    }
  };

  // Quick suggestion chips
  const SUGGESTIONS = lang === 'MAR'
    ? ['आजचे सोयाबीन भाव?', 'कोणते पीक लावू?', 'पाऊस कधी पडणार?', 'ट्रॅक्टर योजना?']
    : ['सोयाबीन का भाव?', 'कौन सी फसल लगाएं?', 'बारिश कब होगी?', 'ट्रैक्टर योजना?'];

  // ─── RENDER ────────────────────────────────────────────────────────────────
  return (
    <div className="flex flex-col h-screen bg-slate-50 font-sans text-slate-900 max-w-md mx-auto border-x border-slate-200 shadow-2xl overflow-hidden">

      {/* ── HEADER ─────────────────────────────────────────────────────── */}
      <header className="bg-[#1a5d2c] text-white p-4 pt-8 pb-6 flex flex-col gap-3 rounded-b-[2.5rem] shadow-lg relative z-10 border-b-4 border-[#f37021]">
        <div className="flex justify-between items-center">
          <div className="flex items-center gap-2">
            <div className="bg-white rounded-xl shadow-inner overflow-hidden flex items-center justify-center border-2 border-white">
              <Logo className="w-14 h-14" />
            </div>
            <div>
              <h1 className="text-2xl font-black tracking-tight leading-none drop-shadow-sm">{APP_NAME}</h1>
              <p className="text-[10px] text-orange-200 font-bold uppercase tracking-widest mt-1 opacity-90">{SLOGAN}</p>
            </div>
          </div>
          <div className="flex items-center gap-2">
            {/* Backend status indicator */}
            <div className="flex items-center gap-1 bg-white/10 px-2 py-1 rounded-lg">
              {backendOnline === null ? <Loader2 size={12} className="animate-spin" />
                : backendOnline ? <PulsingDot className="bg-green-400" />
                : <PulsingDot className="bg-red-400" />}
              <span className="text-[9px] font-bold opacity-80">
                {backendOnline === null ? 'CHECK' : backendOnline ? 'LIVE AI' : 'OFFLINE'}
              </span>
            </div>
            <button
              onClick={() => setLang(lang === 'MAR' ? 'HIN' : 'MAR')}
              className="bg-white/10 hover:bg-white/20 px-2 py-1.5 rounded-lg text-xs font-bold border border-white/20 transition-colors"
            >
              {LANGUAGES[lang]}
            </button>
            <div className="relative p-2 bg-white/10 rounded-full">
              <Bell size={20} />
              <span className="absolute top-1 right-1 bg-[#f37021] w-2.5 h-2.5 rounded-full border-2 border-[#1a5d2c]" />
            </div>
          </div>
        </div>

        {/* Location selector */}
        <div className="flex items-center gap-2 bg-white/10 rounded-xl px-3 py-2">
          <MapPin size={14} className="text-orange-200 shrink-0" />
          <input
            type="text"
            value={location}
            onChange={e => setLocation(e.target.value)}
            className="bg-transparent text-white text-sm font-bold placeholder-white/50 outline-none flex-1"
            placeholder="जिल्हा / District..."
          />
          <span className="text-[9px] text-white/50 font-bold">GIS</span>
        </div>
      </header>

      {/* ── WEATHER NOTIFICATION ───────────────────────────────────────── */}
      {showNotification && (
        <div className="mx-4 mt-4 bg-orange-50 border-2 border-orange-200 p-3 rounded-2xl flex justify-between items-center shadow-sm">
          <div className="flex gap-3">
            <div className="bg-orange-500 p-2 rounded-full text-white shrink-0">
              <CloudSun size={16} />
            </div>
            <div>
              <p className="text-xs text-orange-800 font-bold leading-tight">हवामान इशारा</p>
              <p className="text-sm text-slate-700 font-medium">पुढील ४८ तासांत पावसाची शक्यता.</p>
            </div>
          </div>
          <button onClick={() => setShowNotification(false)} className="text-slate-400 p-1 shrink-0"><X size={16} /></button>
        </div>
      )}

      {/* ── MAIN CONTENT ───────────────────────────────────────────────── */}
      <main className="flex-1 overflow-y-auto pb-28">

        {/* ── HOME TAB ─────────────────────────────────────────────────── */}
        {activeTab === 'home' && (
          <div className="p-4 space-y-5">

            {/* Voice Section */}
            <section className="relative">
              <div className="bg-white p-6 rounded-[2rem] shadow-xl border border-slate-100 flex flex-col items-center text-center overflow-hidden relative">
                <Logo className="absolute -right-10 -bottom-10 w-40 h-40 opacity-5 pointer-events-none" />

                <h3 className="text-xl font-black text-[#1a5d2c] mb-1">विचारा, शेतमित्र सांगेन!</h3>
                <p className="text-slate-500 text-xs mb-6 font-medium italic">
                  {lang === 'MAR' ? '"सोयाबीन कधी विकू? पाऊस कधी पडणार?"' : '"सोयाबीन कब बेचें? बारिश कब होगी?"'}
                </p>

                {/* Mic Button */}
                <button
                  onClick={isRecording ? stopRecording : startRecording}
                  disabled={isLoading}
                  className="relative group active:scale-95 transition-all mb-4 disabled:opacity-50"
                >
                  {!isRecording && (
                    <>
                      <div className="absolute inset-0 bg-[#f37021]/20 rounded-full animate-ping scale-150 opacity-75" />
                      <div className="absolute inset-0 bg-[#1a5d2c]/10 rounded-full animate-pulse scale-125" />
                    </>
                  )}
                  {isRecording && (
                    <div className="absolute inset-0 bg-red-500/30 rounded-full animate-ping scale-150" />
                  )}
                  <div className={`relative w-28 h-28 rounded-full flex items-center justify-center text-white shadow-2xl border-4 border-white transition-colors
                    ${isRecording ? 'bg-gradient-to-br from-red-500 to-red-700' : 'bg-gradient-to-br from-[#1a5d2c] to-[#2e7d32]'}`}>
                    {isLoading
                      ? <Loader2 size={48} className="animate-spin" />
                      : isRecording
                      ? <StopCircle size={48} />
                      : <Mic size={48} fill="currentColor" />}
                  </div>
                </button>

                {isRecording && (
                  <div className="flex items-center gap-2 mb-3">
                    <div className="flex items-center gap-1 h-8">
                      {[0.4, 0.7, 1, 0.6, 0.8, 0.3, 0.9, 0.5, 0.7].map((h, i) => (
                        <div key={i} className="w-1.5 bg-red-500 rounded-full animate-bounce"
                          style={{ height: `${h * 100}%`, animationDelay: `${i * 0.08}s` }} />
                      ))}
                    </div>
                    <span className="text-red-500 font-black text-sm">{recordingSeconds}s</span>
                  </div>
                )}

                <p className={`font-black text-sm uppercase tracking-wider mb-5 ${isRecording ? 'text-red-500 animate-pulse' : 'text-[#f37021] animate-pulse'}`}>
                  {isLoading ? (lang === 'MAR' ? 'विश्लेषण करत आहे...' : 'विश्लेषण हो रहा है...')
                    : isRecording ? (lang === 'MAR' ? 'ऐकत आहे... थांबवण्यासाठी दाबा' : 'सुन रहा हूँ... रोकने के लिए दबाएं')
                    : (lang === 'MAR' ? 'बोलण्यासाठी दाबा' : 'बोलने के लिए दबाएं')}
                </p>

                {/* Suggestion chips */}
                <div className="grid grid-cols-2 gap-2 w-full">
                  {SUGGESTIONS.map((s, i) => (
                    <button
                      key={i}
                      onClick={() => sendChatQuery(s)}
                      disabled={isLoading || isRecording}
                      className="bg-slate-50 hover:bg-green-50 hover:border-green-200 border border-slate-100 p-2 rounded-xl text-[11px] font-bold text-slate-500 hover:text-[#1a5d2c] transition-colors disabled:opacity-40"
                    >
                      {s}
                    </button>
                  ))}
                </div>
              </div>
            </section>

            {/* Text chat input */}
            <div className="flex gap-2">
              <input
                value={chatText}
                onChange={e => setChatText(e.target.value)}
                onKeyDown={e => e.key === 'Enter' && sendChatQuery()}
                disabled={isLoading || isRecording}
                placeholder={lang === 'MAR' ? 'येथे प्रश्न टाइप करा...' : 'यहाँ प्रश्न टाइप करें...'}
                className="flex-1 bg-white border border-slate-200 rounded-2xl px-4 py-3 text-sm font-medium outline-none focus:border-[#1a5d2c] focus:ring-2 focus:ring-[#1a5d2c]/10 transition-all placeholder-slate-300 disabled:opacity-50"
              />
              <button
                onClick={() => sendChatQuery()}
                disabled={isLoading || isRecording || !chatText.trim()}
                className="bg-[#1a5d2c] text-white p-3 rounded-2xl shadow-md active:scale-95 transition-all disabled:opacity-40 hover:bg-[#155224]"
              >
                {isLoading ? <Loader2 size={20} className="animate-spin" /> : <Send size={20} />}
              </button>
            </div>

            {/* Result Panel */}
            {result && (
              <div className="bg-white rounded-3xl shadow-xl border-t-4 border-[#f37021] p-5 animate-in slide-in-from-bottom duration-400">
                <div className="flex justify-between items-center mb-3">
                  <div className="flex items-center gap-2 text-[#1a5d2c]">
                    <div className="bg-[#1a5d2c] text-white p-1 rounded-md">
                      <CheckCircle2 size={14} />
                    </div>
                    <span className="text-xs font-black uppercase tracking-widest">ShetMitra उत्तर</span>
                  </div>
                  <div className="flex items-center gap-2">
                    {isPlaying && (
                      <button onClick={stopAudio} className="flex items-center gap-1 bg-green-50 text-green-700 px-2 py-1 rounded-full text-xs font-bold animate-pulse">
                        <Volume2 size={12} />बोलत आहे...
                      </button>
                    )}
                    <button onClick={() => setResult(null)} className="p-1 bg-slate-100 rounded-full hover:bg-slate-200 transition-colors">
                      <X size={14} />
                    </button>
                  </div>
                </div>

                {/* Transcript */}
                {result.transcript && (
                  <p className="text-xs text-slate-400 font-medium italic mb-3 bg-slate-50 px-3 py-2 rounded-xl">
                    🎙️ "{result.transcript}"
                  </p>
                )}

                {/* AI Response */}
                <div className="bg-gradient-to-br from-green-50 to-emerald-50 p-4 rounded-2xl border-l-4 border-[#1a5d2c] relative overflow-hidden mb-3">
                  <p className="text-[#1a5d2c] font-black text-xs mb-2 flex items-center gap-2">
                    <Leaf size={14} /> {lang === 'MAR' ? 'AI सल्ला:' : 'AI सलाह:'}
                  </p>
                  <p className="text-slate-700 font-semibold leading-relaxed text-sm whitespace-pre-line">
                    {result.response}
                  </p>
                  <Logo className="absolute -bottom-4 -right-4 w-20 h-20 opacity-5 pointer-events-none" />
                </div>

                {/* GIS Data Pills */}
                {result.gis_data && (
                  <div className="space-y-2">
                    <WeatherBadge weather={result.gis_data.weather} />
                    <NDVIBadge ndvi={result.gis_data.ndvi} />

                    {/* Mandi prices mini-list */}
                    {result.gis_data.mandi_prices?.length > 0 && (
                      <div className="space-y-1">
                        {result.gis_data.mandi_prices.slice(0, 2).map((m, i) => (
                          <div key={i} className="flex justify-between items-center bg-slate-50 rounded-xl px-3 py-2">
                            <span className="text-xs font-bold text-slate-600 truncate max-w-[60%]">{m.mandi_name}</span>
                            <div className="flex items-center gap-2">
                              <span className="text-sm font-black text-slate-900">₹{m.price?.toLocaleString('en-IN')}</span>
                              <StatusBadge trend={m.trend_type} />
                            </div>
                          </div>
                        ))}
                      </div>
                    )}

                    {/* Pipeline status */}
                    {result.pipeline_status && (
                      <div className="flex gap-2 flex-wrap">
                        {Object.entries(result.pipeline_status).map(([k, v]) => (
                          <span key={k} className="text-[9px] font-bold bg-slate-100 text-slate-400 px-2 py-1 rounded-full uppercase">
                            {k}: {v}
                          </span>
                        ))}
                      </div>
                    )}
                  </div>
                )}

                <button
                  onClick={() => setResult(null) || (isRecording ? null : startRecording())}
                  className="w-full mt-4 bg-[#1a5d2c] text-white py-3 rounded-xl font-black shadow-lg shadow-green-100 flex items-center justify-center gap-2 active:scale-95 transition-transform hover:bg-[#155224]"
                >
                  {lang === 'MAR' ? 'आणखी विचारा' : 'और पूछें'} <Mic size={16} />
                </button>
              </div>
            )}
          </div>
        )}

        {/* ── MARKET TAB ───────────────────────────────────────────────── */}
        {activeTab === 'market' && (
          <div className="p-4 space-y-4">
            <div className="flex justify-between items-center">
              <h2 className="text-lg font-black text-slate-800 flex items-center gap-2">
                <TrendingUp size={20} className="text-[#1a5d2c]" />
                {lang === 'MAR' ? 'बाजार अपडेट' : 'बाजार अपडेट'}
              </h2>
              <button onClick={loadMarketData} disabled={loadingMarket} className="text-xs font-bold text-[#f37021] flex items-center gap-1 disabled:opacity-50">
                {loadingMarket ? <Loader2 size={14} className="animate-spin" /> : '↻'} रिफ्रेश
              </button>
            </div>

            <div className="flex items-center gap-2 text-xs text-slate-400 bg-yellow-50 border border-yellow-100 px-3 py-2 rounded-xl">
              <Satellite size={12} className="text-yellow-600 shrink-0" />
              <span className="font-medium">AI-simulated prices based on real seasonal patterns · {location}</span>
            </div>

            {loadingMarket ? (
              <div className="flex items-center justify-center py-12">
                <div className="flex flex-col items-center gap-3">
                  <Loader2 size={32} className="animate-spin text-[#1a5d2c]" />
                  <p className="text-sm font-bold text-slate-400">मंडई डेटा लोड होत आहे...</p>
                </div>
              </div>
            ) : marketData.length > 0 ? (
              <div className="space-y-3">
                {marketData.map((item, idx) => (
                  <div key={idx} className="bg-white p-4 rounded-2xl border border-slate-100 shadow-sm hover:shadow-md transition-shadow">
                    <div className="flex items-center justify-between">
                      <div>
                        <div className="flex items-center gap-2 mb-1">
                          <span className="font-black text-lg text-slate-800">{item.crop_mar || item.crop}</span>
                          <span className="text-[10px] bg-slate-100 px-2 py-0.5 rounded font-bold text-slate-500 uppercase">{location}</span>
                        </div>
                        <div className="text-2xl font-black text-slate-900 leading-none">
                          ₹{item.best_price?.toLocaleString('en-IN')}
                          <span className="text-xs font-bold text-slate-400 ml-1">/क्विंटल</span>
                        </div>
                        <p className="text-xs text-slate-400 mt-1 font-medium">{item.mandi}</p>
                      </div>
                      <StatusBadge trend={item.trend_type} />
                    </div>
                    {item.all_mandis?.length > 1 && (
                      <div className="mt-3 pt-3 border-t border-slate-100 space-y-1">
                        {item.all_mandis.slice(1, 3).map((m, i) => (
                          <div key={i} className="flex justify-between text-xs text-slate-500">
                            <span>{m.mandi_name} ({m.distance_km}km)</span>
                            <span className="font-bold">₹{m.price?.toLocaleString('en-IN')}</span>
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                ))}
              </div>
            ) : (
              <div className="text-center py-12 text-slate-400">
                <BarChart2 size={40} className="mx-auto mb-3 opacity-30" />
                <p className="font-bold">डेटा उपलब्ध नाही</p>
                <p className="text-xs mt-1">Backend server check करा</p>
              </div>
            )}
          </div>
        )}

        {/* ── SCHEMES TAB ──────────────────────────────────────────────── */}
        {activeTab === 'schemes' && (
          <div className="p-4 space-y-4">
            <h2 className="text-lg font-black text-slate-800 flex items-center gap-2">
              <ClipboardList size={20} className="text-[#f37021]" />
              {lang === 'MAR' ? 'सरकारी योजना' : 'सरकारी योजनाएं'}
            </h2>
            {[
              { id: 1, name: "PM-KISAN (₹6000/वर्ष)", name_mar: "पीएम-किसान ₹6000/वर्ष", deadline: "Ongoing", desc: "Direct income support" },
              { id: 2, name_mar: "ठिबक सिंचन ५५% अनुदान", deadline: "३० जून २०२५", desc: "Drip & sprinkler subsidy" },
              { id: 3, name_mar: "ट्रॅक्टर खरेदी योजना २०२५", deadline: "१५ जुलै २०२५", desc: "40% subsidy for small farmers" },
              { id: 4, name_mar: "प्रधानमंत्री फसल विमा", deadline: "खरीप: १५ जुलै", desc: "Crop insurance" },
              { id: 5, name_mar: "माती आरोग्य पत्रिका", deadline: "चालू", desc: "Free soil testing" },
            ].map(scheme => (
              <div key={scheme.id} className="bg-white p-4 rounded-2xl border border-slate-100 shadow-sm flex items-center gap-4">
                <div className="bg-[#f37021]/10 p-3 rounded-xl">
                  <ShieldCheck size={20} className="text-[#f37021]" />
                </div>
                <div className="flex-1">
                  <h4 className="font-bold text-sm text-slate-800">{scheme.name_mar}</h4>
                  <p className="text-xs text-slate-500 font-medium">{scheme.desc}</p>
                  <p className="text-[10px] text-[#f37021] font-black mt-0.5">मुदत: {scheme.deadline}</p>
                </div>
                <ChevronRight size={18} className="text-slate-300" />
              </div>
            ))}
          </div>
        )}

        {/* ── PROFILE TAB ──────────────────────────────────────────────── */}
        {activeTab === 'profile' && (
          <div className="p-4 space-y-4">
            <h2 className="text-lg font-black text-slate-800 flex items-center gap-2">
              <User size={20} className="text-[#1a5d2c]" />
              {lang === 'MAR' ? 'माझी माहिती' : 'मेरी जानकारी'}
            </h2>
            {/* Backend status card */}
            <div className="bg-white rounded-2xl p-4 border border-slate-100 shadow-sm">
              <h3 className="font-black text-sm text-slate-700 mb-3 flex items-center gap-2">
                <Satellite size={16} className="text-[#1a5d2c]" /> AI System Status
              </h3>
              <div className="space-y-2">
                {[
                  { label: "Backend API", status: backendOnline },
                  { label: "GIS Engine", status: true },
                  { label: "TTS Service", status: backendOnline },
                  { label: "STT (Whisper)", status: backendOnline },
                ].map(s => (
                  <div key={s.label} className="flex items-center justify-between">
                    <span className="text-xs font-bold text-slate-500">{s.label}</span>
                    <div className="flex items-center gap-1">
                      <PulsingDot className={s.status ? 'bg-green-400' : 'bg-red-400'} />
                      <span className={`text-[10px] font-bold ${s.status ? 'text-green-600' : 'text-red-500'}`}>
                        {s.status ? 'ACTIVE' : 'OFFLINE'}
                      </span>
                    </div>
                  </div>
                ))}
              </div>
              <div className="mt-3 pt-3 border-t border-slate-100">
                <p className="text-[9px] text-slate-300 font-bold">API: {API_URL}</p>
              </div>
            </div>
          </div>
        )}

      </main>

      {/* ── LISTENING OVERLAY ──────────────────────────────────────────── */}
      {isRecording && (
        <div className="fixed inset-0 bg-[#1a5d2c]/95 backdrop-blur-lg z-50 flex flex-col items-center justify-center p-8 text-white">
          <div className="relative mb-10">
            <Logo className="w-48 h-48 opacity-10 absolute -top-12 -left-12 rotate-12 pointer-events-none" />
            <div className="absolute inset-0 bg-red-500 rounded-full animate-ping opacity-40" />
            <div className="absolute inset-0 bg-white/20 rounded-full animate-pulse scale-150" />
            <div className="relative bg-white text-red-500 p-12 rounded-full shadow-2xl">
              <Mic size={56} strokeWidth={3} />
            </div>
          </div>
          <h2 className="text-4xl font-black mb-2">{APP_NAME}</h2>
          <p className="text-orange-200 text-xl font-bold mb-4">
            {lang === 'MAR' ? 'मी ऐकत आहे...' : 'मैं सुन रहा हूँ...'}
          </p>
          <span className="text-white/60 text-sm font-mono mb-8">{recordingSeconds}s / 30s</span>

          <div className="flex items-end gap-1.5 h-16 mb-10">
            {[0.4, 0.7, 1, 0.6, 0.8, 0.3, 0.9, 0.5, 1, 0.7, 0.4].map((h, i) => (
              <div key={i} className="w-2 bg-white rounded-full animate-bounce"
                style={{ height: `${h * 100}%`, animationDelay: `${i * 0.08}s` }} />
            ))}
          </div>

          <button
            onClick={stopRecording}
            className="bg-red-500 hover:bg-red-600 text-white px-10 py-4 rounded-full font-black text-sm flex items-center gap-2 shadow-xl transition-colors active:scale-95"
          >
            <StopCircle size={20} />
            {lang === 'MAR' ? 'थांबवा & पाठवा' : 'रोकें & भेजें'}
          </button>
        </div>
      )}

      {/* ── LOADING OVERLAY ────────────────────────────────────────────── */}
      {isLoading && !isRecording && (
        <div className="fixed inset-0 bg-black/20 backdrop-blur-sm z-40 flex items-center justify-center">
          <div className="bg-white rounded-3xl p-8 shadow-2xl flex flex-col items-center gap-4 mx-8">
            <div className="relative">
              <div className="absolute inset-0 bg-[#1a5d2c]/20 rounded-full animate-ping" />
              <Logo className="w-16 h-16 animate-pulse" />
            </div>
            <div className="flex items-center gap-3 text-[#1a5d2c]">
              <Loader2 size={20} className="animate-spin" />
              <span className="font-black">
                {lang === 'MAR' ? 'GIS + AI विश्लेषण...' : 'GIS + AI विश्लेषण...'}
              </span>
            </div>
            <div className="flex gap-1.5">
              {['STT', 'GIS', 'LLM', 'TTS'].map((step, i) => (
                <span key={step} className="text-[9px] font-black bg-slate-100 text-slate-400 px-2 py-1 rounded-full animate-pulse"
                  style={{ animationDelay: `${i * 0.2}s` }}>
                  {step}
                </span>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* ── BOTTOM NAV ─────────────────────────────────────────────────── */}
      <nav className="bg-white border-t border-slate-100 p-2 px-4 pb-8 flex justify-between items-center sticky bottom-0 z-30 shadow-[0_-10px_25px_-5px_rgba(0,0,0,0.05)]">
        {[
          { id: 'home', icon: Home, label: lang === 'MAR' ? 'मुख्य' : 'मुख्य' },
          { id: 'market', icon: BarChart2, label: lang === 'MAR' ? 'बाजार' : 'बाजार' },
        ].map(tab => (
          <button key={tab.id} onClick={() => setActiveTab(tab.id)}
            className={`flex flex-col items-center gap-1 p-2 transition-colors ${activeTab === tab.id ? 'text-[#1a5d2c]' : 'text-slate-400'}`}>
            <tab.icon size={22} strokeWidth={activeTab === tab.id ? 3 : 2} />
            <span className="text-[10px] font-black uppercase tracking-tighter">{tab.label}</span>
          </button>
        ))}

        {/* FAB Mic */}
        <div className="-mt-14 relative">
          <div className="absolute inset-0 bg-[#f37021]/30 rounded-full blur-xl animate-pulse" />
          <button
            onClick={isRecording ? stopRecording : startRecording}
            disabled={isLoading}
            className={`relative p-5 rounded-full text-white shadow-2xl border-4 border-white active:scale-90 transition-all disabled:opacity-50
              ${isRecording ? 'bg-gradient-to-b from-red-500 to-red-700' : 'bg-gradient-to-b from-[#f37021] to-[#e66010]'}`}
          >
            {isLoading ? <Loader2 size={32} className="animate-spin" />
              : isRecording ? <StopCircle size={32} />
              : <Mic size={32} strokeWidth={2.5} />}
          </button>
        </div>

        {[
          { id: 'schemes', icon: ClipboardList, label: lang === 'MAR' ? 'योजना' : 'योजना' },
          { id: 'profile', icon: User, label: lang === 'MAR' ? 'माझी' : 'मेरा' },
        ].map(tab => (
          <button key={tab.id} onClick={() => setActiveTab(tab.id)}
            className={`flex flex-col items-center gap-1 p-2 transition-colors ${activeTab === tab.id ? 'text-[#1a5d2c]' : 'text-slate-400'}`}>
            <tab.icon size={22} strokeWidth={activeTab === tab.id ? 3 : 2} />
            <span className="text-[10px] font-black uppercase tracking-tighter">{tab.label}</span>
          </button>
        ))}
      </nav>
    </div>
  );
};

export default App;
