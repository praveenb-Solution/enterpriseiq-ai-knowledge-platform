import { FileText, LayoutDashboard, MessageCircle, Users } from "lucide-react";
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
  if (current.role === "admin") links.push({ to: "people", label: "People", Icon: Users });

  return (
    <div className="min-h-screen md:grid md:grid-cols-[15rem_1fr]">
      <aside className="flex flex-col gap-6 border-b border-slate-200 p-5 md:sticky md:top-0 md:h-screen md:overflow-y-auto md:border-r md:border-b-0 dark:border-slate-800">
        <span className="text-lg font-semibold text-brand dark:text-brand-light">EnterpriseIQ</span>
        {user.memberships.length > 1 ? (
          <select
            aria-label="Organization"
            value={current.organization_id}
            onChange={(event) => navigate(`/org/${event.target.value}`)}
            className={`w-full ${inputStyle}`}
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
              className="flex items-center gap-2 rounded-md px-3 py-2 hover:bg-slate-200 aria-[current=page]:bg-brand/10 aria-[current=page]:font-medium aria-[current=page]:text-brand dark:hover:bg-slate-800 dark:aria-[current=page]:bg-brand-light/15 dark:aria-[current=page]:text-brand-light"
            >
              <Icon aria-hidden="true" className="size-4" />
              {label}
            </NavLink>
          ))}
        </nav>
        <div className="text-sm md:mt-auto">
          <p className="mb-2 truncate text-slate-600 dark:text-slate-400">{user.email}</p>
          <Button look="secondary" onClick={() => signOut().catch(setError)}>
            Sign out
          </Button>
          <ErrorMessage error={error} />
        </div>
      </aside>
      <main className="max-w-4xl px-6 py-10 md:px-10">
        <Outlet key={current.organization_id} context={current} />
      </main>
    </div>
  );
}

export function useOrganization(): Membership {
  return useOutletContext<Membership>();
}
