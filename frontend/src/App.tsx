import { QueryClientProvider } from "@tanstack/react-query";
import { lazy, Suspense, type ReactNode } from "react";
import { Navigate, Route, Routes, useLocation } from "react-router";
import { AuthProvider, useAuth } from "./hooks/useAuth";
import OrganizationLayout from "./layouts/OrganizationLayout";
import ActivityPage from "./pages/ActivityPage";
import ChatPage from "./pages/ChatPage";
import DocumentPage from "./pages/DocumentPage";
import DocumentsPage from "./pages/DocumentsPage";
import ForgotPasswordPage from "./pages/ForgotPasswordPage";
import JoinPage from "./pages/JoinPage";
import LandingPage from "./pages/LandingPage";
import OverviewPage from "./pages/OverviewPage";
import PeoplePage from "./pages/PeoplePage";
import RegisterPage from "./pages/RegisterPage";
import ResetPasswordPage from "./pages/ResetPasswordPage";
import SignInPage from "./pages/SignInPage";
import { queryClient } from "./services/queryClient";

// The charts are large, so only people who open the dashboard download them.
const DashboardPage = lazy(() => import("./pages/DashboardPage"));

// This only decides what to show. The API checks every request itself.
function Only({ when, children }: { when: "signed-in" | "signed-out"; children: ReactNode }) {
  const { user } = useAuth();
  const { state } = useLocation();
  if (user === undefined) return <p className="p-10 text-center">Loading…</p>;
  if (when === "signed-in" && !user) return <Navigate to="/sign-in" replace />;
  if (when === "signed-out" && user) return <Navigate to={state?.returnTo ?? "/dashboard"} replace />;
  return children;
}

function FirstOrganization() {
  const { user, signOut } = useAuth();
  const first = user?.memberships[0];
  if (first) return <Navigate to={`/org/${first.organization_id}`} replace />;
  return (
    <main className="mx-auto max-w-md px-6 py-16">
      <h1 className="text-3xl font-semibold tracking-tight">You're not in an organization</h1>
      <p className="my-4">Ask an admin for an invitation link.</p>
      <button className="underline" onClick={() => signOut()}>Sign out</button>
    </main>
  );
}

export default function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <AuthProvider>
        <div className="min-h-screen bg-slate-50 text-slate-900 dark:bg-slate-950 dark:text-slate-100">
          <Routes>
            <Route path="/" element={<LandingPage />} />
            <Route path="/join" element={<JoinPage />} />
            <Route path="/forgot-password" element={<ForgotPasswordPage />} />
            <Route path="/reset-password" element={<ResetPasswordPage />} />
            <Route path="/sign-in" element={<Only when="signed-out"><SignInPage /></Only>} />
            <Route path="/register" element={<Only when="signed-out"><RegisterPage /></Only>} />
            <Route path="/dashboard" element={<Only when="signed-in"><FirstOrganization /></Only>} />
            <Route path="/org/:organizationId" element={<Only when="signed-in"><OrganizationLayout /></Only>}>
              <Route index element={<OverviewPage />} />
              <Route path="chat" element={<ChatPage />} />
              <Route path="chat/:conversationId" element={<ChatPage />} />
              <Route path="documents" element={<DocumentsPage />} />
              <Route path="documents/:documentId" element={<DocumentPage />} />
              <Route path="people" element={<PeoplePage />} />
              <Route path="activity" element={<ActivityPage />} />
              <Route
                path="dashboard"
                element={<Suspense fallback={<p>Loading…</p>}><DashboardPage /></Suspense>}
              />
            </Route>
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </div>
      </AuthProvider>
    </QueryClientProvider>
  );
}
