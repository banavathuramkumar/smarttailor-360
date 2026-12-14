import React, { useEffect, useMemo, useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { toast } from 'react-toastify';
import {
  AlertCircle,
  ArrowLeft,
  ArrowRight,
  CheckCircle2,
  LayoutDashboard,
  Loader2,
  PanelLeftClose,
  PanelLeftOpen,
  Ruler,
  Scale,
  User,
} from 'lucide-react';
import { api } from '../../services/api';
import BodyViewer3D from '../../three/BodyViewer3D';
import { Step3Upload, Step4Validation } from './StepUploadAndValidation';
import {
  Step10FinalDashboard,
  Step7Measurements,
  Step8Garments,
  Step9Fabric,
} from './StepResultsAndGarments';

const STEPS = [
  { num: 1, title: 'Clothing Profile', desc: 'Select garment & measurement profile' },
  { num: 2, title: 'Body Information', desc: 'Enter height, weight, and age' },
  { num: 3, title: 'Upload Photos', desc: 'Front and side full-body views' },
  { num: 4, title: 'Quality Check', desc: 'Computer Vision photo validation' },
  { num: 5, title: 'Body Analysis', desc: 'Pose landmarks & proportion extraction' },
  { num: 6, title: '3D Body Model', desc: 'Interactive 3D wireframe measurements' },
  { num: 7, title: 'Measurements', desc: 'Review & refine upper/lower body' },
  { num: 8, title: 'Garments', desc: 'Choose clothing styles & fit' },
  { num: 9, title: 'Fabric Estimate', desc: 'Pattern-geometry yardage calculation' },
  { num: 10, title: 'Final Report', desc: 'Download & share 4-page PDF' },
];

export default function MeasurementWizard({ initialSessionId = null, onGoHome, onExitToDashboard }) {
  const [sidebarOpen, setSidebarOpen] = useState(
    typeof window !== 'undefined' ? window.innerWidth >= 1024 : true
  );
  const [step, setStep] = useState(1);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  // Step 1 & 2 state
  const [customerName, setCustomerName] = useState('');
  const [gender, setGender] = useState('male');
  const [heightCm, setHeightCm] = useState('175');
  const [weightKg, setWeightKg] = useState('70');
  const [age, setAge] = useState('28');
  const [unit, setUnit] = useState('cm');

  // Step 3 & 4 state
  const [frontFile, setFrontFile] = useState(null);
  const [sideFile, setSideFile] = useState(null);
  const [frontPreview, setFrontPreview] = useState('');
  const [sidePreview, setSidePreview] = useState('');
  const [consentGiven, setConsentGiven] = useState(false);
  const [saveProfile, setSaveProfile] = useState(false);
  const [validationResult, setValidationResult] = useState(null);

  // Backend Session & Analysis state
  const [session, setSession] = useState(null);
  const [analysisStages, setAnalysisStages] = useState([]);
  const [posePreviews, setPosePreviews] = useState({ front: '', side: '' });
  const [measurements, setMeasurements] = useState([]);
  const [analysisMode, setAnalysisMode] = useState('');
  const [warnings, setWarnings] = useState([]);

  // Step 8 & 9 state
  const [catalog, setCatalog] = useState([]);
  const [selectedGarments, setSelectedGarments] = useState([]);
  const [estimatedGarments, setEstimatedGarments] = useState([]);
  const [totalFabric, setTotalFabric] = useState(0);

  useEffect(() => {
    if (!initialSessionId) return;
    (async () => {
      setLoading(true);
      try {
        const s = await api.getSession(initialSessionId);
        setSession(s);
        setGender(s.gender);
        setCustomerName(s.customer_name || '');
        setHeightCm(String(s.height_cm));
        setWeightKg(String(s.weight_kg));
        setAge(String(s.age));
        setUnit(s.unit_preference || 'cm');
        setMeasurements(s.measurements || []);
        setAnalysisMode(s.analysis_mode || '');
        setWarnings(s.warnings || []);
        setEstimatedGarments(s.garments || []);
        setSelectedGarments(s.garments || []);
        setTotalFabric(
          (s.garments || []).reduce((acc, g) => acc + (g.estimated_fabric_meters || 0), 0)
        );
        const cat = await api.getGarmentCatalog(s.gender);
        setCatalog(cat.categories || []);
        setStep(s.garments?.length ? 10 : s.measurements?.length ? 6 : 1);
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    })();
  }, [initialSessionId]);

  const loadCatalog = async (g = gender) => {
    try {
      const res = await api.getGarmentCatalog(g);
      setCatalog(res.categories || []);
    } catch (err) {
      const msg = err.message || 'Could not load garment catalog.';
      setError(msg);
      toast.error(msg);
    }
  };

  useEffect(() => {
    loadCatalog(gender);
  }, [gender]);

  useEffect(() => {
    if (step === 8 && catalog.length === 0) {
      loadCatalog(gender);
    }
  }, [step, gender, catalog.length]);

  const measurementsMap = useMemo(() => {
    const map = {};
    for (const m of measurements) {
      map[m.key] = m.effective_cm ?? m.corrected_cm ?? m.estimated_cm;
    }
    return map;
  }, [measurements]);

  const handleSetFront = (f) => {
    setFrontFile(f);
    setFrontPreview(f ? URL.createObjectURL(f) : '');
    setValidationResult(null);
  };

  const handleSetSide = (f) => {
    setSideFile(f);
    setSidePreview(f ? URL.createObjectURL(f) : '');
    setValidationResult(null);
  };

  const ensureSessionCreated = async () => {
    if (session) return session;
    const created = await api.createSession({
      customer_name: customerName.trim() || 'Guest User',
      gender,
      height_cm: Number(heightCm),
      weight_kg: Number(weightKg),
      age: Number(age),
      unit_preference: unit,
      consent_given: consentGiven,
      save_profile: saveProfile,
    });
    setSession(created);
    return created;
  };

  const runAnalysisPipeline = async (demoMode = false) => {
    setError('');
    setLoading(true);
    setStep(5);
    setAnalysisStages([
      { stage: 1, label: 'Loading photographs', status: 'running' },
      { stage: 2, label: 'Image preprocessing', status: 'pending' },
      { stage: 3, label: 'Detecting human body landmarks', status: 'pending' },
      { stage: 4, label: 'Extracting body proportions', status: 'pending' },
      { stage: 5, label: 'Estimating body dimensions', status: 'pending' },
      { stage: 6, label: 'Validating measurement outputs', status: 'pending' },
    ]);

    try {
      const s = await ensureSessionCreated();
      const res = await api.analyzeBody(s.id, demoMode);
      setAnalysisStages(res.processing_stages || []);
      setPosePreviews({
        front: res.front_pose_preview || validationResult?.front_pose_preview || '',
        side: res.side_pose_preview || validationResult?.side_pose_preview || '',
      });
      setMeasurements(res.measurements || []);
      setAnalysisMode(res.analysis_mode || '');
      setWarnings(res.warnings || []);
      toast.success('Body analysis complete!');
    } catch (err) {
      setError(err.message);
      toast.error(err.message || 'Body analysis failed. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const notifyRequirement = (msg) => {
    setError(msg);
    toast.warning(msg);
  };

  const handleNext = async () => {
    setError('');

    if (step === 2) {
      const h = Number(heightCm);
      const w = Number(weightKg);
      const a = Number(age);
      if (Number.isNaN(h) || h < 100 || h > 240) {
        notifyRequirement('Height must be between 100 cm and 240 cm.');
        return;
      }
      if (Number.isNaN(w) || w < 25 || w > 250) {
        notifyRequirement('Weight must be between 25 kg and 250 kg.');
        return;
      }
      if (Number.isNaN(a) || a < 10 || a > 110) {
        notifyRequirement('Age must be between 10 and 110 years.');
        return;
      }
      setStep(3);
      return;
    }

    if (step === 3) {
      if (!consentGiven) {
        notifyRequirement('Please provide explicit consent before uploading or processing photographs.');
        return;
      }
      if (!frontFile || !sideFile) {
        notifyRequirement('Please upload both Front View and Side View photographs, or click "Run Demonstration Mode".');
        return;
      }
      setLoading(true);
      try {
        const s = await ensureSessionCreated();
        const valRes = await api.uploadImages(s.id, {
          frontFile,
          sideFile,
          consentGiven,
          saveProfile,
        });
        setValidationResult(valRes);
        setPosePreviews({
          front: valRes.front_pose_preview || '',
          side: valRes.side_pose_preview || '',
        });
        if (valRes.can_proceed) {
          toast.success('Photos passed quality validation!');
        } else {
          toast.warning('One or more photos need attention. Check the quality report.');
        }
        setStep(4);
      } catch (err) {
        setError(err.message);
        toast.error(err.message || 'Image upload failed.');
      } finally {
        setLoading(false);
      }
      return;
    }

    if (step === 4) {
      if (!validationResult?.can_proceed) {
        notifyRequirement('Please re-upload valid photos or choose Use Demo Mode to proceed.');
        return;
      }
      await runAnalysisPipeline(false);
      return;
    }

    if (step === 8) {
      if (selectedGarments.length === 0) {
        notifyRequirement('Please select at least one garment to calculate fabric requirements.');
        return;
      }
      setLoading(true);
      try {
        const res = await api.saveGarments(
          session.id,
          selectedGarments.map((g) => ({
            garment_type: g.garment_type,
            design: g.design,
            sleeve_type: g.sleeve_type,
            fit_preference: g.fit_preference,
            length_preference: g.length_preference,
            fabric_width_inches: g.fabric_width_inches,
            seam_allowance_cm: g.seam_allowance_cm ?? 1.5,
            cutting_allowance_pct: g.cutting_allowance_pct ?? 10,
          }))
        );
        setEstimatedGarments(res.garments || []);
        setTotalFabric(res.total_fabric_meters || 0);
        toast.success(`Fabric estimate ready (${res.total_fabric_meters || 0} m total).`);
        setStep(9);
      } catch (err) {
        setError(err.message);
        toast.error(err.message || 'Failed to estimate fabric.');
      } finally {
        setLoading(false);
      }
      return;
    }

    if (step < 10) setStep((prev) => prev + 1);
  };

  const handleSaveMeasurementEdits = async (updates) => {
    const res = await api.updateMeasurements(session.id, updates);
    setMeasurements(res.measurements || []);
  };

  const resetWizard = () => {
    setSession(null);
    setFrontFile(null);
    setSideFile(null);
    setFrontPreview('');
    setSidePreview('');
    setValidationResult(null);
    setMeasurements([]);
    setSelectedGarments([]);
    setEstimatedGarments([]);
    setError('');
    setStep(1);
  };

  const currentMeta = STEPS[step - 1];

  return (
    <div className="relative flex min-h-screen bg-[#060B19]">
      {/* Mobile Drawer Backdrop */}
      <AnimatePresence>
        {sidebarOpen && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={() => setSidebarOpen(false)}
            className="fixed inset-0 z-40 bg-black/60 backdrop-blur-sm lg:hidden"
          />
        )}
      </AnimatePresence>

      {/* Responsive Collapsible Sidebar (Slide-over on mobile/tablet, docked on desktop) */}
      <AnimatePresence initial={false}>
        {sidebarOpen && (
          <motion.aside
            initial={{ x: -280, opacity: 0 }}
            animate={{ x: 0, opacity: 1 }}
            exit={{ x: -280, opacity: 0 }}
            transition={{ duration: 0.24, ease: 'easeInOut' }}
            className="fixed inset-y-0 left-0 z-50 flex h-screen w-[270px] shrink-0 flex-col justify-between border-r border-slate-800/80 bg-[#050914] p-4 lg:sticky lg:top-0 lg:z-auto"
          >
            <div>
              <div className="flex items-center justify-between border-b border-slate-800/70 pb-4">
                <button
                  type="button"
                  onClick={onGoHome}
                  className="flex cursor-pointer items-center gap-2.5 text-left hover:opacity-90"
                  title="Go to Home"
                >
                  <img
                    src="/logo.png"
                    alt="SmartTailor 360 Logo"
                    className="h-9 w-9 object-contain drop-shadow-[0_0_8px_rgba(34,211,238,0.4)]"
                  />
                  <span className="font-display text-base font-bold text-white">
                    SmartTailor <span className="text-cyan-400">360</span>
                  </span>
                </button>
                <button
                  type="button"
                  onClick={() => setSidebarOpen(false)}
                  className="cursor-pointer rounded-lg border border-slate-800 p-1.5 text-slate-400 hover:border-slate-700 hover:text-white"
                  title="Close Sidebar"
                >
                  <PanelLeftClose className="h-4 w-4" />
                </button>
              </div>

              <div className="mt-4 max-h-[calc(100vh-170px)] space-y-1 overflow-y-auto pr-1">
                {STEPS.map((s) => {
                  const isCurrent = s.num === step;
                  const isDone = s.num < step;
                  return (
                    <button
                      key={s.num}
                      type="button"
                      disabled={s.num > step && !session}
                      onClick={() => {
                        if (s.num <= step || (session && measurements.length > 0)) {
                          setStep(s.num);
                          if (window.innerWidth < 1024) setSidebarOpen(false);
                        }
                      }}
                      className={`flex w-full cursor-pointer items-center gap-3 rounded-xl px-3 py-2 text-left text-xs transition ${
                        isCurrent
                          ? 'border border-cyan-500/40 bg-cyan-500/15 font-semibold text-white'
                          : isDone
                          ? 'text-slate-300 hover:bg-slate-900/80'
                          : 'text-slate-500'
                      }`}
                    >
                      <span
                        className={`flex h-6 w-6 shrink-0 items-center justify-center rounded-full text-[11px] font-bold ${
                          isCurrent
                            ? 'bg-cyan-500 text-slate-950'
                            : isDone
                            ? 'bg-emerald-500/20 text-emerald-400'
                            : 'bg-slate-800 text-slate-500'
                        }`}
                      >
                        {isDone ? '✓' : s.num}
                      </span>
                      <span className="truncate">{s.title}</span>
                    </button>
                  );
                })}
              </div>
            </div>

            <div className="border-t border-slate-800/80 pt-3">
              {onExitToDashboard && (
                <button
                  type="button"
                  onClick={onExitToDashboard}
                  className="flex w-full cursor-pointer items-center gap-2 rounded-xl border border-slate-800 bg-slate-900/60 px-3 py-2 text-xs font-medium text-slate-300 hover:border-slate-700 hover:text-white"
                >
                  <LayoutDashboard className="h-4 w-4 text-cyan-400" />
                  My Reports
                </button>
              )}
            </div>
          </motion.aside>
        )}
      </AnimatePresence>

      {/* Main Content */}
      <div className="min-w-0 flex-1 px-4 py-5 sm:px-6 lg:px-8">
        <div className="mx-auto max-w-5xl">
          <div className="glass-card mb-6 flex flex-wrap items-center justify-between gap-3 rounded-2xl p-4">
            <div className="flex items-center gap-3">
              {!sidebarOpen && (
                <button
                  type="button"
                  onClick={() => setSidebarOpen(true)}
                  className="cursor-pointer rounded-xl border border-cyan-500/30 bg-cyan-500/10 p-2 text-cyan-300 hover:bg-cyan-500/20"
                  title="Open Sidebar"
                >
                  <PanelLeftOpen className="h-4 w-4" />
                </button>
              )}
              <div>
                <span className="text-xs font-bold uppercase tracking-wider text-cyan-400">
                  Step {step} of {STEPS.length}
                </span>
                <h1 className="font-display text-base font-bold text-white sm:text-xl">
                  {currentMeta.title}
                </h1>
                <p className="text-xs text-slate-400">{currentMeta.desc}</p>
              </div>
            </div>

            {!sidebarOpen && (
              <button
                type="button"
                onClick={onGoHome}
                className="flex cursor-pointer items-center gap-2 rounded-xl border border-slate-700 px-3 py-1.5 text-xs font-medium text-slate-300 hover:bg-slate-800"
              >
                <img src="/logo.png" alt="" className="h-5 w-5 object-contain" />
                <span className="hidden sm:inline">SmartTailor 360</span>
              </button>
            )}
          </div>

          <div className="mb-6 h-1.5 w-full overflow-hidden rounded-full bg-slate-800">
            <motion.div
              className="h-full rounded-full bg-gradient-to-r from-cyan-400 to-blue-500"
              initial={false}
              animate={{ width: `${(step / STEPS.length) * 100}%` }}
              transition={{ duration: 0.35, ease: 'easeOut' }}
            />
          </div>

          {error && (
            <div className="mb-6 flex items-center gap-2.5 rounded-xl border border-red-500/40 bg-red-500/10 p-4 text-sm text-red-300">
              <AlertCircle className="h-5 w-5 shrink-0" />
              <span>{error}</span>
            </div>
          )}

          <AnimatePresence mode="wait">
            <motion.div
              key={step}
              initial={{ opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -12 }}
              transition={{ duration: 0.25, ease: 'easeOut' }}
            >
              {step === 1 && (
                <div className="space-y-6 text-center">
                  <div>
                    <h2 className="font-display text-2xl font-bold text-white sm:text-3xl">
                      Let's Get Your Perfect Fit
                    </h2>
                    <p className="mt-1.5 text-sm text-slate-400">
                      Which clothing profile should we use? This sets garment categories and tailoring patterns.
                    </p>
                  </div>

                  <div className="mx-auto grid max-w-2xl gap-5 sm:grid-cols-2">
                    {[
                      {
                        id: 'male',
                        label: 'Male',
                        desc: 'Shirts, T-Shirts, Blazers, Formal & Casual Trousers, Jeans, Shorts, Kurta',
                        accent: 'border-cyan-400 bg-cyan-500/10 glow-blue',
                      },
                      {
                        id: 'female',
                        label: 'Female',
                        desc: 'Blouses, Shirts, Tops, Kurtis, Dresses, Trousers, Jeans, Skirts & Traditional',
                        accent: 'border-violet-500 bg-violet-500/10 glow-violet',
                      },
                    ].map((opt) => {
                      const active = gender === opt.id;
                      return (
                        <button
                          key={opt.id}
                          type="button"
                          onClick={() => setGender(opt.id)}
                          className={`glass-card flex cursor-pointer flex-col items-center rounded-3xl p-6 sm:p-7 text-center transition ${
                            active ? opt.accent : 'hover:border-slate-600'
                          }`}
                        >
                          <div className="mb-4 flex h-20 w-20 sm:h-24 sm:w-24 items-center justify-center rounded-full border border-slate-700 bg-slate-900/80">
                            <User className={`h-10 w-10 sm:h-12 sm:w-12 ${opt.id === 'male' ? 'text-cyan-400' : 'text-violet-400'}`} />
                          </div>
                          <div className="text-xl font-bold text-white">{opt.label}</div>
                          <p className="mt-2 text-xs text-slate-400">{opt.desc}</p>
                        </button>
                      );
                    })}
                  </div>
                </div>
              )}

              {step === 2 && (
                <div className="mx-auto max-w-3xl space-y-6">
                  <div className="text-center">
                    <h2 className="font-display text-2xl font-bold text-white sm:text-3xl">
                      Tell Us About Your Body
                    </h2>
                    <p className="mt-1.5 text-sm text-slate-400">
                      Height calibrates pixel-to-centimetre scale in your photos; weight provides supporting context for our ML model.
                    </p>
                  </div>

                  <div className="grid gap-4 sm:grid-cols-2">
                    <div className="glass-card rounded-2xl p-5 sm:col-span-2">
                      <label className="text-xs font-semibold uppercase tracking-wider text-slate-400">
                        Customer Name (for PDF Report)
                      </label>
                      <input
                        type="text"
                        value={customerName}
                        onChange={(e) => setCustomerName(e.target.value)}
                        placeholder="e.g. Aarav Sharma"
                        className="mt-2 w-full rounded-xl border border-slate-700 bg-slate-950 px-4 py-3 text-base text-white focus:border-cyan-500 focus:outline-none"
                      />
                    </div>

                    <div className="glass-card rounded-2xl p-5">
                      <label className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-cyan-400">
                        <Ruler className="h-4 w-4" /> Height (cm)
                      </label>
                      <input
                        type="number"
                        min={100}
                        max={240}
                        value={heightCm}
                        onChange={(e) => setHeightCm(e.target.value)}
                        className="mt-2 w-full rounded-xl border border-slate-700 bg-slate-950 px-4 py-3 text-xl font-bold text-white focus:border-cyan-500 focus:outline-none"
                      />
                      <span className="mt-1.5 block text-[11px] text-slate-400">Valid range: 100 – 240 cm</span>
                    </div>

                    <div className="glass-card rounded-2xl p-5">
                      <label className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-violet-400">
                        <Scale className="h-4 w-4" /> Weight (kg)
                      </label>
                      <input
                        type="number"
                        min={25}
                        max={250}
                        value={weightKg}
                        onChange={(e) => setWeightKg(e.target.value)}
                        className="mt-2 w-full rounded-xl border border-slate-700 bg-slate-950 px-4 py-3 text-xl font-bold text-white focus:border-cyan-500 focus:outline-none"
                      />
                      <span className="mt-1.5 block text-[11px] text-slate-400">Valid range: 25 – 250 kg</span>
                    </div>

                    <div className="glass-card rounded-2xl p-5">
                      <label className="text-xs font-semibold uppercase tracking-wider text-slate-400">
                        Age (years)
                      </label>
                      <input
                        type="number"
                        min={10}
                        max={110}
                        value={age}
                        onChange={(e) => setAge(e.target.value)}
                        className="mt-2 w-full rounded-xl border border-slate-700 bg-slate-950 px-4 py-3 text-xl font-bold text-white focus:border-cyan-500 focus:outline-none"
                      />
                    </div>

                    <div className="glass-card rounded-2xl p-5">
                      <label className="text-xs font-semibold uppercase tracking-wider text-slate-400">
                        Preferred Display Unit
                      </label>
                      <div className="mt-2 grid grid-cols-2 gap-2">
                        {['cm', 'in'].map((u) => (
                          <button
                            key={u}
                            type="button"
                            onClick={() => setUnit(u)}
                            className={`cursor-pointer rounded-xl border py-3 text-xs sm:text-sm font-bold uppercase transition ${
                              unit === u
                                ? 'border-cyan-500 bg-cyan-600/20 text-white'
                                : 'border-slate-700 bg-slate-950 text-slate-400'
                            }`}
                          >
                            {u === 'cm' ? 'Centimetres (cm)' : 'Inches (in)'}
                          </button>
                        ))}
                      </div>
                    </div>
                  </div>
                </div>
              )}

              {step === 3 && (
                <Step3Upload
                  frontFile={frontFile}
                  sideFile={sideFile}
                  frontPreview={frontPreview}
                  sidePreview={sidePreview}
                  consentGiven={consentGiven}
                  saveProfile={saveProfile}
                  onSetFront={handleSetFront}
                  onSetSide={handleSetSide}
                  onSetConsent={setConsentGiven}
                  onSetSaveProfile={setSaveProfile}
                  onUseDemoMode={() => {
                    if (!consentGiven) setConsentGiven(true);
                    runAnalysisPipeline(true);
                  }}
                />
              )}

              {step === 4 && (
                <Step4Validation
                  validationResult={validationResult}
                  onReupload={() => setStep(3)}
                  onProceedDemo={() => runAnalysisPipeline(true)}
                />
              )}

              {step === 5 && (
                <div className="space-y-6">
                  <div className="text-center">
                    <h2 className="font-display text-2xl font-bold text-white sm:text-3xl">
                      Analyzing Your Body Dimensions
                    </h2>
                    <p className="mt-1.5 text-sm text-slate-400">
                      Computer Vision pose detection, silhouette segmentation, and Amazon BodyM ML regression.
                    </p>
                  </div>

                  <div className="grid gap-6 lg:grid-cols-12">
                    <div className="glass-card space-y-3 rounded-2xl p-5 lg:col-span-5">
                      {analysisStages.map((st) => (
                        <div
                          key={st.stage}
                          className="flex items-start gap-3 rounded-xl border border-slate-800 bg-slate-900/60 p-3"
                        >
                          {st.status === 'completed' ? (
                            <CheckCircle2 className="mt-0.5 h-5 w-5 shrink-0 text-emerald-400" />
                          ) : st.status === 'running' ? (
                            <Loader2 className="mt-0.5 h-5 w-5 shrink-0 animate-spin text-cyan-400" />
                          ) : (
                            <div className="mt-1 h-4 w-4 shrink-0 rounded-full border border-slate-600" />
                          )}
                          <div>
                            <div className="text-sm font-semibold text-white">{st.label}</div>
                            {st.detail && <div className="text-xs text-slate-400">{st.detail}</div>}
                          </div>
                        </div>
                      ))}
                    </div>

                    <div className="glass-card grid gap-4 rounded-2xl p-5 sm:grid-cols-2 lg:col-span-7">
                      <div>
                        <div className="mb-2 text-xs font-semibold uppercase text-cyan-400">
                          Front Pose Landmarks
                        </div>
                        {posePreviews.front || frontPreview ? (
                          <img
                            src={posePreviews.front || frontPreview}
                            alt="Front pose analysis"
                            className="max-h-80 w-full rounded-xl bg-slate-950 object-contain"
                          />
                        ) : (
                          <div className="flex h-56 sm:h-64 items-center justify-center rounded-xl border border-slate-800 bg-slate-950 text-xs text-slate-500">
                            ML Model Mode (Amazon BodyM)
                          </div>
                        )}
                      </div>
                      <div>
                        <div className="mb-2 text-xs font-semibold uppercase text-violet-400">
                          Side Pose Landmarks
                        </div>
                        {posePreviews.side || sidePreview ? (
                          <img
                            src={posePreviews.side || sidePreview}
                            alt="Side pose analysis"
                            className="max-h-80 w-full rounded-xl bg-slate-950 object-contain"
                          />
                        ) : (
                          <div className="flex h-56 sm:h-64 items-center justify-center rounded-xl border border-slate-800 bg-slate-950 text-xs text-slate-500">
                            ML Model Mode (Amazon BodyM)
                          </div>
                        )}
                      </div>
                    </div>
                  </div>
                </div>
              )}

              {step === 6 && (
                <div className="space-y-4">
                  <div>
                    <h2 className="font-display text-2xl font-bold text-white">
                      Interactive 3D Wireframe Body
                    </h2>
                    <p className="text-sm text-slate-400">
                      Click any measurement card below to highlight its 3D loop or directional line on your model.
                    </p>
                  </div>
                  <BodyViewer3D
                    gender={gender}
                    measurementsMap={measurementsMap}
                    unit={unit}
                    height={440}
                  />
                </div>
              )}

              {step === 7 && (
                <Step7Measurements
                  measurements={measurements}
                  unit={unit}
                  analysisMode={analysisMode}
                  warnings={warnings}
                  onSaveEdits={handleSaveMeasurementEdits}
                />
              )}

              {step === 8 && (
                <Step8Garments
                  catalog={catalog}
                  selectedGarments={selectedGarments}
                  onChangeGarments={setSelectedGarments}
                  onRetryCatalog={() => loadCatalog(gender)}
                />
              )}

              {step === 9 && (
                <Step9Fabric estimatedGarments={estimatedGarments} totalFabric={totalFabric} />
              )}

              {step === 10 && session && (
                <Step10FinalDashboard
                  session={session}
                  measurements={measurements}
                  measurementsMap={measurementsMap}
                  estimatedGarments={estimatedGarments}
                  unit={unit}
                  onEditMeasurements={() => setStep(7)}
                  onStartNew={resetWizard}
                />
              )}
            </motion.div>
          </AnimatePresence>

          {step < 10 && (
            <div className="mt-8 flex flex-wrap items-center justify-between gap-3 border-t border-slate-800/80 pt-5">
              <button
                type="button"
                disabled={step === 1 || loading}
                onClick={() => setStep((s) => Math.max(1, s - 1))}
                className="inline-flex cursor-pointer items-center gap-2 rounded-xl border border-slate-700 bg-slate-900 px-5 py-2.5 text-sm font-semibold text-slate-200 transition hover:bg-slate-800 disabled:opacity-40"
              >
                <ArrowLeft className="h-4 w-4" />
                Back
              </button>

              <button
                type="button"
                disabled={loading}
                onClick={handleNext}
                className="inline-flex cursor-pointer items-center gap-2 rounded-xl bg-gradient-to-r from-cyan-600 to-blue-600 px-6 py-2.5 text-sm font-semibold text-white shadow-lg shadow-cyan-600/25 transition hover:from-cyan-500 hover:to-blue-500 disabled:opacity-50"
              >
                {loading && <Loader2 className="h-4 w-4 animate-spin" />}
                {step === 4
                  ? 'Analyze Body'
                  : step === 8
                  ? 'Calculate Fabric'
                  : 'Continue'}
                <ArrowRight className="h-4 w-4" />
              </button>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
