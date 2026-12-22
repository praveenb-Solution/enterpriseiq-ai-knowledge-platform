import { useOrganization } from "../layouts/OrganizationLayout";
import { useAuth } from "../hooks/useAuth";

export default function OverviewPage() {
  const { user } = useAuth();
  const { role } = useOrganization();
  return (
    <>
      <h1 className="text-3xl font-semibold tracking-tight">Welcome, {user?.full_name}</h1>
      <p className="mt-4 max-w-xl text-slate-600 dark:text-slate-400">
        {role === "admin"
          ? "You are an admin here. Open People to invite colleagues."
          : "You are a member here."}{" "}
        Uploading documents and asking questions are still in development.
      </p>
    </>
  );
}
