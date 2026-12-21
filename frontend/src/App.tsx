import { AppLayout } from "@/components/layout/AppLayout";
import { useAnalysis } from "@/hooks/useAnalysis";
import { HomePage } from "@/pages/HomePage";
import { ResultsPage } from "@/pages/ResultsPage";
import { LandingPage } from "@/pages/LandingPage";
import { BrowserRouter, Navigate, Route, Routes, useNavigate } from "react-router-dom";
import { useEffect } from "react";

function BriefReadyApp() {
  const analysis = useAnalysis();
  const navigate = useNavigate();

  useEffect(() => {
    if (analysis.status === "success") {
      navigate("/results", { replace: true });
    }
  }, [analysis.status, navigate]);

  function startNewAnalysis() {
    analysis.reset();
    navigate("/intake");
  }

  return (
    <AppLayout>
      <Routes>
        <Route path="/" element={<LandingPage />} />
        <Route
          path="/intake"
          element={
            <div className="mx-auto max-w-6xl px-4 py-8 sm:px-8 sm:py-12">
              <HomePage
                status={analysis.status === "success" ? "idle" : analysis.status}
                error={analysis.error}
                onSubmit={analysis.analyze}
                onCancel={analysis.cancel}
                onReset={analysis.reset}
              />
            </div>
          }
        />
        <Route
          path="/results"
          element={
            analysis.status === "success" ? (
              <div className="mx-auto max-w-6xl px-4 py-8 sm:px-8 sm:py-12">
                <ResultsPage data={analysis.data} onNewAnalysis={startNewAnalysis} />
              </div>
            ) : (
              <Navigate to="/intake" replace />
            )
          }
        />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </AppLayout>
  );
}

export default function App() {
  return (
    <BrowserRouter future={{ v7_startTransition: true, v7_relativeSplatPath: true }}>
      <BriefReadyApp />
    </BrowserRouter>
  );
}
