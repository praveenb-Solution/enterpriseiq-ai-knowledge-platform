import type { ReactNode } from "react";
import { Navigate, Route, Routes } from "react-router";
import { AuthProvider, useAuth } from "./hooks/useAuth";
import DashboardPage from "./pages/DashboardPage";
import LandingPage from "./pages/LandingPage";
import RegisterPage from "./pages/RegisterPage";
import SignInPage from "./pages/SignInPage";

// This only decides what to show. The API checks every request itself.
function Only({ when, children }: { when: "signed-in" | "signed-out"; children: ReactNode }) {
  const { user } = useAuth();
  if (user === undefined) return <p className="p-10 text-center">Loading…</p>;
  if (when === "signed-in" && !user) return <Navigate to="/sign-in" replace />;
  if (when === "signed-out" && user) return <Navigate to="/dashboard" replace />;
  return children;
}

export default function App() {
  return (
    <AuthProvider>
      <div className="min-h-screen bg-slate-50 text-slate-900 dark:bg-slate-950 dark:text-slate-100">
        <Routes>
          <Route path="/" element={<LandingPage />} />
          <Route path="/sign-in" element={<Only when="signed-out"><SignInPage /></Only>} />
          <Route path="/register" element={<Only when="signed-out"><RegisterPage /></Only>} />
          <Route path="/dashboard" element={<Only when="signed-in"><DashboardPage /></Only>} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </div>
    </AuthProvider>
  );
}
