import React, { useState } from 'react';
import { toast } from 'react-toastify';
import {
  AlertTriangle,
  CheckCircle2,
  FileWarning,
  ShieldCheck,
  Trash2,
  Upload,
  XCircle,
} from 'lucide-react';

const ALLOWED_TYPES = ['image/jpeg', 'image/png', 'image/webp'];
const MAX_SIZE_BYTES = 10 * 1024 * 1024;

function PhotoDropZone({ title, subtitle, guidelines, file, previewUrl, onSelect, onRemove, viewType }) {
  const [dragOver, setDragOver] = useState(false);
  const [localError, setLocalError] = useState('');

  const handleFile = (f) => {
    setLocalError('');
    if (!f) return;
    if (!ALLOWED_TYPES.includes(f.type)) {
      const msg = 'Unsupported format. Please upload JPG, JPEG, PNG, or WEBP.';
      setLocalError(msg);
      toast.error(msg);
      return;
    }
    if (f.size > MAX_SIZE_BYTES) {
      const msg = 'File exceeds 10 MB limit. Please upload a smaller image.';
      setLocalError(msg);
      toast.error(msg);
      return;
    }
    onSelect(f);
    toast.success(`${title} uploaded.`);
  };

  return (
    <div className="glass-card flex flex-col justify-between rounded-2xl p-5">
      <div>
        <div className="flex items-center justify-between">
          <div>
            <h3 className="text-base font-bold text-white">{title}</h3>
            <p className="text-xs text-slate-400">{subtitle}</p>
          </div>
          <span className="rounded-lg bg-blue-500/15 px-2.5 py-1 text-[11px] font-semibold uppercase text-blue-300">
            {viewType}
          </span>
        </div>

        {/* Pose Silhouette Guide + Checklist */}
        <div className="mt-4 grid grid-cols-12 items-center gap-3 rounded-xl border border-slate-800 bg-slate-950/60 p-3">
          <div className="col-span-4 flex justify-center">
            {viewType === 'front' ? (
              <svg viewBox="0 0 80 140" className="h-28 w-16 text-blue-400">
                <circle cx="40" cy="18" r="10" fill="currentColor" opacity="0.25" stroke="currentColor" strokeWidth="2" />
                <path d="M22 36 L58 36 L52 76 L28 76 Z" fill="currentColor" opacity="0.2" stroke="currentColor" strokeWidth="2" />
                <path d="M22 36 L10 74 M58 36 L70 74" stroke="currentColor" strokeWidth="4" strokeLinecap="round" />
                <path d="M32 76 L26 130 M48 76 L54 130" stroke="currentColor" strokeWidth="5" strokeLinecap="round" />
              </svg>
            ) : (
              <svg viewBox="0 0 80 140" className="h-28 w-16 text-violet-400">
                <circle cx="40" cy="18" r="10" fill="currentColor" opacity="0.25" stroke="currentColor" strokeWidth="2" />
                <path d="M30 36 L50 36 L48 76 L32 76 Z" fill="currentColor" opacity="0.2" stroke="currentColor" strokeWidth="2" />
                <path d="M40 38 L42 74" stroke="currentColor" strokeWidth="4" strokeLinecap="round" />
                <path d="M40 76 L40 130" stroke="currentColor" strokeWidth="5" strokeLinecap="round" />
              </svg>
            )}
          </div>
          <ul className="col-span-8 space-y-1.5 text-xs text-slate-300">
            {guidelines.map((g) => (
              <li key={g} className="flex items-start gap-1.5">
                <CheckCircle2 className="mt-0.5 h-3.5 w-3.5 shrink-0 text-emerald-400" />
                <span>{g}</span>
              </li>
            ))}
          </ul>
        </div>

        {/* Dropzone or Preview */}
        <div
          onDragOver={(e) => {
            e.preventDefault();
            setDragOver(true);
          }}
          onDragLeave={() => setDragOver(false)}
          onDrop={(e) => {
            e.preventDefault();
            setDragOver(false);
            handleFile(e.dataTransfer.files?.[0]);
          }}
          className={`mt-4 flex min-h-[170px] flex-col items-center justify-center rounded-xl border-2 border-dashed p-4 text-center transition ${
            dragOver
              ? 'border-blue-400 bg-blue-500/10'
              : 'border-slate-700 bg-slate-900/40 hover:border-slate-500'
          }`}
        >
          {previewUrl ? (
            <div className="relative flex w-full flex-col items-center">
              <img
                src={previewUrl}
                alt={`${viewType} preview`}
                className="max-h-48 rounded-lg object-contain shadow-md"
              />
              <div className="mt-3 flex items-center gap-3">
                <span className="max-w-[160px] truncate text-xs text-slate-300">{file?.name}</span>
                <button
                  type="button"
                  onClick={onRemove}
                  className="inline-flex items-center gap-1 rounded-lg border border-red-500/40 bg-red-500/10 px-2.5 py-1 text-xs font-medium text-red-300 hover:bg-red-500/20"
                >
                  <Trash2 className="h-3.5 w-3.5" />
                  Remove
                </button>
              </div>
            </div>
          ) : (
            <>
              <Upload className="h-8 w-8 text-blue-400" />
              <p className="mt-2 text-xs font-medium text-slate-200">
                Drag & drop your {viewType} photo here
              </p>
              <p className="mt-0.5 text-[11px] text-slate-400">JPG, JPEG, PNG or WEBP • Max 10 MB</p>
              <label className="mt-3 cursor-pointer rounded-xl bg-blue-600 px-4 py-1.5 text-xs font-semibold text-white transition hover:bg-blue-500">
                Browse Files
                <input
                  type="file"
                  accept=".jpg,.jpeg,.png,.webp"
                  className="hidden"
                  onChange={(e) => handleFile(e.target.files?.[0])}
                />
              </label>
            </>
          )}
        </div>

        {localError && (
          <div className="mt-2 flex items-center gap-1.5 text-xs text-red-400">
            <FileWarning className="h-3.5 w-3.5 shrink-0" />
            {localError}
          </div>
        )}
      </div>
    </div>
  );
}

export function Step3Upload({
  frontFile,
  sideFile,
  frontPreview,
  sidePreview,
  consentGiven,
  saveProfile,
  onSetFront,
  onSetSide,
  onSetConsent,
  onSetSaveProfile,
  onUseDemoMode,
}) {
  return (
    <div className="space-y-6">
      <div className="text-center">
        <h2 className="font-display text-2xl font-bold text-white sm:text-3xl">
          Upload Your Body Photographs
        </h2>
        <p className="mt-1.5 text-sm text-slate-400">
          Upload clear front and side full-body photographs for Computer Vision landmark detection.
        </p>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <PhotoDropZone
          title="A. Front View"
          subtitle="Facing directly toward the camera"
          viewType="front"
          guidelines={[
            'Full body visible from head to feet',
            'Stand straight, arms slightly away from torso',
            'Legs naturally separated, plain background',
            'Fitted, non-bulky clothing & good lighting',
          ]}
          file={frontFile}
          previewUrl={frontPreview}
          onSelect={(f) => onSetFront(f)}
          onRemove={() => onSetFront(null)}
        />
        <PhotoDropZone
          title="B. Side View"
          subtitle="Standing perpendicular (90°) to camera"
          viewType="side"
          guidelines={[
            'Full body & feet completely visible',
            'Neutral posture looking straight ahead',
            'Arms positioned naturally at sides',
            'Plain background with even lighting',
          ]}
          file={sideFile}
          previewUrl={sidePreview}
          onSelect={(f) => onSetSide(f)}
          onRemove={() => onSetSide(null)}
        />
      </div>

      {/* Good vs Bad Examples */}
      <div className="glass-card rounded-2xl p-4">
        <div className="text-xs font-bold uppercase tracking-wider text-slate-300">
          Photo Quality Checklist — Good vs. Avoid
        </div>
        <div className="mt-3 grid gap-3 sm:grid-cols-2">
          <div className="rounded-xl border border-emerald-500/30 bg-emerald-500/5 p-3 text-xs text-slate-300">
            <div className="flex items-center gap-1.5 font-semibold text-emerald-400">
              <CheckCircle2 className="h-4 w-4" /> GOOD PHOTOGRAPHS
            </div>
            <p className="mt-1 text-slate-400">
              Head-to-toe visible with margin, fitted t-shirt/leggings, bright front lighting, plain wall behind.
            </p>
          </div>
          <div className="rounded-xl border border-red-500/30 bg-red-500/5 p-3 text-xs text-slate-300">
            <div className="flex items-center gap-1.5 font-semibold text-red-400">
              <XCircle className="h-4 w-4" /> AVOID THESE
            </div>
            <p className="mt-1 text-slate-400">
              Cropped feet or head, baggy jackets/hoodies, heavy shadows, motion blur, or cluttered mirrors.
            </p>
          </div>
        </div>
      </div>

      {/* Privacy & Explicit Consent */}
      <div className="glass-card rounded-2xl border border-blue-500/30 p-5">
        <div className="flex items-start gap-3">
          <ShieldCheck className="mt-0.5 h-5 w-5 shrink-0 text-blue-400" />
          <div className="space-y-3 text-xs text-slate-300">
            <div className="font-semibold text-white">Privacy & Personal Data Consent</div>
            <p className="leading-relaxed text-slate-400">
              Body photographs are sensitive personal data. SmartTailor 360 processes your images strictly for
              measurement extraction and automatically deletes raw photographs after analysis unless you opt in below.
            </p>
            <label className="flex cursor-pointer items-center gap-2.5 text-slate-200">
              <input
                type="checkbox"
                checked={consentGiven}
                onChange={(e) => onSetConsent(e.target.checked)}
                className="h-4 w-4 rounded border-slate-600 bg-slate-900 text-blue-600"
              />
              <span>
                I explicitly consent to uploading and processing my photographs for body measurement estimation.{' '}
                <strong className="text-red-400">*</strong>
              </span>
            </label>
            <label className="flex cursor-pointer items-center gap-2.5 text-slate-400">
              <input
                type="checkbox"
                checked={saveProfile}
                onChange={(e) => onSetSaveProfile(e.target.checked)}
                className="h-4 w-4 rounded border-slate-600 bg-slate-900 text-blue-600"
              />
              <span>Optional: Keep my measurement profile in session history for future visits.</span>
            </label>
          </div>
        </div>
      </div>

      <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-slate-800 bg-slate-900/50 px-4 py-3 text-xs text-slate-400">
        <span>Don't have full-body photos ready right now? You can test the workflow in clearly labelled Demonstration Mode.</span>
        <button
          type="button"
          onClick={onUseDemoMode}
          className="rounded-lg border border-violet-500/40 bg-violet-500/15 px-3 py-1.5 font-semibold text-violet-300 transition hover:bg-violet-500/25"
        >
          Run Demonstration Mode
        </button>
      </div>
    </div>
  );
}

export function Step4Validation({ validationResult, onReupload, onProceedDemo }) {
  if (!validationResult) return null;
  const { front_quality: fq, side_quality: sq, can_proceed } = validationResult;

  const renderCard = (title, q) => (
    <div
      className={`glass-card rounded-2xl border p-5 ${
        q.passed ? 'border-emerald-500/40' : 'border-red-500/40'
      }`}
    >
      <div className="flex items-center justify-between">
        <h3 className="font-bold text-white">{title}</h3>
        {q.passed ? (
          <span className="inline-flex items-center gap-1 rounded-full bg-emerald-500/15 px-3 py-1 text-xs font-semibold text-emerald-400">
            <CheckCircle2 className="h-3.5 w-3.5" /> Passed
          </span>
        ) : (
          <span className="inline-flex items-center gap-1 rounded-full bg-red-500/15 px-3 py-1 text-xs font-semibold text-red-400">
            <XCircle className="h-3.5 w-3.5" /> Action Required
          </span>
        )}
      </div>

      <div className="mt-4 grid grid-cols-3 gap-2 text-center text-xs">
        <div className="rounded-lg bg-slate-900/70 p-2">
          <div className="text-slate-400">Sharpness</div>
          <div className="font-semibold text-white">{q.blur_score}</div>
        </div>
        <div className="rounded-lg bg-slate-900/70 p-2">
          <div className="text-slate-400">Lighting</div>
          <div className="font-semibold text-white">{q.brightness_score}</div>
        </div>
        <div className="rounded-lg bg-slate-900/70 p-2">
          <div className="text-slate-400">Full Body</div>
          <div className="font-semibold text-white">{q.full_body_visible ? 'Yes' : 'No'}</div>
        </div>
      </div>

      {q.issues?.length > 0 && (
        <div className="mt-4 space-y-2">
          {q.issues.map((issue, idx) => (
            <div key={idx} className="flex items-start gap-2 rounded-lg bg-red-500/10 p-2.5 text-xs text-red-300">
              <AlertTriangle className="mt-0.5 h-3.5 w-3.5 shrink-0" />
              <div>
                <div>{issue}</div>
                {q.recommendations?.[idx] && (
                  <div className="mt-0.5 text-slate-400">Tip: {q.recommendations[idx]}</div>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );

  return (
    <div className="space-y-6">
      <div className="text-center">
        <h2 className="font-display text-2xl font-bold text-white sm:text-3xl">
          Image Quality Validation
        </h2>
        <p className="mt-1.5 text-sm text-slate-400">
          Computer Vision checks ensure your photographs are sharp, well-lit, and show your full body.
        </p>
      </div>

      <div className="grid gap-6 md:grid-cols-2">
        {renderCard('Front View Quality', fq)}
        {renderCard('Side View Quality', sq)}
      </div>

      {!can_proceed && (
        <div className="glass-card flex flex-wrap items-center justify-between gap-4 rounded-2xl border border-amber-500/40 bg-amber-500/5 p-4 text-xs">
          <div className="text-amber-200">
            One or more photographs did not pass Computer Vision quality checks. Upload clearer photos for geometric accuracy,
            or switch to Demonstration Mode.
          </div>
          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={onReupload}
              className="rounded-xl bg-blue-600 px-4 py-2 font-semibold text-white hover:bg-blue-500"
            >
              Re-upload Photos
            </button>
            <button
              type="button"
              onClick={onProceedDemo}
              className="rounded-xl border border-slate-700 bg-slate-900 px-4 py-2 font-semibold text-slate-200 hover:bg-slate-800"
            >
              Use Demo Mode
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
