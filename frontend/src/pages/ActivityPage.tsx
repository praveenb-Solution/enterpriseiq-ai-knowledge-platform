import { keepPreviousData, useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { Button, ErrorMessage } from "../components/ui";
import { useOrganization } from "../layouts/OrganizationLayout";
import { api } from "../services/api";
import type { AuditPage } from "../types/audit";
import { describeActivity } from "../utils/describeActivity";

const cell = "border-b border-slate-200 py-3 pr-4 align-top dark:border-slate-800";

export default function ActivityPage() {
  const { organization_id: id } = useOrganization();
  const [page, setPage] = useState(1);
  const log = useQuery({
    queryKey: [id, "activity", page],
    queryFn: () => api<AuditPage>(`/organizations/${id}/audit-log?page=${page}`),
    placeholderData: keepPreviousData, // the old page stays until the next one is here
    staleTime: 0, // always up to date when an admin opens it
  });

  return (
    <>
      <h1 className="text-3xl font-semibold tracking-tight">Activity</h1>
      <p className="mt-3 max-w-prose text-slate-600 dark:text-slate-400">
        Who did what in this organization, newest first. Questions are private and don't appear here.
      </p>
      <ErrorMessage error={log.error} />
      {log.isPending && <p className="mt-8">Loading…</p>}
      {log.data && (
        <>
          <div className="sheet mt-8 mr-2 overflow-x-auto px-5 py-2">
            <table className="w-full text-left">
              <thead className="text-sm text-slate-600 dark:text-slate-400">
                <tr>
                  <th className={cell}>When</th>
                  <th className={cell}>Who</th>
                  <th className={cell}>What</th>
                </tr>
              </thead>
              <tbody>
                {log.data.entries.map((entry) => (
                  <tr key={entry.id}>
                    <td className={`${cell} text-sm text-slate-600 sm:whitespace-nowrap dark:text-slate-400`}>
                      <time dateTime={entry.created_at}>
                        {new Date(entry.created_at).toLocaleString(undefined, {
                          dateStyle: "medium",
                          timeStyle: "short",
                        })}
                      </time>
                    </td>
                    <td className={`${cell} font-medium sm:whitespace-nowrap`}>{entry.person ?? "Deleted account"}</td>
                    <td
                      className={`${cell} min-w-36 wrap-anywhere ${
                        entry.action === "sign_in_failed" ? "font-medium text-red-700 dark:text-red-400" : ""
                      }`}
                    >
                      {describeActivity(entry)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <nav aria-label="Pages" className="mt-6 flex items-center gap-4">
            <Button look="secondary" disabled={page === 1} onClick={() => setPage(page - 1)}>
              Newer
            </Button>
            <Button
              look="secondary"
              disabled={!log.data.has_more || log.isPlaceholderData}
              onClick={() => setPage(page + 1)}
            >
              Older
            </Button>
            <span className="text-sm text-slate-600 dark:text-slate-400">Page {page}</span>
          </nav>
        </>
      )}
    </>
  );
}
