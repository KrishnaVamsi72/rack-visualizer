/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */
import { useState, useEffect, useRef } from 'react';
import { LayoutGrid, ScanLine, AlertCircle, RotateCcw, BoxSelect, CheckCircle2 } from 'lucide-react';

interface Sample {
  id: string;
  slot: number;
  type: 'SN' | 'XAUS' | 'UNKNOWN';
  status: 'scanned' | 'error';
}

const TOTAL_SLOTS = 72;

export default function App() {
  const [rackId, setRackId] = useState<string>('SN-RACK-001');
  const [samples, setSamples] = useState<Sample[]>([]);
  const [isSimulating, setIsSimulating] = useState(false);
  const [errorLog, setErrorLog] = useState<{time: Date, msg: string}[]>([]);

  // Simulation ref for interval
  const simInterval = useRef<NodeJS.Timeout | null>(null);

  const rackType = rackId.toUpperCase().startsWith('XAUS-') ? 'XAUS' :
                   rackId.toUpperCase().startsWith('SN-') ? 'SN' : 'UNKNOWN';

  const scannedCount = samples.filter(s => s.status === 'scanned').length;
  const errorCount = samples.filter(s => s.status === 'error').length;

  const handleScanSample = (forceError = false) => {
    setSamples(prev => {
      if (prev.length >= TOTAL_SLOTS) return prev;
      
      const nextSlot = prev.length + 1;
      const idPrefix = rackType === 'XAUS' ? 'XAUS-SMPL-' : 'SN-SMPL-';
      const isError = forceError || (Math.random() < 0.05); // 5% chance of random error in simulation
      
      const newSample: Sample = {
        id: `${idPrefix}${Math.floor(1000 + Math.random() * 9000)}`,
        slot: nextSlot,
        type: rackType,
        status: forceError || isError ? 'error' : 'scanned'
      };

      if (newSample.status === 'error') {
        setErrorLog(logs => [{ time: new Date(), msg: `Failed to scan slot ${nextSlot}: Invalid barcode.` }, ...logs]);
      }

      return [...prev, newSample];
    });
  };

  const toggleSimulation = () => {
    setIsSimulating(prev => !prev);
  };

  useEffect(() => {
    if (isSimulating) {
      simInterval.current = setInterval(() => {
        setSamples(prev => {
          if (prev.length >= TOTAL_SLOTS) {
            setIsSimulating(false);
            return prev;
          }
          handleScanSample();
          return prev; // handleScanSample uses functional state update anyway
        });
      }, 500); // scan every 500ms
    } else if (simInterval.current) {
      clearInterval(simInterval.current);
    }
    
    return () => {
      if (simInterval.current) clearInterval(simInterval.current);
    };
  }, [isSimulating, rackId]);

  const resetGrid = () => {
    setSamples([]);
    setErrorLog([]);
    setIsSimulating(false);
  };

  // Generate the grid cells
  const gridCells = Array.from({ length: TOTAL_SLOTS }, (_, i) => {
    const slotNum = i + 1;
    const sample = samples.find(s => s.slot === slotNum);
    
    let bgColor = 'bg-slate-100 hover:bg-slate-200 border-slate-200';
    let textColor = 'text-slate-400';
    let icon = <BoxSelect className="w-4 h-4 opacity-20" />;

    if (sample) {
      if (sample.status === 'error') {
        bgColor = 'bg-red-500/10 border-red-500 animate-pulse';
        textColor = 'text-red-600 font-bold';
        icon = <AlertCircle className="w-5 h-5 text-red-500" />;
      } else if (sample.type === 'SN') {
        bgColor = 'bg-blue-500/10 border-blue-500';
        textColor = 'text-blue-700 font-bold';
        icon = <CheckCircle2 className="w-4 h-4 text-blue-500" />;
      } else if (sample.type === 'XAUS') {
        bgColor = 'bg-emerald-500/10 border-emerald-500';
        textColor = 'text-emerald-700 font-bold';
        icon = <CheckCircle2 className="w-4 h-4 text-emerald-500" />;
      } else {
        bgColor = 'bg-slate-800 border-slate-700'; // Dark for unknown
        textColor = 'text-slate-200';
      }
    }

    return (
      <div 
        key={slotNum}
        className={`relative flex flex-col items-center justify-center p-2 rounded-lg border-2 transition-all duration-300 shadow-sm ${bgColor}`}
        title={sample ? `Slot ${slotNum}: ${sample.id} (${sample.status})` : `Slot ${slotNum} - Empty`}
      >
        <span className={`text-xs mb-1 ${textColor}`}>{slotNum}</span>
        {icon}
      </div>
    );
  });

  return (
    <div className="min-h-screen bg-slate-50 text-slate-800 font-sans selection:bg-blue-100">
      
      {/* Header */}
      <header className="bg-white border-b border-slate-200 sticky top-0 z-10">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            <div className="flex items-center gap-3">
              <div className="bg-blue-600 p-2 rounded-lg text-white">
                <LayoutGrid className="w-5 h-5" />
              </div>
              <h1 className="font-bold text-xl tracking-tight text-slate-900">Rack Visualizer</h1>
            </div>
            
            <div className="flex items-center gap-6">
              <div className="flex flex-col">
                <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">Current Rack</span>
                <input 
                  type="text" 
                  value={rackId}
                  onChange={(e) => setRackId(e.target.value.trim())}
                  className="mt-0.5 border-b-2 border-slate-300 bg-transparent focus:border-blue-500 focus:outline-none text-lg font-mono font-bold w-48 transition-colors"
                  placeholder="SN- or XAUS-"
                />
              </div>

              <div className="flex flex-col items-end">
                <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">Progress</span>
                <div className="flex items-baseline gap-1 mt-0.5">
                  <span className="text-2xl font-bold font-mono text-slate-900">{samples.length}</span>
                  <span className="text-slate-400 font-mono">/ {TOTAL_SLOTS}</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 grid grid-cols-1 lg:grid-cols-4 gap-8">
        
        {/* Left Col: Controls & Stats */}
        <div className="lg:col-span-1 space-y-6">
          <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-5">
            <h2 className="text-sm font-bold text-slate-900 uppercase tracking-wider mb-4 flex items-center gap-2">
              <ScanLine className="w-4 h-4 text-blue-500" />
              Scanner Simulator
            </h2>
            
            <div className="space-y-3">
              <button 
                onClick={() => handleScanSample()}
                disabled={samples.length >= TOTAL_SLOTS || isSimulating}
                className="w-full bg-slate-900 hover:bg-slate-800 disabled:bg-slate-300 disabled:cursor-not-allowed text-white font-medium py-2.5 px-4 rounded-lg transition-colors flex justify-center items-center gap-2"
              >
                Manual Scan
              </button>
              
              <button 
                onClick={() => handleScanSample(true)}
                disabled={samples.length >= TOTAL_SLOTS || isSimulating}
                className="w-full bg-red-50 hover:bg-red-100 text-red-700 font-medium py-2 px-4 rounded-lg border border-red-200 transition-colors flex justify-center items-center gap-2"
              >
                Force Error Scan
              </button>

              <div className="pt-4 border-t border-slate-100">
                <button 
                  onClick={toggleSimulation}
                  disabled={samples.length >= TOTAL_SLOTS}
                  className={`w-full font-medium py-2.5 px-4 rounded-lg border-2 transition-colors flex justify-center items-center gap-2 ${
                    isSimulating 
                      ? 'bg-amber-100 border-amber-300 text-amber-800 hover:bg-amber-200' 
                      : 'bg-white border-blue-200 text-blue-700 hover:bg-blue-50'
                  }`}
                >
                  {isSimulating ? 'Stop Auto-Scan' : 'Start Auto-Scan'}
                </button>
              </div>

              <div className="pt-2">
                 <button 
                  onClick={resetGrid}
                  className="w-full bg-transparent hover:bg-slate-100 text-slate-600 font-medium py-2 px-4 rounded-lg transition-colors flex justify-center items-center gap-2"
                >
                  <RotateCcw className="w-4 h-4" />
                  Reset Rack
                </button>
              </div>
            </div>
          </div>

          {/* Stats Summary */}
          <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-5">
             <h2 className="text-sm font-bold text-slate-900 uppercase tracking-wider mb-4">Summary</h2>
             <div className="space-y-4">
                <div>
                  <div className="flex justify-between text-sm mb-1">
                    <span className="text-slate-600">Successfully Scanned</span>
                    <span className="font-medium text-emerald-600">{scannedCount}</span>
                  </div>
                  <div className="w-full bg-slate-100 rounded-full h-2">
                    <div className="bg-emerald-500 h-2 rounded-full transition-all duration-500" style={{ width: `${(scannedCount / TOTAL_SLOTS) * 100}%` }}></div>
                  </div>
                </div>
                
                <div>
                  <div className="flex justify-between text-sm mb-1">
                    <span className="text-slate-600">Errors Detected</span>
                    <span className="font-medium text-red-600">{errorCount}</span>
                  </div>
                  <div className="w-full bg-slate-100 rounded-full h-2">
                    <div className="bg-red-500 h-2 rounded-full transition-all duration-500" style={{ width: `${(errorCount / TOTAL_SLOTS) * 100}%` }}></div>
                  </div>
                </div>
             </div>
          </div>

          {/* Error Log */}
          {errorLog.length > 0 && (
            <div className="bg-red-50 rounded-xl border border-red-200 p-4">
              <h3 className="text-xs font-bold text-red-800 uppercase tracking-wider mb-3 flex items-center gap-1.5">
                <AlertCircle className="w-3.5 h-3.5" />
                Error Interceptions
              </h3>
              <div className="space-y-3 max-h-48 overflow-y-auto pr-2 custom-scrollbar">
                {errorLog.map((log, idx) => (
                  <div key={idx} className="text-sm">
                    <span className="text-red-400 text-xs font-mono block">
                      {log.time.toLocaleTimeString([], { hour12: false, hour: '2-digit', minute: '2-digit', second: '2-digit' })}
                    </span>
                    <span className="text-red-900 font-medium">{log.msg}</span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>

        {/* Right Col: The Grid */}
        <div className="lg:col-span-3">
          <div className="bg-white rounded-2xl shadow-sm border border-slate-200 p-6 sm:p-8">
            <div className="flex items-center justify-between mb-6">
              <h2 className="text-lg font-bold text-slate-800">Physical Layout Map</h2>
              
              <div className="flex items-center gap-4 text-xs font-medium text-slate-500 bg-slate-100 py-1.5 px-3 rounded-full">
                <div className="flex items-center gap-1.5">
                  <div className="w-3 h-3 rounded-sm bg-blue-500 opacity-80"></div>
                  <span>SN- Format</span>
                </div>
                <div className="flex items-center gap-1.5">
                  <div className="w-3 h-3 rounded-sm bg-emerald-500 opacity-80"></div>
                  <span>XAUS- Format</span>
                </div>
                <div className="flex items-center gap-1.5">
                  <div className="w-3 h-3 rounded-sm bg-red-500 animate-pulse"></div>
                  <span>Error</span>
                </div>
              </div>
            </div>

            {/* 6 rows of 12 slots for 72 total */}
            <div className="grid grid-cols-6 sm:grid-cols-9 md:grid-cols-12 gap-2 sm:gap-3">
              {gridCells}
            </div>
            
          </div>
        </div>

      </div>
    </div>
  );
}
