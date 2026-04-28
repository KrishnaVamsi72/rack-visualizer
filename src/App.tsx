/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */
import { useState, useEffect, useRef, useCallback } from 'react';
import {
  LayoutGrid, ScanLine, AlertCircle, RotateCcw,
  BoxSelect, CheckCircle2, X, FlaskConical, Clock,
  ChevronDown, ChevronUp, Wifi, WifiOff, Printer, Lock, Pencil
} from 'lucide-react';

// ── Rack type definitions ─────────────────────────────────────────────────────
interface RackTypeDef {
  label: string;
  slotClass: string;    // CSS class for filled slots
  badgeClass: string;   // CSS class for the badge
  samplePrefix: string;
}

const RACK_TYPES: Record<string, RackTypeDef> = {
  'SN':   { label: 'Standard',  slotClass: 'slot-sn',   badgeClass: 'badge-sn',   samplePrefix: 'SN-SMPL-'   },
  'XAUS': { label: 'Extended',  slotClass: 'slot-xaus',  badgeClass: 'badge-xaus', samplePrefix: 'XAUS-SMPL-' },
  'QC':   { label: 'QC Control',slotClass: 'slot-qc',   badgeClass: 'badge-qc',   samplePrefix: 'QC-SMPL-'   },
  'CTRL': { label: 'Control',   slotClass: 'slot-ctrl',  badgeClass: 'badge-ctrl', samplePrefix: 'CTRL-SMPL-' },
  'CAL':  { label: 'Calibration',slotClass: 'slot-cal', badgeClass: 'badge-cal',  samplePrefix: 'CAL-SMPL-'  },
};

function detectRackType(rackId: string): string {
  const upper = rackId.toUpperCase().trim();
  for (const key of Object.keys(RACK_TYPES)) {
    if (upper.startsWith(key + '-')) return key;
  }
  return 'UNKNOWN';
}

function validateRackId(rackId: string): string | null {
  const trimmed = rackId.trim();
  if (!trimmed) return 'Rack ID cannot be empty.';
  if (!/^[A-Z0-9]+-/i.test(trimmed)) return 'Rack ID must follow the format PREFIX-XXXXXX (e.g. SN-RACK-001).';
  if (detectRackType(trimmed) === 'UNKNOWN')
    return `Unknown rack type. Supported prefixes: ${Object.keys(RACK_TYPES).join(', ')}.`;
  return null;
}

// ── Sample & log types ────────────────────────────────────────────────────────
interface Sample {
  id: string;
  slot: number;
  rackType: string;
  status: 'ok' | 'error';
  errorMsg?: string;
  scannedAt: Date;
}

interface ScanError {
  time: Date;
  slot: number;
  sampleId: string;
  msg: string;
}

interface TooltipState {
  visible: boolean;
  x: number;
  y: number;
  sample: Sample | null;
  slotNum: number;
}

// ── Realistic error messages (as would come from the real scanner) ─────────────
const SCAN_ERRORS = [
  'Barcode checksum mismatch — rescan required.',
  'Label unreadable — possible damage or smearing.',
  'Sample ID not found in LIMS database.',
  'Duplicate sample detected — already registered in slot.',
  'Sample type does not match rack format.',
  'Barcode symbology not supported.',
  'Read timeout — scanner lost signal.',
];

const TOTAL_SLOTS = 72;

// ── Component ─────────────────────────────────────────────────────────────────
export default function App() {
  const [rackId, setRackId]           = useState('SN-RACK-001');
  const [rackIdInput, setRackIdInput] = useState('SN-RACK-001');
  const [rackError, setRackError]     = useState<string | null>(null);

  const [samples, setSamples]         = useState<Sample[]>([]);
  const [scanErrors, setScanErrors]   = useState<ScanError[]>([]);
  const [lastScan, setLastScan]       = useState<{ ok: boolean; msg: string } | null>(null);

  const [scannerInput, setScannerInput]   = useState('');
  const [manualInput, setManualInput]     = useState('');
  const [scannerActive, setScannerActive] = useState(false);
  const [isMocking, setIsMocking]         = useState(false);
  const [rackClosed, setRackClosed]       = useState(false);
  const [errorLogOpen, setErrorLogOpen]   = useState(true);
  const [selectedSlot, setSelectedSlot]   = useState<Sample | null>(null);
  const [tooltip, setTooltip]             = useState<TooltipState>({ visible: false, x: 0, y: 0, sample: null, slotNum: 0 });

  const scannerRef  = useRef<HTMLInputElement>(null);
  const mockTimer   = useRef<NodeJS.Timeout | null>(null);
  const printRef    = useRef<HTMLDivElement>(null);

  const rackType    = detectRackType(rackId);
  const typeDef     = RACK_TYPES[rackType];
  const scannedOk   = samples.filter(s => s.status === 'ok').length;
  const errorCount  = scanErrors.length;
  const progressPct = Math.round((samples.length / TOTAL_SLOTS) * 100);

  // ── Commit rack ID ───────────────────────────────────────────────────────────
  const commitRackId = useCallback((val: string) => {
    const err = validateRackId(val);
    setRackError(err);
    if (!err) {
      setRackId(val.trim());
      setSamples([]);
      setScanErrors([]);
      setLastScan(null);
    }
  }, []);

  // ── Process one scanned barcode ──────────────────────────────────────────────
  const processScan = useCallback((barcode: string, forceError = false) => {
    if (!barcode.trim()) return;

    setSamples(prev => {
      if (prev.length >= TOTAL_SLOTS) return prev;

      const slot      = prev.length + 1;
      const prefix    = typeDef?.samplePrefix ?? 'SMPL-';
      const sampleId  = barcode.trim() || `${prefix}${Math.floor(1000 + Math.random() * 9000)}`;
      const isError   = forceError || Math.random() < 0.06;
      const errMsg    = isError ? SCAN_ERRORS[Math.floor(Math.random() * SCAN_ERRORS.length)] : undefined;

      const sample: Sample = {
        id: sampleId,
        slot,
        rackType,
        status: isError ? 'error' : 'ok',
        errorMsg: errMsg,
        scannedAt: new Date(),
      };

      if (isError) {
        setScanErrors(logs => [{ time: new Date(), slot, sampleId, msg: errMsg! }, ...logs]);
        setLastScan({ ok: false, msg: `Slot ${slot} — ${errMsg}` });
      } else {
        setLastScan({ ok: true, msg: `Slot ${slot} — ${sampleId} scanned OK.` });
      }

      if (prev.length + 1 >= TOTAL_SLOTS) setIsMocking(false);

      return [...prev, sample];
    });
  }, [rackType, typeDef]);

  // ── Scanner input: Enter key = scan ─────────────────────────────────────────
  const handleScannerKeyDown = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === 'Enter') {
      e.preventDefault();
      const val = scannerInput.trim();
      if (!val) return;
      processScan(val);
      setScannerInput('');
      setScannerActive(true);
    }
  };

  // ── Mock test ───────────────────────────────────────────────────────────────
  const startMock = () => {
    if (isMocking) {
      setIsMocking(false);
      return;
    }
    setIsMocking(true);
  };

  useEffect(() => {
    if (isMocking) {
      mockTimer.current = setInterval(() => {
        setSamples(prev => {
          if (prev.length >= TOTAL_SLOTS) {
            setIsMocking(false);
            return prev;
          }
          const prefix = typeDef?.samplePrefix ?? 'SMPL-';
          processScan(`${prefix}${Math.floor(1000 + Math.random() * 9000)}`);
          return prev;
        });
      }, 350);
    } else {
      if (mockTimer.current) clearInterval(mockTimer.current);
    }
    return () => { if (mockTimer.current) clearInterval(mockTimer.current); };
  }, [isMocking, processScan, typeDef]);

  const resetRack = () => {
    setSamples([]);
    setScanErrors([]);
    setLastScan(null);
    setIsMocking(false);
    setRackClosed(false);
    setSelectedSlot(null);
    setScannerInput('');
    setManualInput('');
    setScannerActive(false);
  };

  const closeRack = () => {
    setIsMocking(false);
    setRackClosed(true);
    setLastScan({ ok: true, msg: `Rack ${rackId} closed. ${samples.length} slots recorded (${scannedOk} OK, ${errorCount} errors).` });
  };

  const handlePrint = () => {
    window.print();
  };

  const submitManual = () => {
    const val = manualInput.trim();
    if (!val) return;
    processScan(val);
    setManualInput('');
  };

  // ── Tooltip ─────────────────────────────────────────────────────────────────
  const handleSlotMouseEnter = (e: React.MouseEvent, slotNum: number, sample: Sample | undefined) => {
    const rect = (e.currentTarget as HTMLElement).getBoundingClientRect();
    setTooltip({ visible: true, x: rect.left + rect.width / 2, y: rect.top - 8, sample: sample ?? null, slotNum });
  };
  const handleSlotLeave = () => setTooltip(t => ({ ...t, visible: false }));

  // ── Grid ────────────────────────────────────────────────────────────────────
  const gridCells = Array.from({ length: TOTAL_SLOTS }, (_, i) => {
    const slotNum = i + 1;
    const sample  = samples.find(s => s.slot === slotNum);
    const def     = sample ? RACK_TYPES[sample.rackType] : null;

    let cls = 'slot-empty';
    if (sample) cls = sample.status === 'error' ? 'slot-error' : (def?.slotClass ?? 'slot-sn');

    return (
      <div
        key={slotNum}
        className={`slot-cell ${cls}`}
        onMouseEnter={e => handleSlotMouseEnter(e, slotNum, sample)}
        onMouseLeave={handleSlotLeave}
        onClick={() => sample && setSelectedSlot(sample)}
        role="button"
        tabIndex={-1}
        aria-label={sample ? `Slot ${slotNum}: ${sample.id}` : `Slot ${slotNum} empty`}
      >
        <span className="slot-number">{slotNum}</span>
        <span className="slot-icon">
          {!sample           && <BoxSelect size={12} />}
          {sample?.status === 'error'  && <AlertCircle size={12} />}
          {sample?.status === 'ok'     && <CheckCircle2 size={12} />}
        </span>
      </div>
    );
  });

  // ── Legend entries ───────────────────────────────────────────────────────────
  const legendEntries = Object.entries(RACK_TYPES).map(([key, def]) => (
    <div key={key} className="legend-item">
      <span className={`legend-dot dot-type dot-${key.toLowerCase()}`} />
      {def.label} ({key}-)
    </div>
  ));

  return (
    <div className="app-root">

      {/* ── Header ── */}
      <header className="app-header">
        <div className="header-inner">
          <div className="header-brand">
            <div className="brand-icon"><LayoutGrid size={16} /></div>
            <h1 className="brand-title">Rack Visualizer</h1>
          </div>

          {/* Rack ID field */}
          <div className="rack-id-group">
            <label className="meta-label">Rack ID</label>
            <div className="rack-id-row">
              <input
                type="text"
                value={rackIdInput}
                onChange={e => { setRackIdInput(e.target.value); setRackError(null); }}
                onBlur={e => commitRackId(e.target.value)}
                onKeyDown={e => e.key === 'Enter' && commitRackId(rackIdInput)}
                className={`rack-input ${rackError ? 'rack-input-error' : ''}`}
                placeholder="e.g. SN-RACK-001"
                spellCheck={false}
              />
              {typeDef && !rackError && (
                <span className={`rack-type-badge ${typeDef.badgeClass}`}>{rackType}</span>
              )}
            </div>
            {rackError && (
              <div className="rack-error-msg">
                <AlertCircle size={12} /> {rackError}
              </div>
            )}
          </div>

          <div className="header-progress">
            <span className="progress-text"><strong>{samples.length}</strong> / {TOTAL_SLOTS} slots</span>
            <div className="mini-progress">
              <div className="mini-progress-fill" style={{ width: `${progressPct}%` }} />
            </div>
            <span className="progress-pct">{progressPct}%</span>
          </div>
        </div>
      </header>

      {/* ── Last scan feedback bar ── */}
      {lastScan && (
        <div className={`scan-banner ${lastScan.ok ? 'scan-banner-ok' : 'scan-banner-err'}`}>
          {lastScan.ok
            ? <CheckCircle2 size={14} />
            : <AlertCircle size={14} />}
          <span>{lastScan.msg}</span>
          <button className="scan-banner-close" onClick={() => setLastScan(null)}><X size={12} /></button>
        </div>
      )}

      {/* ── Body ── */}
      <main className="app-body">

        {/* ── Left Panel ── */}
        <aside className="left-panel">

          {/* Scanner input */}
          <div className="panel-card scanner-card">
            <div className="scanner-header">
              <ScanLine size={15} />
              <span>Barcode Scanner</span>
              <span className={`scanner-status ${scannerActive ? 'status-active' : 'status-idle'}`}>
                {scannerActive ? <><Wifi size={11} /> Active</> : <><WifiOff size={11} /> Idle</>}
              </span>
            </div>
            <input
              ref={scannerRef}
              type="text"
              value={scannerInput}
              onChange={e => setScannerInput(e.target.value)}
              onKeyDown={handleScannerKeyDown}
              onFocus={() => setScannerActive(true)}
              onBlur={() => setScannerActive(false)}
              className="scanner-input"
              placeholder="Scan barcode or type + Enter…"
              disabled={rackClosed || samples.length >= TOTAL_SLOTS || !!rackError}
              autoComplete="off"
              spellCheck={false}
            />
            <p className="scanner-hint">
              Point your barcode scanner here. Each scan auto-submits via Enter.
            </p>

            {/* Manual entry */}
            <div className="manual-entry-row">
              <Pencil size={12} className="manual-icon" />
              <input
                type="text"
                value={manualInput}
                onChange={e => setManualInput(e.target.value)}
                onKeyDown={e => e.key === 'Enter' && submitManual()}
                className="manual-input"
                placeholder="Enter sample ID manually…"
                disabled={rackClosed || samples.length >= TOTAL_SLOTS || !!rackError}
                autoComplete="off"
                spellCheck={false}
              />
              <button
                className="manual-submit-btn"
                onClick={submitManual}
                disabled={!manualInput.trim() || rackClosed || samples.length >= TOTAL_SLOTS}
                title="Add sample"
              >+</button>
            </div>

            <div className="scanner-actions">
              <button
                id="btn-mock-test"
                className={`btn ${isMocking ? 'btn-amber' : 'btn-primary'}`}
                onClick={startMock}
                disabled={rackClosed || samples.length >= TOTAL_SLOTS || !!rackError}
              >
                <FlaskConical size={14} />
                {isMocking ? 'Stop Mock Test' : 'Run Mock Test'}
              </button>
              <div className="action-row">
                <button
                  id="btn-close-rack"
                  className="btn btn-danger-outline"
                  onClick={closeRack}
                  disabled={rackClosed || samples.length === 0}
                  title="Close this rack and lock it"
                >
                  <Lock size={13} />
                  {rackClosed ? 'Rack Closed' : 'Close Rack'}
                </button>
                <button
                  id="btn-print"
                  className="btn btn-ghost"
                  onClick={handlePrint}
                  title="Print rack report"
                >
                  <Printer size={13} /> Print
                </button>
              </div>
              <button className="btn btn-ghost" onClick={resetRack}>
                <RotateCcw size={13} /> Reset
              </button>
            </div>
          </div>

          {/* Stats */}
          <div className="panel-card">
            <h2 className="panel-heading">Statistics</h2>
            <div className="stats-grid">
              <div className="stat-item">
                <span className="stat-val stat-blue">{samples.length}</span>
                <span className="stat-lbl">Total</span>
              </div>
              <div className="stat-item">
                <span className="stat-val stat-green">{scannedOk}</span>
                <span className="stat-lbl">OK</span>
              </div>
              <div className="stat-item">
                <span className="stat-val stat-red">{errorCount}</span>
                <span className="stat-lbl">Errors</span>
              </div>
              <div className="stat-item">
                <span className="stat-val">{TOTAL_SLOTS - samples.length}</span>
                <span className="stat-lbl">Empty</span>
              </div>
            </div>
            <div className="prog-bg" style={{ marginTop: '0.5rem' }}>
              <div className="prog-fill prog-fill-green" style={{ width: `${(scannedOk / TOTAL_SLOTS) * 100}%` }} />
            </div>
            <div className="prog-bg" style={{ marginTop: '4px' }}>
              <div className="prog-fill prog-fill-red" style={{ width: `${(errorCount / TOTAL_SLOTS) * 100}%` }} />
            </div>
          </div>

          {/* Error log */}
          {scanErrors.length > 0 && (
            <div className="panel-card error-log-card">
              <button className="error-log-toggle" onClick={() => setErrorLogOpen(o => !o)}>
                <span className="error-log-heading-inner">
                  <AlertCircle size={13} />
                  Scan Errors
                  <span className="error-badge">{scanErrors.length}</span>
                </span>
                {errorLogOpen ? <ChevronUp size={13} /> : <ChevronDown size={13} />}
              </button>
              {errorLogOpen && (
                <div className="error-log-list">
                  {scanErrors.map((e, i) => (
                    <div key={i} className="error-log-item">
                      <div className="error-log-header">
                        <Clock size={10} />
                        <span className="error-log-time">
                          {e.time.toLocaleTimeString([], { hour12: false, hour: '2-digit', minute: '2-digit', second: '2-digit' })}
                        </span>
                        <span className="error-log-slot">Slot {e.slot}</span>
                      </div>
                      <div className="error-log-id">{e.sampleId}</div>
                      <div className="error-log-msg">{e.msg}</div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}

          {/* Legend */}
          <div className="panel-card">
            <h2 className="panel-heading">Rack Types</h2>
            <div className="legend-list">
              <div className="legend-item"><span className="legend-dot dot-empty" /> Empty Slot</div>
              {legendEntries}
              <div className="legend-item"><span className="legend-dot dot-error" /> Scan Error</div>
            </div>
          </div>

        </aside>

        {/* ── Grid ── */}
        <section className="grid-panel">
          <div className="panel-card grid-card">
            <div className="grid-header">
              <h2 className="grid-title">Physical Layout — {TOTAL_SLOTS} Slots (12 × 6)</h2>
              <div className="grid-meta">
                {isMocking && <span className="scanning-badge"><span className="pulse-dot-sm" /> Mock running…</span>}
                {!isMocking && samples.length > 0 && !isMocking && (
                  <span className="text-muted">{TOTAL_SLOTS - samples.length} remaining</span>
                )}
              </div>
            </div>

            <div className="overall-progress">
              <div className="overall-prog-bar">
                <div className="overall-prog-fill" style={{ width: `${progressPct}%` }} />
              </div>
              <span className="overall-prog-label">{progressPct}%</span>
            </div>

            <div className="slot-grid">{gridCells}</div>

            <p className="grid-hint">Hover a slot to see details · Click to inspect</p>
          </div>
        </section>
      </main>

      {/* ── Tooltip ── */}
      {tooltip.visible && (
        <div
          className={`slot-tooltip ${tooltip.sample?.status === 'error' ? 'tooltip-error' : tooltip.sample ? 'tooltip-ok' : 'tooltip-empty'}`}
          style={{ position: 'fixed', left: tooltip.x, top: tooltip.y, transform: 'translate(-50%,-100%)', pointerEvents: 'none', zIndex: 9999 }}
        >
          {!tooltip.sample ? (
            <>
              <div className="tt-title">Slot {tooltip.slotNum}</div>
              <div className="tt-row"><span className="tt-sub">Status:</span> Empty</div>
            </>
          ) : tooltip.sample.status === 'error' ? (
            <>
              <div className="tt-title tt-error-title"><AlertCircle size={12} /> Scan Error — Slot {tooltip.slotNum}</div>
              <div className="tt-row"><span className="tt-sub">Sample:</span> {tooltip.sample.id}</div>
              <div className="tt-row"><span className="tt-sub">Type:</span> {tooltip.sample.rackType}</div>
              <div className="tt-row tt-error-msg"><AlertCircle size={10} /> {tooltip.sample.errorMsg}</div>
              <div className="tt-row"><span className="tt-sub">Time:</span> {tooltip.sample.scannedAt.toLocaleTimeString()}</div>
              <div className="tt-hint">Click to inspect</div>
            </>
          ) : (
            <>
              <div className="tt-title tt-ok-title"><CheckCircle2 size={12} /> Slot {tooltip.slotNum}</div>
              <div className="tt-row"><span className="tt-sub">Sample:</span> {tooltip.sample.id}</div>
              <div className="tt-row"><span className="tt-sub">Type:</span> {RACK_TYPES[tooltip.sample.rackType]?.label ?? tooltip.sample.rackType}</div>
              <div className="tt-row"><span className="tt-sub">Status:</span> OK</div>
              <div className="tt-row"><span className="tt-sub">Time:</span> {tooltip.sample.scannedAt.toLocaleTimeString()}</div>
              <div className="tt-hint">Click to inspect</div>
            </>
          )}
          <div className="tt-arrow" />
        </div>
      )}

      {/* ── Modal ── */}
      {selectedSlot && (
        <div className="modal-overlay" onClick={() => setSelectedSlot(null)}>
          <div className="modal-card" onClick={e => e.stopPropagation()}>
            <div className="modal-header">
              <div className={`modal-status-icon ${selectedSlot.status === 'error' ? 'modal-icon-error' : 'modal-icon-ok'}`}>
                {selectedSlot.status === 'error' ? <AlertCircle size={20} /> : <CheckCircle2 size={20} />}
              </div>
              <div>
                <h3 className="modal-title">Slot {selectedSlot.slot}</h3>
                <p className="modal-sub">{selectedSlot.status === 'error' ? 'Scan Error' : 'Scanned OK'}</p>
              </div>
              <button className="modal-close" onClick={() => setSelectedSlot(null)}><X size={16} /></button>
            </div>
            <div className="modal-body">
              <div className="modal-row"><span className="modal-label">Sample ID</span><span className="modal-value modal-mono">{selectedSlot.id}</span></div>
              <div className="modal-row"><span className="modal-label">Rack Type</span><span className="modal-value">{RACK_TYPES[selectedSlot.rackType]?.label ?? selectedSlot.rackType} ({selectedSlot.rackType})</span></div>
              <div className="modal-row"><span className="modal-label">Scanned At</span><span className="modal-value">{selectedSlot.scannedAt.toLocaleTimeString()}</span></div>
              {selectedSlot.status === 'error' && (
                <div className="modal-error-box">
                  <AlertCircle size={14} />
                  <div>
                    <div className="modal-error-label">Scanner Error Message</div>
                    <div>{selectedSlot.errorMsg}</div>
                  </div>
                </div>
              )}
            </div>
            <div className="modal-footer">
              <button className="btn btn-ghost" onClick={() => setSelectedSlot(null)}>Close</button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
