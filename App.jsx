import React, { useState, useRef } from 'react';
import { 
  Shield, 
  ShieldAlert, 
  ShieldCheck, 
  AlertTriangle, 
  Upload, 
  FileVideo, 
  FileAudio, 
  RefreshCw, 
  Languages, 
  Lock, 
  PhoneCall, 
  ExternalLink, 
  Activity, 
  CheckCircle2, 
  Layers, 
  Cpu, 
  FileSearch,
  Eye,
  Info
} from 'lucide-react';

const API_BASE = 'http://localhost:8000';

export default function App() {
  const [lang, setLang] = useState('en'); // 'en' or 'hi'
  const [file, setFile] = useState(null);
  const [filePreview, setFilePreview] = useState(null);
  const [isAudio, setIsAudio] = useState(false);
  const [analyzing, setAnalyzing] = useState(false);
  const [analysisStep, setAnalysisStep] = useState(0);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const [dragActive, setDragActive] = useState(false);
  const [showOriginal, setShowOriginal] = useState(false);
  const fileInputRef = useRef(null);

  const t = {
    en: {
      appName: "Deepfake Shield",
      tagline: "Local Multi-Modal Deepfake & Voice Clone Verification Engine",
      badgeCpu: "Running Locally on CPU",
      privacyPill: "Zero-Retention Privacy",
      uploadTitle: "Drop suspicious video or audio here",
      uploadSubtitle: "Supports MP4, WAV, MP3, M4A up to 60 seconds",
      browseBtn: "Browse File",
      quickDemo: "Or try with preloaded samples:",
      sampleReal: "Real Sample Clip",
      sampleFake: "Deepfake Sample Clip",
      analyzingText: "Analyzing suspicious media across forensic models...",
      steps: [
        "Validating duration (< 60s) & extracting tracks...",
        "Sampling frames & isolating facial ROI with YuNet...",
        "Inferring ViT Deepfake Visual Classifier...",
        "Running Wav2Vec2 Acoustic Anti-Spoofing Model...",
        "Computing Audio-Visual Lip-Sync Consistency...",
        "Generating Attention Grad-CAM Heatmap & Bilingual Report..."
      ],
      demoModeAlert: "DEMO MODE: Synthetic fallback scores. Pretrained weights not fully initialized on CPU.",
      verdictLabel: "Forensic Verdict",
      riskScoreLabel: "Composite Threat Risk",
      modalitiesLabel: "Modality Breakdown",
      visualScore: "Visual Artifacts Score",
      audioScore: "Audio Spoof Score",
      lipsyncScore: "Lip-Sync Discrepancy",
      heatmapTitle: "Grad-CAM Attention Heatmap",
      heatmapDesc: "Spatial attention map highlighting regions with unnatural synthetic textures or border artifacts.",
      toggleHeatmap: "Show Heatmap Overlay",
      toggleOriginal: "Show Extracted Frame",
      whyLabel: "Why this verdict was reached:",
      safetyLabel: "What to do (Safety Protocol):",
      scanAnother: "Inspect Another File",
      cyberHelpline: "National Cyber Crime Helpline: 1930",
      cyberPortal: "cybercrime.gov.in",
      privacyNotice: "Uploaded files are analyzed in temporary memory and purged immediately after inspection.",
      likelyReal: "Likely Real",
      suspicious: "Suspicious",
      likelyFake: "Likely Fake"
    },
    hi: {
      appName: "डीपफेक शील्ड (Deepfake Shield)",
      tagline: "स्थानीय मल्टी-मॉडल डीपफेक एवं वॉइस क्लोन पहचान प्रणाली",
      badgeCpu: "लोकल CPU पर संचालित",
      privacyPill: "पूर्ण गोपनीयता (Zero-Retention)",
      uploadTitle: "संदिग्ध वीडियो या ऑडियो यहाँ छोड़ें",
      uploadSubtitle: "MP4, WAV, MP3, M4A (अधिकतम 60 सेकंड) समर्थित",
      browseBtn: "फ़ाइल चुनें",
      quickDemo: "या पहले से लोड किए गए सैंपल आज़माएँ:",
      sampleReal: "असली सैंपल क्लिप",
      sampleFake: "डीपफेक सैंपल क्लिप",
      analyzingText: "फोरेंसिक मॉडल द्वारा मीडिया का गहन विश्लेषण जारी है...",
      steps: [
        "फ़ाइल की अवधि (< 60s) की जांच एवं ऑडियो/वीडियो विभाजन...",
        "फ़्रेम सैंपलिंग एवं YuNet द्वारा चेहरे की पहचान...",
        "ViT डीपफेक विजुअल क्लासिफायर द्वारा विश्लेषण...",
        "Wav2Vec2 मॉडल द्वारा सिंथेटिक आवाज की जांच...",
        "होंठों की गति और आवाज़ के तालमेल (लिप-सिंक) का मूल्यांकन...",
        "Grad-CAM हीटमैप एवं द्विभाषी रिपोर्ट तैयार करना..."
      ],
      demoModeAlert: "डेमो मोड (DEMO MODE): कृत्रिम फॉलबैक स्कोर। यह वास्तविक मॉडल परिणाम नहीं है।",
      verdictLabel: "फोरेंसिक निर्णय",
      riskScoreLabel: "समग्र जोखिम स्कोर",
      modalitiesLabel: "मॉडल अनुसार स्कोर",
      visualScore: "विजुअल विकृति स्कोर",
      audioScore: "ऑडियो सिंथेटिक स्कोर",
      lipsyncScore: "लिप-सिंक विसंगति स्कोर",
      heatmapTitle: "Grad-CAM अटेंशन हीटमैप",
      heatmapDesc: "यह हीटमैप चेहरे के उन हिस्सों को दर्शाता है जहाँ कृत्रिम बनावट या विसंगति पाई गई।",
      toggleHeatmap: "हीटमैप देखें",
      toggleOriginal: "मूल फ़्रेम देखें",
      whyLabel: "यह निर्णय क्यों दिया गया:",
      safetyLabel: "क्या करें (सुरक्षा निर्देश):",
      scanAnother: "अन्य फ़ाइल की जाँच करें",
      cyberHelpline: "राष्ट्रीय साइबर अपराध हेल्पलाइन: 1930",
      cyberPortal: "cybercrime.gov.in",
      privacyNotice: "अपलोड की गई फ़ाइलें मेमोरी में जांची जाती हैं और तुरंत नष्ट कर दी जाती हैं।",
      likelyReal: "संभवतः असली",
      suspicious: "संदिग्ध",
      likelyFake: "अत्यधिक संदिग्ध / नकली"
    }
  }[lang];

  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true);
    } else if (e.type === "dragleave") {
      setDragActive(false);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      processSelectedFile(e.dataTransfer.files[0]);
    }
  };

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      processSelectedFile(e.target.files[0]);
    }
  };

  const processSelectedFile = (selectedFile) => {
    setError(null);
    setResult(null);

    const validExtensions = ['mp4', 'wav', 'mp3', 'm4a'];
    const ext = selectedFile.name.split('.').pop().toLowerCase();
    if (!validExtensions.includes(ext)) {
      setError(lang === 'hi' ? "कृपया केवल MP4, WAV, MP3 या M4A फ़ाइल चुनें।" : "Please select an MP4, WAV, MP3, or M4A file.");
      return;
    }

    const isAudioFile = ['wav', 'mp3', 'm4a'].includes(ext);
    setIsAudio(isAudioFile);
    setFile(selectedFile);

    // Create object URL for client preview
    const previewUrl = URL.createObjectURL(selectedFile);
    setFilePreview(previewUrl);

    // Verify 60-second limit on client side
    const mediaElem = isAudioFile ? document.createElement('audio') : document.createElement('video');
    mediaElem.preload = 'metadata';
    mediaElem.onloadedmetadata = () => {
      window.URL.revokeObjectURL(mediaElem.src);
      if (mediaElem.duration > 60) {
        setError(lang === 'hi' 
          ? `फ़ाइल की अवधि (${Math.round(mediaElem.duration)} सेकंड) 60 सेकंड की सीमा से अधिक है।`
          : `File duration (${Math.round(mediaElem.duration)}s) exceeds the 60-second limit.`);
        setFile(null);
        setFilePreview(null);
      }
    };
    mediaElem.src = previewUrl;
  };

  const runAnalysis = async (fileToUpload = file) => {
    if (!fileToUpload) return;
    setAnalyzing(true);
    setError(null);
    setAnalysisStep(0);

    // Visual step sequence animation
    const interval = setInterval(() => {
      setAnalysisStep((prev) => (prev < 5 ? prev + 1 : prev));
    }, 900);

    const formData = new FormData();
    formData.append("file", fileToUpload);

    try {
      const response = await fetch(`${API_BASE}/analyze`, {
        method: "POST",
        body: formData,
      });

      clearInterval(interval);

      if (!response.ok) {
        const errData = await response.json().catch(() => ({}));
        throw new Error(errData.detail || `Server error (${response.status})`);
      }

      const data = await response.json();
      setResult(data);
    } catch (err) {
      clearInterval(interval);
      setError(err.message || "Failed to communicate with Deepfake Shield backend.");
    } finally {
      setAnalyzing(false);
    }
  };

  const loadSample = async (type) => {
    try {
      const filename = type === 'real' ? 'sample_real_video.mp4' : 'sample_fake_video.mp4';
      // Create synthetic mock File directly for instant reliable demonstration
      const sampleUrl = `/samples/${filename}`;
      // Fallback: try fetching sample from backend or local static
      const res = await fetch(`http://localhost:8000/health`);
      if (res.ok) {
        // Backend is up! Trigger sample analysis
        const sampleFetch = await fetch(`http://localhost:8000/samples/${filename}`).catch(() => null);
        if (sampleFetch && sampleFetch.ok) {
          const blob = await sampleFetch.blob();
          const mockFile = new File([blob], filename, { type: 'video/mp4' });
          processSelectedFile(mockFile);
          runAnalysis(mockFile);
          return;
        }
      }
      // If direct static fetch fails, trigger file input simulation
      alert(`Sample file is located at 'samples/${filename}'. Please select it via 'Browse File'.`);
    } catch (e) {
      console.error("Error loading sample:", e);
    }
  };

  const getVerdictStyle = (label) => {
    if (label === 'Likely Real') {
      return {
        bg: 'bg-emerald-950/40 border-emerald-500/50 text-emerald-400',
        badge: 'bg-emerald-500/20 text-emerald-400 border-emerald-500/30',
        bar: 'from-emerald-500 to-teal-400',
        icon: ShieldCheck
      };
    } else if (label === 'Suspicious') {
      return {
        bg: 'bg-amber-950/40 border-amber-500/50 text-amber-400',
        badge: 'bg-amber-500/20 text-amber-400 border-amber-500/30',
        bar: 'from-amber-500 to-yellow-400',
        icon: AlertTriangle
      };
    } else {
      return {
        bg: 'bg-rose-950/40 border-rose-500/50 text-rose-400',
        badge: 'bg-rose-500/20 text-rose-400 border-rose-500/30',
        bar: 'from-rose-600 to-red-500',
        icon: ShieldAlert
      };
    }
  };

  const activeTexts = result?.language_texts?.[lang] || {
    verdict_title: result?.label || "",
    verdict_desc: "",
    reasons: result?.reasons || [],
    what_to_do: [
      "DO NOT transfer funds or provide sensitive OTPs.",
      "Call the subject on their verified primary phone number.",
      "Report suspected cyber fraud to 1930 or cybercrime.gov.in"
    ]
  };

  return (
    <div className="min-h-screen bg-[#0B0F19] text-gray-100 flex flex-col justify-between selection:bg-blue-600">
      {/* Top Navbar */}
      <header className="border-b border-gray-800 bg-[#0F172A]/80 backdrop-blur-md sticky top-0 z-50 px-6 py-4">
        <div className="max-w-6xl mx-auto flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="p-2.5 bg-blue-600/20 border border-blue-500/40 rounded-xl glow-animation">
              <Shield className="w-7 h-7 text-blue-400" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <h1 className="text-xl font-bold tracking-tight text-white">{t.appName}</h1>
                <span className="text-[10px] uppercase font-semibold px-2 py-0.5 rounded-full bg-blue-500/20 border border-blue-500/30 text-blue-400">
                  v1.0 Hackathon
                </span>
              </div>
              <p className="text-xs text-gray-400 hidden sm:block">{t.tagline}</p>
            </div>
          </div>

          <div className="flex items-center gap-4">
            <div className="hidden md:flex items-center gap-2 text-xs text-emerald-400 bg-emerald-950/40 border border-emerald-500/30 px-3 py-1.5 rounded-lg">
              <Cpu className="w-3.5 h-3.5" />
              <span>{t.badgeCpu}</span>
            </div>

            <button
              onClick={() => setLang(lang === 'en' ? 'hi' : 'en')}
              className="flex items-center gap-2 px-3.5 py-1.5 text-xs font-medium rounded-lg bg-gray-800 hover:bg-gray-700 text-gray-200 border border-gray-700 transition-colors shadow-sm"
            >
              <Languages className="w-4 h-4 text-blue-400" />
              <span>{lang === 'en' ? 'हिन्दी में देखें' : 'English'}</span>
            </button>
          </div>
        </div>
      </header>

      {/* Main Content Container */}
      <main className="max-w-5xl mx-auto px-4 py-8 flex-1 w-full">
        {/* Privacy & Engine Badges */}
        <div className="flex flex-wrap items-center justify-center gap-3 mb-8 text-xs text-gray-400">
          <span className="flex items-center gap-1.5 px-3 py-1 rounded-full bg-gray-900 border border-gray-800">
            <Lock className="w-3.5 h-3.5 text-blue-400" />
            {t.privacyPill}
          </span>
          <span className="flex items-center gap-1.5 px-3 py-1 rounded-full bg-gray-900 border border-gray-800">
            <Layers className="w-3.5 h-3.5 text-indigo-400" />
            ViT + Wav2Vec2 + LipSync Heuristic
          </span>
          <span className="flex items-center gap-1.5 px-3 py-1 rounded-full bg-gray-900 border border-gray-800">
            <Eye className="w-3.5 h-3.5 text-amber-400" />
            Grad-CAM Explainability
          </span>
        </div>

        {/* DEMO MODE WARNING (When Active) */}
        {result?.is_demo_mode && (
          <div className="mb-6 p-4 rounded-xl bg-amber-950/60 border-2 border-amber-500/80 text-amber-200 flex items-start gap-3 shadow-lg">
            <AlertTriangle className="w-6 h-6 text-amber-400 shrink-0 mt-0.5" />
            <div>
              <p className="font-bold text-sm tracking-wide text-amber-300">DEMO MODE, NOT REAL DETECTION</p>
              <p className="text-xs text-amber-200/90 mt-1">{t.demoModeAlert}</p>
            </div>
          </div>
        )}

        {/* ERROR MESSAGE */}
        {error && (
          <div className="mb-6 p-4 rounded-xl bg-rose-950/50 border border-rose-500/50 text-rose-300 flex items-start gap-3">
            <ShieldAlert className="w-5 h-5 text-rose-400 shrink-0 mt-0.5" />
            <div className="text-sm">
              <span className="font-semibold">Error: </span>
              {error}
            </div>
          </div>
        )}

        {/* STEP 1: UPLOAD & PREVIEW SECTION (When not displaying results) */}
        {!result && !analyzing && (
          <div className="space-y-6">
            <div
              onDragEnter={handleDrag}
              onDragLeave={handleDrag}
              onDragOver={handleDrag}
              onDrop={handleDrop}
              className={`relative border-2 border-dashed rounded-2xl p-10 text-center transition-all duration-200 bg-[#111827]/60 ${
                dragActive
                  ? "border-blue-500 bg-blue-950/20 shadow-2xl shadow-blue-500/10 scale-[1.01]"
                  : "border-gray-800 hover:border-gray-700"
              }`}
            >
              <input
                ref={fileInputRef}
                type="file"
                accept=".mp4,.wav,.mp3,.m4a"
                onChange={handleFileChange}
                className="hidden"
              />

              <div className="max-w-md mx-auto space-y-4">
                <div className="w-16 h-16 mx-auto rounded-2xl bg-blue-600/10 border border-blue-500/20 flex items-center justify-center text-blue-400">
                  <Upload className="w-8 h-8" />
                </div>
                <div>
                  <h3 className="text-lg font-semibold text-white">{t.uploadTitle}</h3>
                  <p className="text-xs text-gray-400 mt-1">{t.uploadSubtitle}</p>
                </div>

                <div className="pt-2 flex justify-center gap-3">
                  <button
                    type="button"
                    onClick={() => fileInputRef.current?.click()}
                    className="px-6 py-2.5 rounded-xl bg-blue-600 hover:bg-blue-500 text-white font-medium text-sm transition-all shadow-lg shadow-blue-600/30 active:scale-95"
                  >
                    {t.browseBtn}
                  </button>
                </div>
              </div>
            </div>

            {/* Selected File Card */}
            {file && (
              <div className="p-4 rounded-xl bg-gray-900 border border-gray-800 flex flex-col sm:flex-row items-center justify-between gap-4">
                <div className="flex items-center gap-3 w-full sm:w-auto">
                  <div className="p-2.5 bg-gray-800 rounded-lg text-blue-400">
                    {isAudio ? <FileAudio className="w-6 h-6" /> : <FileVideo className="w-6 h-6" />}
                  </div>
                  <div className="truncate">
                    <p className="text-sm font-medium text-white truncate max-w-xs">{file.name}</p>
                    <p className="text-xs text-gray-400">
                      {(file.size / (1024 * 1024)).toFixed(2)} MB • {isAudio ? "Audio Track" : "Video Clip"}
                    </p>
                  </div>
                </div>

                <div className="flex items-center gap-3 w-full sm:w-auto justify-end">
                  <button
                    onClick={() => {
                      setFile(null);
                      setFilePreview(null);
                    }}
                    className="px-3 py-1.5 text-xs text-gray-400 hover:text-white transition-colors"
                  >
                    Remove
                  </button>
                  <button
                    onClick={() => runAnalysis()}
                    className="px-5 py-2 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-semibold tracking-wide uppercase transition-all shadow-lg shadow-emerald-600/30 flex items-center gap-2"
                  >
                    <Activity className="w-4 h-4" />
                    <span>Start Analysis</span>
                  </button>
                </div>
              </div>
            )}

            {/* Quick Test Samples */}
            <div className="p-5 rounded-xl bg-gray-900/40 border border-gray-800/80">
              <p className="text-xs font-semibold uppercase tracking-wider text-gray-400 mb-3">
                {t.quickDemo}
              </p>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <button
                  onClick={() => loadSample('real')}
                  className="p-3 rounded-lg bg-gray-800/60 hover:bg-gray-800 border border-gray-700/60 text-left transition-all flex items-center justify-between group"
                >
                  <div className="flex items-center gap-2.5">
                    <ShieldCheck className="w-4 h-4 text-emerald-400" />
                    <span className="text-xs font-medium text-gray-200">{t.sampleReal}</span>
                  </div>
                  <span className="text-[11px] text-gray-500 group-hover:text-gray-300">sample_real_video.mp4 →</span>
                </button>
                <button
                  onClick={() => loadSample('fake')}
                  className="p-3 rounded-lg bg-gray-800/60 hover:bg-gray-800 border border-gray-700/60 text-left transition-all flex items-center justify-between group"
                >
                  <div className="flex items-center gap-2.5">
                    <ShieldAlert className="w-4 h-4 text-rose-400" />
                    <span className="text-xs font-medium text-gray-200">{t.sampleFake}</span>
                  </div>
                  <span className="text-[11px] text-gray-500 group-hover:text-gray-300">sample_fake_video.mp4 →</span>
                </button>
              </div>
            </div>
          </div>
        )}

        {/* STEP 2: IN-PROGRESS ANALYSIS PROGRESS */}
        {analyzing && (
          <div className="max-w-xl mx-auto py-12 px-6 rounded-2xl bg-gray-900/80 border border-gray-800 text-center space-y-6">
            <div className="relative w-20 h-20 mx-auto">
              <div className="absolute inset-0 rounded-full border-4 border-blue-500/20 animate-ping"></div>
              <div className="w-20 h-20 rounded-full border-4 border-blue-500 border-t-transparent animate-spin flex items-center justify-center">
                <Activity className="w-8 h-8 text-blue-400" />
              </div>
            </div>

            <div>
              <h3 className="text-lg font-bold text-white">{t.analyzingText}</h3>
              <p className="text-xs text-blue-400 font-mono mt-1">
                {t.steps[analysisStep] || t.steps[0]}
              </p>
            </div>

            <div className="space-y-2 text-left bg-gray-950/60 p-4 rounded-xl border border-gray-800 text-xs">
              {t.steps.map((st, i) => (
                <div key={i} className="flex items-center gap-2">
                  {i < analysisStep ? (
                    <CheckCircle2 className="w-4 h-4 text-emerald-400 shrink-0" />
                  ) : i === analysisStep ? (
                    <div className="w-4 h-4 rounded-full border-2 border-blue-400 border-t-transparent animate-spin shrink-0" />
                  ) : (
                    <div className="w-4 h-4 rounded-full border border-gray-700 shrink-0" />
                  )}
                  <span className={i <= analysisStep ? "text-gray-200" : "text-gray-500"}>{st}</span>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* STEP 3: RESULT VIEW */}
        {result && (
          <div className="space-y-6">
            {/* Top Verdict & Risk Card */}
            {(() => {
              const vStyle = getVerdictStyle(result.label);
              const VerdictIcon = vStyle.icon;

              return (
                <div className={`p-6 sm:p-8 rounded-2xl border ${vStyle.bg} transition-all shadow-2xl`}>
                  <div className="flex flex-col md:flex-row items-start md:items-center justify-between gap-6">
                    <div className="flex items-start gap-4">
                      <div className="p-3.5 rounded-2xl bg-black/40 border border-white/10 shrink-0">
                        <VerdictIcon className="w-10 h-10" />
                      </div>
                      <div>
                        <div className="flex items-center gap-2">
                          <span className={`text-xs uppercase font-bold tracking-wider px-3 py-1 rounded-full border ${vStyle.badge}`}>
                            {result.label}
                          </span>
                          {result.is_demo_mode && (
                            <span className="text-[10px] font-bold px-2 py-0.5 rounded bg-amber-500/20 text-amber-300 border border-amber-500/40">
                              DEMO MODE
                            </span>
                          )}
                        </div>
                        <h2 className="text-2xl sm:text-3xl font-extrabold text-white mt-1">
                          {activeTexts.verdict_title}
                        </h2>
                        <p className="text-xs sm:text-sm text-gray-300 mt-1 max-w-xl">
                          {activeTexts.verdict_desc}
                        </p>
                      </div>
                    </div>

                    {/* Threat Score Gauge */}
                    <div className="w-full md:w-60 bg-black/50 p-4 rounded-xl border border-white/10 text-center">
                      <span className="text-xs text-gray-400 font-medium uppercase tracking-wider block">
                        {t.riskScoreLabel}
                      </span>
                      <div className="text-4xl font-black text-white mt-1">
                        {result.risk_score}<span className="text-lg font-normal text-gray-400">/100</span>
                      </div>
                      <div className="w-full bg-gray-800 rounded-full h-2.5 mt-3 overflow-hidden">
                        <div
                          className={`h-2.5 rounded-full bg-gradient-to-r ${vStyle.bar} transition-all duration-1000`}
                          style={{ width: `${result.risk_score}%` }}
                        ></div>
                      </div>
                    </div>
                  </div>

                  {/* Modality Score Bars */}
                  <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 mt-6 pt-6 border-t border-white/10">
                    <div className="bg-black/30 p-3 rounded-lg border border-white/5">
                      <div className="flex justify-between text-xs text-gray-400 mb-1">
                        <span>{t.visualScore}</span>
                        <span className="font-semibold text-white">{result.modality_scores.video}%</span>
                      </div>
                      <div className="w-full bg-gray-800 h-1.5 rounded-full overflow-hidden">
                        <div
                          className="bg-blue-400 h-1.5 rounded-full"
                          style={{ width: `${result.modality_scores.video}%` }}
                        ></div>
                      </div>
                    </div>

                    <div className="bg-black/30 p-3 rounded-lg border border-white/5">
                      <div className="flex justify-between text-xs text-gray-400 mb-1">
                        <span>{t.audioScore}</span>
                        <span className="font-semibold text-white">{result.modality_scores.audio}%</span>
                      </div>
                      <div className="w-full bg-gray-800 h-1.5 rounded-full overflow-hidden">
                        <div
                          className="bg-purple-400 h-1.5 rounded-full"
                          style={{ width: `${result.modality_scores.audio}%` }}
                        ></div>
                      </div>
                    </div>

                    <div className="bg-black/30 p-3 rounded-lg border border-white/5">
                      <div className="flex justify-between text-xs text-gray-400 mb-1">
                        <span>{t.lipsyncScore}</span>
                        <span className="font-semibold text-white">
                          {result.modality_scores.lipsync !== null ? `${result.modality_scores.lipsync}%` : "N/A"}
                        </span>
                      </div>
                      <div className="w-full bg-gray-800 h-1.5 rounded-full overflow-hidden">
                        <div
                          className="bg-amber-400 h-1.5 rounded-full"
                          style={{ width: `${result.modality_scores.lipsync || 0}%` }}
                        ></div>
                      </div>
                    </div>
                  </div>
                </div>
              );
            })()}

            {/* Middle Grid: Grad-CAM Heatmap & Why Reasons */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {/* Heatmap Inspector */}
              <div className="p-6 rounded-2xl bg-[#111827] border border-gray-800 space-y-4">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <Eye className="w-5 h-5 text-blue-400" />
                    <h3 className="text-base font-bold text-white">{t.heatmapTitle}</h3>
                  </div>
                  {result.heatmap_base64 && (
                    <span className="text-[11px] text-gray-400 bg-gray-800 px-2 py-0.5 rounded">
                      ViT Layer Norm Saliency
                    </span>
                  )}
                </div>

                <p className="text-xs text-gray-400">{t.heatmapDesc}</p>

                <div className="relative aspect-square max-h-72 w-full mx-auto rounded-xl overflow-hidden bg-black flex items-center justify-center border border-gray-800">
                  {result.heatmap_base64 ? (
                    <img
                      src={result.heatmap_base64}
                      alt="Grad-CAM Deepfake Heatmap"
                      className="w-full h-full object-contain"
                    />
                  ) : (
                    <div className="text-center p-6 text-gray-500 text-xs">
                      <FileAudio className="w-10 h-10 mx-auto text-gray-600 mb-2" />
                      Pure Audio clip analyzed. Visual heatmaps are generated for video frames.
                    </div>
                  )}
                </div>
              </div>

              {/* Forensic Reasons */}
              <div className="p-6 rounded-2xl bg-[#111827] border border-gray-800 space-y-4 flex flex-col justify-between">
                <div>
                  <div className="flex items-center gap-2 mb-3">
                    <FileSearch className="w-5 h-5 text-indigo-400" />
                    <h3 className="text-base font-bold text-white">{t.whyLabel}</h3>
                  </div>

                  <ul className="space-y-3">
                    {activeTexts.reasons.map((reason, idx) => (
                      <li key={idx} className="flex items-start gap-3 text-xs sm:text-sm text-gray-300 bg-gray-900/60 p-3 rounded-xl border border-gray-800">
                        <span className="w-5 h-5 rounded-full bg-blue-500/20 text-blue-400 flex items-center justify-center font-bold text-xs shrink-0 mt-0.5">
                          {idx + 1}
                        </span>
                        <span>{reason}</span>
                      </li>
                    ))}
                  </ul>
                </div>

                <div className="pt-4 border-t border-gray-800 text-[11px] text-gray-400 flex items-center gap-2">
                  <Info className="w-4 h-4 text-gray-500 shrink-0" />
                  <span>Analyzed {result.metadata?.frames_analyzed || 0} frames ({result.metadata?.duration_seconds || 0}s media duration).</span>
                </div>
              </div>
            </div>

            {/* Bottom Card: Safety Action Protocol (Indian Cyber Advisory) */}
            <div className="p-6 rounded-2xl bg-gradient-to-r from-red-950/40 via-gray-900 to-gray-900 border border-red-500/30 space-y-4">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <ShieldAlert className="w-5 h-5 text-red-400" />
                  <h3 className="text-base font-bold text-white">{t.safetyLabel}</h3>
                </div>
                <div className="flex items-center gap-2 text-xs font-semibold text-red-300 bg-red-950/60 border border-red-500/30 px-3 py-1 rounded-lg">
                  <PhoneCall className="w-3.5 h-3.5" />
                  <span>1930</span>
                </div>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                {activeTexts.what_to_do.map((step, idx) => (
                  <div key={idx} className="p-3.5 rounded-xl bg-gray-900/90 border border-gray-800 flex items-start gap-2.5">
                    <span className="w-5 h-5 rounded-full bg-red-500/20 text-red-400 flex items-center justify-center font-bold text-xs shrink-0 mt-0.5">
                      !
                    </span>
                    <p className="text-xs text-gray-300 leading-relaxed">{step}</p>
                  </div>
                ))}
              </div>

              <div className="flex flex-wrap items-center justify-between pt-2 text-xs text-gray-400 gap-2">
                <span>{activeTexts.helpline_text || "National Cyber Crime Helpline: 1930"}</span>
                <a
                  href="https://cybercrime.gov.in"
                  target="_blank"
                  rel="noreferrer"
                  className="text-blue-400 hover:text-blue-300 flex items-center gap-1 underline"
                >
                  cybercrime.gov.in <ExternalLink className="w-3 h-3" />
                </a>
              </div>
            </div>

            {/* Scan Another Button */}
            <div className="text-center pt-4">
              <button
                onClick={() => {
                  setResult(null);
                  setFile(null);
                  setFilePreview(null);
                }}
                className="px-6 py-2.5 rounded-xl bg-gray-800 hover:bg-gray-700 text-white text-sm font-semibold transition-all border border-gray-700 shadow-md inline-flex items-center gap-2"
              >
                <RefreshCw className="w-4 h-4" />
                <span>{t.scanAnother}</span>
              </button>
            </div>
          </div>
        )}
      </main>

      {/* Footer */}
      <footer className="border-t border-gray-800/80 bg-[#0F172A]/50 py-4 px-6 text-center text-xs text-gray-500">
        <p>{t.privacyNotice}</p>
        <p className="mt-1 text-[11px] text-gray-600">
          Deepfake Shield • Powered by FastAPI, PyTorch (ViT + Wav2Vec2), & React (Vite)
        </p>
      </footer>
    </div>
  );
}
