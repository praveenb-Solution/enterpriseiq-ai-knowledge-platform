import { ChartColumn, FileText, History, LayoutDashboard, MessageCircle, Users } from "lucide-react";
import { useState } from "react";
import { Navigate, NavLink, Outlet, useNavigate, useOutletContext, useParams } from "react-router";
import { Button, ErrorMessage, inputStyle } from "../components/ui";
import { useAuth } from "../hooks/useAuth";
import type { Membership } from "../types/auth";

// The address says which organization is open: /org/<id>/people
export default function OrganizationLayout() {
  const { user, signOut } = useAuth();
  const { organizationId } = useParams();
  const navigate = useNavigate();
  const [error, setError] = useState<Error | null>(null);
  const current = user?.memberships.find((m) => m.organization_id === organizationId);
  if (!user || !current) return <Navigate to="/dashboard" replace />;

  const links = [
    { to: "", label: "Overview", Icon: LayoutDashboard },
    { to: "chat", label: "Ask", Icon: MessageCircle },
    { to: "documents", label: "Documents", Icon: FileText },
  ];
  if (current.role === "admin") {
    links.push(
      { to: "people", label: "People", Icon: Users },
      { to: "dashboard", label: "Dashboard", Icon: ChartColumn },
      { to: "activity", label: "Activity", Icon: History },
    );
  }

  return (
    <div className="min-h-screen md:grid md:grid-cols-[15rem_1fr]">
      <aside className="flex flex-col gap-6 bg-pine p-5 text-white md:sticky md:top-0 md:h-screen md:overflow-y-auto md:pr-0">
        <span className="wide text-xl font-bold">EnterpriseIQ</span>
        {user.memberships.length > 1 ? (
          <select
            aria-label="Organization"
            value={current.organization_id}
            onChange={(event) => navigate(`/org/${event.target.value}`)}
            className={`w-full text-pine md:w-[calc(100%-1.25rem)] dark:text-white ${inputStyle}`}
          >
            {user.memberships.map((m) => (
              <option key={m.organization_id} value={m.organization_id}>
                {m.organization_name}
              </option>
            ))}
          </select>
        ) : (
          <p className="font-medium">{current.organization_name}</p>
        )}
        <nav aria-label="Main" className="flex flex-wrap gap-1 md:flex-col md:flex-nowrap">
          {links.map(({ to, label, Icon }) => (
            <NavLink
              key={label}
              to={to}
              end={to === ""}
              className="flex items-center gap-2 rounded-md px-3 py-2.5 font-medium hover:bg-white/10 aria-[current=page]:bg-slate-50 aria-[current=page]:text-pine md:rounded-r-none md:aria-[current=page]:shadow-[-6px_6px_12px_-4px_rgb(2_24_27/0.6)] dark:aria-[current=page]:bg-slate-950 dark:aria-[current=page]:text-white"
            >
              <Icon aria-hidden="true" className="size-4" />
              {label}
            </NavLink>
          ))}
        </nav>
        <div className="text-sm md:mt-auto">
          <p className="mb-2 truncate text-slate-200">{user.email}</p>
          <Button look="secondary" className="text-pine dark:text-white" onClick={() => signOut().catch(setError)}>
            Sign out
          </Button>
          <ErrorMessage error={error} />
        </div>
      </aside>
      <main className="max-w-5xl px-6 py-10 md:px-12">
        <Outlet key={current.organization_id} context={current} />
      </main>
    </div>
  );
}

export function useOrganization(): Membership {
  return useOutletContext<Membership>();
}
