import React, { useState } from 'react';
import { toast } from 'react-toastify';
import {
  AlertTriangle,
  Check,
  Download,
  Edit3,
  Plus,
  RotateCcw,
  Scissors,
  Share2,
  Sparkles,
  Trash2,
} from 'lucide-react';
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import BodyViewer3D from '../../three/BodyViewer3D';
import { api } from '../../services/api';

function formatUnit(cm, unit) {
  if (cm == null) return '—';
  return unit === 'in' ? `${(cm / 2.54).toFixed(1)} in` : `${Number(cm).toFixed(1)} cm`;
}

export function Step7Measurements({ measurements, unit, analysisMode, warnings, onSaveEdits }) {
  const [editingKey, setEditingKey] = useState(null);
  const [draftVal, setDraftVal] = useState('');
  const [saving, setSaving] = useState(false);

  const upper = measurements.filter((m) => m.category === 'upper_body');
  const lower = measurements.filter((m) => m.category === 'lower_body');

  const commitEdit = async (key) => {
    const num = parseFloat(draftVal);
    if (Number.isNaN(num) || num < 10 || num > 250) {
      toast.warning('Please enter a realistic measurement between 10 and 250.');
      return;
    }
    setSaving(true);
    try {
      await onSaveEdits([{ key, corrected_cm: unit === 'in' ? Number((num * 2.54).toFixed(1)) : num }]);
      setEditingKey(null);
      toast.success('Measurement updated.');
    } catch (err) {
      toast.error(err.message || 'Failed to update measurement.');
    } finally {
      setSaving(false);
    }
  };

  const renderGroup = (title, items) => (
    <div className="glass-card rounded-2xl p-5">
      <h3 className="mb-4 text-sm font-bold uppercase tracking-wider text-blue-400">{title}</h3>
      <div className="grid gap-3 sm:grid-cols-2">
        {items.map((m) => {
          const isEditing = editingKey === m.key;
          const badgeColor =
            m.confidence_status === 'manually_corrected'
              ? 'bg-emerald-500/15 text-emerald-300 border-emerald-500/30'
              : m.confidence_status === 'uncertain'
              ? 'bg-amber-500/15 text-amber-300 border-amber-500/30'
              : 'bg-blue-500/15 text-blue-300 border-blue-500/30';

          return (
            <div
              key={m.key}
              className="flex flex-col justify-between rounded-xl border border-slate-800 bg-slate-900/60 p-3.5"
            >
              <div className="flex items-start justify-between gap-2">
                <div className="flex items-center gap-2">
                  <span
                    className="h-2.5 w-2.5 rounded-full"
                    style={{ backgroundColor: m.color_hex || '#3B82F6' }}
                  />
                  <span className="text-sm font-semibold text-white">{m.name}</span>
                </div>
                <span className={`rounded-full border px-2 py-0.5 text-[10px] font-semibold capitalize ${badgeColor}`}>
                  {m.confidence_status.replace('_', ' ')}
                </span>
              </div>

              <div className="mt-3 flex items-center justify-between">
                {isEditing ? (
                  <div className="flex items-center gap-2">
                    <input
                      type="number"
                      step="0.1"
                      value={draftVal}
                      onChange={(e) => setDraftVal(e.target.value)}
                      className="w-24 rounded-lg border border-blue-500 bg-slate-950 px-2.5 py-1 text-sm text-white focus:outline-none"
                    />
                    <button
                      disabled={saving}
                      onClick={() => commitEdit(m.key)}
                      className="rounded-lg bg-emerald-600 px-2.5 py-1 text-xs font-semibold text-white hover:bg-emerald-500"
                    >
                      Save
                    </button>
                    <button
                      onClick={() => setEditingKey(null)}
                      className="text-xs text-slate-400 hover:text-white"
                    >
                      Cancel
                    </button>
                  </div>
                ) : (
                  <>
                    <div>
                      <span className="text-xl font-bold text-white">
                        {formatUnit(m.effective_cm, unit)}
                      </span>
                      {m.corrected_cm != null && (
                        <span className="ml-2 text-xs text-slate-400 line-through">
                          {formatUnit(m.estimated_cm, unit)}
                        </span>
                      )}
                    </div>
                    <button
                      onClick={() => {
                        setEditingKey(m.key);
                        setDraftVal(
                          unit === 'in'
                            ? (m.effective_cm / 2.54).toFixed(1)
                            : String(m.effective_cm)
                        );
                      }}
                      className="inline-flex items-center gap-1 rounded-lg border border-slate-700 px-2.5 py-1 text-xs text-slate-300 hover:border-blue-500 hover:text-white"
                    >
                      <Edit3 className="h-3 w-3" /> Edit
                    </button>
                  </>
                )}
              </div>
              <div className="mt-2 text-[11px] text-slate-400">
                Method: <span className="text-slate-300">{m.method.replace('_', ' ')}</span>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h2 className="font-display text-2xl font-bold text-white">Measurement Results</h2>
          <p className="text-sm text-slate-400">
            Engine: <span className="font-semibold text-blue-400">{analysisMode}</span>. Click Edit to refine any value with tape measurements.
          </p>
        </div>
      </div>

      {warnings?.length > 0 && (
        <div className="rounded-2xl border border-amber-500/35 bg-amber-500/10 p-4 text-xs text-amber-200">
          {warnings.map((w, i) => (
            <div key={i} className="flex items-start gap-2">
              <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0 text-amber-400" />
              <span>{w}</span>
            </div>
          ))}
        </div>
      )}

      <div className="grid gap-6 lg:grid-cols-2">
        {renderGroup('Upper Body', upper)}
        {renderGroup('Lower Body', lower)}
      </div>
    </div>
  );
}

export function Step8Garments({ catalog, selectedGarments, onChangeGarments, onRetryCatalog }) {
  const toggleGarment = (item) => {
    const exists = selectedGarments.find((g) => g.garment_type === item.garment_type);
    if (exists) {
      onChangeGarments(selectedGarments.filter((g) => g.garment_type !== item.garment_type));
    } else {
      onChangeGarments([
        ...selectedGarments,
        {
          garment_type: item.garment_type,
          garment_label: item.label,
          design: item.designs[0],
          sleeve_type: item.sleeves[0],
          fit_preference: 'regular',
          length_preference: 'standard',
          fabric_width_inches: 44,
          seam_allowance_cm: 1.5,
          cutting_allowance_pct: 10,
        },
      ]);
    }
  };

  const updateField = (garmentType, field, value) => {
    onChangeGarments(
      selectedGarments.map((g) =>
        g.garment_type === garmentType ? { ...g, [field]: value } : g
      )
    );
  };

  return (
    <div className="space-y-6">
      <div className="text-center">
        <h2 className="font-display text-2xl font-bold text-white sm:text-3xl">
          Customize Your Clothing
        </h2>
        <p className="mt-1.5 text-sm text-slate-400">
          Select one or more garments and configure design, sleeve, fit, and bolt width.
        </p>
      </div>

      {/* Garment Catalog Grid */}
      {catalog.length === 0 ? (
        <div className="glass-card flex flex-col items-center justify-center rounded-2xl p-8 text-center">
          <p className="text-sm text-slate-300">Loading garment categories…</p>
          {onRetryCatalog && (
            <button
              type="button"
              onClick={onRetryCatalog}
              className="mt-4 inline-flex cursor-pointer items-center gap-2 rounded-xl border border-cyan-500/40 bg-cyan-500/15 px-4 py-2 text-xs font-semibold text-cyan-200 transition hover:bg-cyan-500/25"
            >
              <RotateCcw className="h-3.5 w-3.5" />
              Reload Garment Types
            </button>
          )}
        </div>
      ) : (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {catalog.map((item) => {
          const isSelected = selectedGarments.some((g) => g.garment_type === item.garment_type);
          return (
            <button
              key={item.garment_type}
              type="button"
              onClick={() => toggleGarment(item)}
              className={`glass-card flex items-center justify-between rounded-2xl p-4 text-left transition ${
                isSelected
                  ? 'border-blue-500 bg-blue-500/15 glow-blue'
                  : 'hover:border-slate-600'
              }`}
            >
              <div>
                <div className="text-base font-bold text-white">{item.label}</div>
                <div className="mt-0.5 text-xs text-slate-400">{item.base_price_hint}</div>
              </div>
              <div
                className={`flex h-8 w-8 items-center justify-center rounded-xl ${
                  isSelected ? 'bg-blue-600 text-white' : 'bg-slate-800 text-slate-400'
                }`}
              >
                {isSelected ? <Check className="h-4 w-4" /> : <Plus className="h-4 w-4" />}
              </div>
            </button>
          );
          })}
        </div>
      )}

      {/* Selected Garments Configuration */}
      {selectedGarments.length > 0 && (
        <div className="space-y-4">
          <h3 className="text-sm font-bold uppercase tracking-wider text-slate-300">
            Configure Selected Garments ({selectedGarments.length})
          </h3>
          {selectedGarments.map((g) => {
            const meta = catalog.find((c) => c.garment_type === g.garment_type) || {
              designs: [g.design],
              sleeves: [g.sleeve_type],
            };
            return (
              <div key={g.garment_type} className="glass-card rounded-2xl p-5">
                <div className="mb-4 flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <Scissors className="h-4 w-4 text-blue-400" />
                    <span className="font-bold text-white">{g.garment_label}</span>
                  </div>
                  <button
                    type="button"
                    onClick={() => toggleGarment({ garment_type: g.garment_type })}
                    className="text-xs text-red-400 hover:text-red-300"
                  >
                    <Trash2 className="h-4 w-4" />
                  </button>
                </div>

                <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-5">
                  <div>
                    <label className="text-[11px] text-slate-400">Design</label>
                    <select
                      value={g.design}
                      onChange={(e) => updateField(g.garment_type, 'design', e.target.value)}
                      className="mt-1 w-full rounded-xl border border-slate-700 bg-slate-950 px-3 py-2 text-xs text-white"
                    >
                      {meta.designs.map((d) => (
                        <option key={d} value={d}>{d}</option>
                      ))}
                    </select>
                  </div>
                  <div>
                    <label className="text-[11px] text-slate-400">Sleeve Type</label>
                    <select
                      value={g.sleeve_type}
                      onChange={(e) => updateField(g.garment_type, 'sleeve_type', e.target.value)}
                      className="mt-1 w-full rounded-xl border border-slate-700 bg-slate-950 px-3 py-2 text-xs capitalize text-white"
                    >
                      {meta.sleeves.map((s) => (
                        <option key={s} value={s}>{s.replace('_', ' ')}</option>
                      ))}
                    </select>
                  </div>
                  <div>
                    <label className="text-[11px] text-slate-400">Fit Preference</label>
                    <select
                      value={g.fit_preference}
                      onChange={(e) => updateField(g.garment_type, 'fit_preference', e.target.value)}
                      className="mt-1 w-full rounded-xl border border-slate-700 bg-slate-950 px-3 py-2 text-xs capitalize text-white"
                    >
                      {['slim', 'regular', 'relaxed', 'loose'].map((f) => (
                        <option key={f} value={f}>{f} fit</option>
                      ))}
                    </select>
                  </div>
                  <div>
                    <label className="text-[11px] text-slate-400">Length</label>
                    <select
                      value={g.length_preference}
                      onChange={(e) => updateField(g.garment_type, 'length_preference', e.target.value)}
                      className="mt-1 w-full rounded-xl border border-slate-700 bg-slate-950 px-3 py-2 text-xs capitalize text-white"
                    >
                      {['short', 'standard', 'long'].map((l) => (
                        <option key={l} value={l}>{l}</option>
                      ))}
                    </select>
                  </div>
                  <div>
                    <label className="text-[11px] text-slate-400">Fabric Width</label>
                    <select
                      value={g.fabric_width_inches}
                      onChange={(e) =>
                        updateField(g.garment_type, 'fabric_width_inches', Number(e.target.value))
                      }
                      className="mt-1 w-full rounded-xl border border-slate-700 bg-slate-950 px-3 py-2 text-xs text-white"
                    >
                      <option value={44}>44 inches (112 cm)</option>
                      <option value={58}>58 inches (147 cm)</option>
                    </select>
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}

export function Step9Fabric({ estimatedGarments, totalFabric }) {
  const chartData = estimatedGarments.map((g) => ({
    name: g.garment_label,
    meters: g.estimated_fabric_meters,
    wastage: g.cutting_wastage_pct || 0,
  }));

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 className="font-display text-2xl font-bold text-white">
            Pattern-Geometry Fabric Estimation
          </h2>
          <p className="text-sm text-slate-400">
            Preliminary 2D strip-packing estimate using your body dimensions, fit ease, and bolt width.
          </p>
        </div>
        <div className="glass-card rounded-2xl border border-blue-500/40 px-6 py-3 text-right">
          <div className="text-xs uppercase tracking-wider text-slate-400">Total Estimated Fabric</div>
          <div className="text-2xl font-extrabold text-blue-400">{totalFabric.toFixed(2)} m</div>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-12">
        <div className="space-y-4 lg:col-span-7">
          {estimatedGarments.map((g, i) => (
            <div key={i} className="glass-card rounded-2xl p-5">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div>
                  <h3 className="text-lg font-bold text-white">{g.garment_label}</h3>
                  <p className="text-xs text-slate-400">
                    {g.design} • {g.fit_preference} fit • {g.fabric_width_inches}" width • Recommended Size:{' '}
                    <strong className="text-blue-300">{g.recommended_size}</strong>
                  </p>
                </div>
                <div className="text-right">
                  <div className="text-xl font-extrabold text-white">{g.estimated_fabric_meters.toFixed(2)} m</div>
                  <div className="text-[11px] text-slate-400">
                    +{g.extra_allowance_meters.toFixed(2)} m allowance • ~{g.cutting_wastage_pct}% wastage
                  </div>
                </div>
              </div>

              {g.calculation_breakdown?.panels && (
                <div className="mt-4 rounded-xl border border-slate-800 bg-slate-950/60 p-3">
                  <div className="mb-2 text-[11px] font-semibold uppercase tracking-wider text-slate-400">
                    Pattern Panel Breakdown (Precision: {g.calculation_breakdown.template_precision?.replace(/_/g, ' ')})
                  </div>
                  <div className="grid gap-2 sm:grid-cols-2">
                    {g.calculation_breakdown.panels.map((p, idx) => (
                      <div key={idx} className="flex justify-between text-xs text-slate-300">
                        <span>{p.name}</span>
                        <span className="font-mono text-slate-400">
                          {p.width_cm} × {p.length_cm} cm
                        </span>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          ))}
        </div>

        <div className="glass-card rounded-2xl p-5 lg:col-span-5">
          <h3 className="mb-4 text-sm font-bold text-white">Fabric Required per Garment (m)</h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1E293B" />
                <XAxis dataKey="name" stroke="#94A3B8" fontSize={11} />
                <YAxis stroke="#94A3B8" fontSize={11} />
                <Tooltip
                  contentStyle={{ backgroundColor: '#0A1024', borderColor: '#334155', borderRadius: 12 }}
                />
                <Bar dataKey="meters" fill="#3B82F6" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
          <p className="mt-3 text-xs text-slate-400">
            Note: Preliminary estimates exclude directional pattern matching (plaids/stripes) or shrinkage.
            Confirm final yardage with your tailor.
          </p>
        </div>
      </div>
    </div>
  );
}

export function Step10FinalDashboard({
  session,
  measurements,
  measurementsMap,
  estimatedGarments,
  unit,
  onEditMeasurements,
  onStartNew,
}) {
  const [copied, setCopied] = useState(false);
  const totalFabric = estimatedGarments.reduce((s, g) => s + (g.estimated_fabric_meters || 0), 0);

  const handleShare = async () => {
    const summary = `SmartTailor 360 Report (${session.report_id})\nProfile: ${session.gender}, ${session.height_cm} cm\nTotal Fabric: ${totalFabric.toFixed(2)} m`;
    if (navigator.share) {
      try {
        await navigator.share({ title: 'SmartTailor 360 Report', text: summary });
        return;
      } catch {
        // fallback to clipboard
      }
    }
    await navigator.clipboard.writeText(summary);
    setCopied(true);
    toast.success('Report summary copied to clipboard.');
    setTimeout(() => setCopied(false), 2500);
  };

  return (
    <div className="space-y-6">
      <div className="glass-card flex flex-wrap items-center justify-between gap-4 rounded-2xl border border-blue-500/30 p-6">
        <div>
          <div className="inline-flex items-center gap-1.5 rounded-full bg-emerald-500/15 px-3 py-1 text-xs font-semibold text-emerald-300">
            <Sparkles className="h-3.5 w-3.5" /> Report Ready • {session.report_id}
          </div>
          <h2 className="mt-2 font-display text-2xl font-bold text-white">
            {session.customer_name || 'Guest User'} — Final Tailoring Summary
          </h2>
          <p className="text-sm text-slate-400">
            {session.gender.toUpperCase()} • {session.height_cm} cm • {session.weight_kg} kg • {session.age} yrs
          </p>
        </div>

        <div className="flex w-full flex-wrap items-center gap-2.5 sm:w-auto">
          <a
            href={api.getPdfUrl(session.id)}
            target="_blank"
            rel="noreferrer"
            onClick={() => toast.info('Generating PDF report…')}
            className="inline-flex w-full sm:w-auto justify-center items-center gap-2 rounded-xl bg-gradient-to-r from-cyan-600 to-blue-600 px-5 py-2.5 text-sm font-semibold text-white shadow-lg shadow-cyan-600/25 hover:from-cyan-500 hover:to-blue-500"
          >
            <Download className="h-4 w-4" />
            Download PDF Report
          </a>
          <button
            type="button"
            onClick={handleShare}
            className="inline-flex flex-1 sm:flex-none justify-center items-center gap-2 rounded-xl border border-slate-700 bg-slate-900 px-4 py-2.5 text-sm font-semibold text-slate-200 hover:bg-slate-800"
          >
            <Share2 className="h-4 w-4" />
            {copied ? 'Copied Summary!' : 'Share Report'}
          </button>
          <button
            type="button"
            onClick={onEditMeasurements}
            className="inline-flex flex-1 sm:flex-none justify-center items-center gap-2 rounded-xl border border-slate-700 bg-slate-900 px-4 py-2.5 text-sm font-semibold text-slate-200 hover:bg-slate-800"
          >
            <Edit3 className="h-4 w-4" />
            Edit Measurements
          </button>
          <button
            type="button"
            onClick={onStartNew}
            className="inline-flex flex-1 sm:flex-none justify-center items-center gap-2 rounded-xl border border-slate-700 px-4 py-2.5 text-sm font-semibold text-slate-300 hover:bg-slate-800"
          >
            <RotateCcw className="h-4 w-4" />
            New Scan
          </button>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-12">
        <div className="lg:col-span-6">
          <BodyViewer3D
            gender={session.gender}
            measurementsMap={measurementsMap}
            unit={unit}
            height={420}
          />
        </div>

        <div className="space-y-4 lg:col-span-6">
          <div className="glass-card rounded-2xl p-5">
            <h3 className="mb-3 text-sm font-bold uppercase tracking-wider text-blue-400">
              Key Measurements
            </h3>
            <div className="grid grid-cols-2 gap-2.5 sm:grid-cols-3">
              {measurements.map((m) => (
                <div key={m.key} className="rounded-xl border border-slate-800 bg-slate-900/60 p-2.5">
                  <div className="text-[11px] text-slate-400">{m.name}</div>
                  <div className="text-sm font-bold text-white">{formatUnit(m.effective_cm, unit)}</div>
                </div>
              ))}
            </div>
          </div>

          <div className="glass-card rounded-2xl p-5">
            <div className="flex items-center justify-between">
              <h3 className="text-sm font-bold uppercase tracking-wider text-violet-400">
                Selected Garments & Fabric
              </h3>
              <span className="text-base font-extrabold text-blue-400">
                Total: {totalFabric.toFixed(2)} m
              </span>
            </div>
            <div className="mt-3 space-y-2">
              {estimatedGarments.map((g, idx) => (
                <div
                  key={idx}
                  className="flex items-center justify-between rounded-xl border border-slate-800 bg-slate-900/60 px-3.5 py-2.5 text-xs"
                >
                  <div>
                    <div className="font-bold text-white">{g.garment_label}</div>
                    <div className="text-slate-400">
                      {g.design} • Size {g.recommended_size} • {g.fit_preference} fit
                    </div>
                  </div>
                  <div className="text-right font-bold text-blue-300">
                    {g.estimated_fabric_meters.toFixed(2)} m
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
