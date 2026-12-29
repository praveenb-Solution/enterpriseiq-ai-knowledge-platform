import { useQuery } from "@tanstack/react-query";
import { Upload } from "lucide-react";
import { useState, type DragEvent } from "react";
import { Link } from "react-router";
import { AccessPicker, isBusy, readableSize, StatusBadge } from "../components/documents";
import { ErrorMessage, inputStyle } from "../components/ui";
import { useOrganization } from "../layouts/OrganizationLayout";
import { api } from "../services/api";
import { queryClient } from "../services/queryClient";
import type { Access, Document } from "../types/documents";

const cell = "border-b border-slate-200 py-3 pr-4 dark:border-slate-800";

export default function DocumentsPage() {
  const { organization_id: id, role } = useOrganization();
  const [search, setSearch] = useState("");
  const documents = useQuery({
    queryKey: [id, "documents"],
    queryFn: () => api<Document[]>(`/organizations/${id}/documents`),
    // Ask again every 1.5 seconds, but only while something is being processed.
    refetchInterval: (query) => (query.state.data?.some(isBusy) ? 1500 : false),
  });
  const words = search.trim().toLowerCase();
  const found = documents.data?.filter((d) => d.filename.toLowerCase().includes(words)) ?? [];

  return (
    <>
      <h1 className="text-3xl font-semibold tracking-tight">Documents</h1>
      {role === "admin" && <UploadArea organizationId={id} />}

      <ErrorMessage error={documents.error} />
      {documents.isPending && <p className="mt-8">Loading…</p>}
      {documents.data?.length === 0 && (
        <p className="mt-10 text-slate-600 dark:text-slate-400">
          {role === "admin" ? "There are no documents yet." : "No documents are shared with you yet."}
        </p>
      )}
      {documents.data && documents.data.length > 0 && (
        <section className="mt-10">
          <input
            type="search"
            aria-label="Search by file name"
            placeholder="Search by file name"
            value={search}
            onChange={(event) => setSearch(event.target.value)}
            className={`w-full max-w-sm ${inputStyle}`}
          />
          {found.length === 0 && <p className="mt-6">No file name contains "{search.trim()}".</p>}
          {found.length > 0 && (
            <div className="sheet mt-6 mr-2 overflow-x-auto px-5 py-2">
              <table className="w-full text-left">
                <thead className="text-sm text-slate-600 dark:text-slate-400">
                  <tr>
                    <th className={cell}>Name</th>
                    <th className={cell}>Status</th>
                    <th className={cell}>Who can read it</th>
                    <th className={cell}>Uploaded</th>
                  </tr>
                </thead>
                <tbody>
                  {found.map((document) => (
                    <tr key={document.id}>
                      <td className={`${cell} break-all`}>
                        <Link to={document.id} className="font-medium underline-offset-4 hover:underline">
                          {document.filename}
                        </Link>
                        <span className="block text-sm text-slate-600 dark:text-slate-400">
                          {readableSize(document.size_bytes)}
                        </span>
                      </td>
                      <td className={cell}><StatusBadge status={document.status} /></td>
                      <td className={cell}>
                        {document.visibility === "organization" ? "Everyone" : "Chosen people"}
                      </td>
                      <td className={cell}>{new Date(document.created_at).toLocaleDateString()}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>
      )}
    </>
  );
}

function UploadArea({ organizationId }: { organizationId: string }) {
  const [access, setAccess] = useState<Access>({ visibility: "restricted", reader_ids: [] });
  const [over, setOver] = useState(false);
  const [current, setCurrent] = useState<string | null>(null);
  const [problems, setProblems] = useState<string[]>([]);

  // One file at a time. A file with a problem does not stop the others.
  async function upload(files: File[]) {
    if (current || files.length === 0) return;
    setProblems([]);
    for (const file of files) {
      setCurrent(file.name);
      const form = new FormData();
      form.append("file", file);
      form.append("visibility", access.visibility);
      if (access.visibility === "restricted") {
        for (const reader of access.reader_ids) form.append("reader_ids", reader);
      }
      try {
        await api(`/organizations/${organizationId}/documents`, { method: "POST", body: form });
      } catch (error) {
        setProblems((earlier) => [...earlier, `${file.name}: ${(error as Error).message}`]);
      }
      await queryClient.invalidateQueries({ queryKey: [organizationId, "documents"] });
    }
    setCurrent(null);
  }

  function drop(event: DragEvent) {
    event.preventDefault();
    setOver(false);
    void upload([...event.dataTransfer.files]);
  }

  return (
    <section className="mt-8 grid gap-6 sm:grid-cols-[1fr_auto]">
      <label
        onDragOver={(event) => {
          event.preventDefault();
          setOver(true);
        }}
        onDragLeave={() => setOver(false)}
        onDrop={drop}
        className={`flex cursor-pointer flex-col items-center justify-center tray p-10 text-center transition-colors focus-within:outline-3 focus-within:outline-highlight ${
          over ? "bg-highlight/40" : "bg-slate-200 hover:bg-slate-300/70 dark:bg-slate-900 dark:hover:bg-slate-800"
        }`}
      >
        <Upload aria-hidden="true" className="mb-2 size-6" />
        <span className="font-medium">
          {current ? `Uploading ${current}…` : "Drop files here, or click to choose"}
        </span>
        <span className="text-sm text-slate-600 dark:text-slate-400">PDF, Word (.docx) or text, up to 20 MB</span>
        <input
          type="file"
          multiple
          accept=".pdf,.docx,.txt"
          aria-label="Choose files"
          disabled={current !== null}
          onChange={(event) => {
            const files = [...(event.target.files ?? [])];
            event.target.value = ""; // so the same file can be chosen again
            void upload(files);
          }}
          className="sr-only"
        />
      </label>
      <AccessPicker organizationId={organizationId} value={access} onChange={setAccess} />
      {problems.length > 0 && (
        <ul role="alert" className="text-sm font-medium text-red-700 sm:col-span-2 dark:text-red-400">
          {problems.map((problem) => (
            <li key={problem}>{problem}</li>
          ))}
        </ul>
      )}
    </section>
  );
}
