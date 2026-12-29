import { Link } from "react-router";
import { useAuth } from "../hooks/useAuth";
import { useOrganization } from "../layouts/OrganizationLayout";

export default function OverviewPage() {
  const { user } = useAuth();
  const { role } = useOrganization();
  const admin = role === "admin";
  const folders = [
    { to: "chat", title: "Ask a question", text: "Get an answer with its source" },
    {
      to: "documents",
      title: admin ? "Manage documents" : "Read documents",
      text: admin ? "Upload files and choose who reads them" : "Files that are shared with you",
    },
  ];
  if (admin) folders.push({ to: "people", title: "Invite colleagues", text: "Add people and change roles" });

  return (
    <>
      <h1 className="text-4xl font-bold tracking-tight">Welcome, {user?.full_name}</h1>
      <p className="mt-3 text-lg text-slate-600 dark:text-slate-300">
        You are {admin ? "an admin" : "a member"} here. What would you like to do?
      </p>
      <ul className="mt-8 grid gap-x-7 gap-y-8 sm:grid-cols-2 lg:grid-cols-3">
        {folders.map(({ to, title, text }) => (
          <li key={to}>
            <Link to={to} className="folder">
              <span className="folder-back" />
              <span className="folder-paper" />
              <span className="folder-front">
                <span className="wide text-lg font-bold">{title}</span>
                <span className="text-sm text-slate-100">{text}</span>
              </span>
            </Link>
          </li>
        ))}
      </ul>
    </>
  );
}
