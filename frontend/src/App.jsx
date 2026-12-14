import React, { useState } from 'react';
import { ToastContainer } from 'react-toastify';
import 'react-toastify/dist/ReactToastify.css';
import Navbar from './components/Navbar';
import LandingPage from './pages/LandingPage';
import UserDashboard from './pages/UserDashboard';
import MeasurementWizard from './features/wizard/MeasurementWizard';

export default function App() {
  const [view, setView] = useState('landing'); // 'landing' | 'wizard' | 'dashboard'
  const [activeSessionId, setActiveSessionId] = useState(null);

  const openWizardNew = () => {
    setActiveSessionId(null);
    setView('wizard');
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const openExistingSession = (sessionId) => {
    setActiveSessionId(sessionId);
    setView('wizard');
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  return (
    <div className="min-h-screen bg-[#060B19] text-slate-100">
      {/* Hide top Navbar while inside the measurement wizard (sidebar is shown instead) */}
      {view !== 'wizard' && (
        <Navbar
          currentView={view}
          onNavigate={(next) => {
            if (next === 'wizard') {
              openWizardNew();
            } else {
              setView(next);
            }
          }}
        />
      )}

      {view === 'landing' && (
        <LandingPage
          onStartMeasurement={openWizardNew}
          onOpenDashboard={() => setView('dashboard')}
        />
      )}

      {view === 'wizard' && (
        <MeasurementWizard
          initialSessionId={activeSessionId}
          onGoHome={() => setView('landing')}
          onExitToDashboard={() => setView('dashboard')}
        />
      )}

      {view === 'dashboard' && (
        <div className="pt-20">
          <UserDashboard
            onStartNew={openWizardNew}
            onOpenSession={openExistingSession}
          />
        </div>
      )}

      <ToastContainer
        position="top-right"
        autoClose={3800}
        hideProgressBar={false}
        newestOnTop
        closeOnClick
        pauseOnHover
        theme="dark"
        toastClassName="!bg-[#0B1224] !border !border-slate-700/80 !text-slate-100 !rounded-2xl !shadow-2xl"
      />
    </div>
  );
}
