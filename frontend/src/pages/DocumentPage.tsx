import { useMutation, useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { Link, useNavigate, useParams } from "react-router";
import { AccessPicker, isBusy, readableSize, StatusBadge } from "../components/documents";
import { Button, ErrorMessage } from "../components/ui";
import { useOrganization } from "../layouts/OrganizationLayout";
import { api, download } from "../services/api";
import { queryClient } from "../services/queryClient";
import type { Access, DocumentDetails } from "../types/documents";

const TYPES: Record<string, string> = {
  "application/pdf": "PDF",
  "application/vnd.openxmlformats-officedocument.wordprocessingml.document": "Word",
  "text/plain": "Text",
};

export default function DocumentPage() {
  const { organization_id: id, role } = useOrganization();
  const { documentId } = useParams();
  const navigate = useNavigate();
  const address = `/organizations/${id}/documents/${documentId}`;
  const details = useQuery({
    queryKey: [id, "documents", documentId],
    queryFn: () => api<DocumentDetails>(address),
    refetchInterval: (query) => (query.state.data && isBusy(query.state.data) ? 1500 : false),
  });
  const refresh = () => queryClient.invalidateQueries({ queryKey: [id, "documents"] });

  const save = useMutation({ mutationFn: (filename: string) => download(`${address}/file`, filename) });
  const processAgain = useMutation({
    mutationFn: () => api(`${address}/process`, { method: "POST" }),
    onSuccess: refresh,
  });
  const remove = useMutation({
    mutationFn: () => api(address, { method: "DELETE" }),
    onSuccess: async () => {
      await navigate("..", { relative: "path" });
      queryClient.removeQueries({ queryKey: [id, "documents", documentId] });
      await refresh();
    },
  });

  const document = details.data;
  return (
    <>
      <Link to=".." relative="path" className="text-sm underline">All documents</Link>
      <ErrorMessage error={details.error ?? save.error ?? processAgain.error ?? remove.error} />
      {details.isPending && <p className="mt-8">Loading…</p>}
      {document && (
        <>
          <h1 className="mt-4 text-3xl font-semibold tracking-tight break-all">{document.filename}</h1>
          <p className="mt-4"><StatusBadge status={document.status} /></p>
          {document.error_message && <p className="mt-3">{document.error_message}</p>}

          <dl className="mt-8 grid max-w-md grid-cols-[8rem_1fr] gap-y-2">
            <dt className="text-slate-600 dark:text-slate-400">Type</dt>
            <dd>{TYPES[document.content_type] ?? document.content_type}</dd>
            <dt className="text-slate-600 dark:text-slate-400">Size</dt>
            <dd>{readableSize(document.size_bytes)}</dd>
            <dt className="text-slate-600 dark:text-slate-400">Uploaded</dt>
            <dd>{new Date(document.created_at).toLocaleString()}</dd>
            <dt className="text-slate-600 dark:text-slate-400">Passages</dt>
            <dd>{document.passages}</dd>
          </dl>

          <div className="mt-8 flex flex-wrap gap-3">
            <Button look="secondary" disabled={save.isPending} onClick={() => save.mutate(document.filename)}>
              Download
            </Button>
            {role === "admin" && (
              <>
                <Button
                  look="secondary"
                  disabled={processAgain.isPending || isBusy(document)}
                  onClick={() => processAgain.mutate()}
                >
                  Process again
                </Button>
                <Button
                  look="secondary"
                  disabled={remove.isPending}
                  onClick={() => confirm(`Delete ${document.filename}? This can't be undone.`) && remove.mutate()}
                >
                  Delete
                </Button>
              </>
            )}
          </div>
          {document.reader_ids && (
            <Sharing
              organizationId={id}
              address={address}
              saved={{ visibility: document.visibility, reader_ids: document.reader_ids }}
            />
          )}
        </>
      )}
    </>
  );
}

function Sharing({ organizationId, address, saved }: { organizationId: string; address: string; saved: Access }) {
  const [access, setAccess] = useState(saved);
  const change = useMutation({
    mutationFn: () =>
      api(`${address}/access`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(access),
      }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: [organizationId, "documents"] }),
  });

  return (
    <section className="mt-12 border-t border-slate-200 pt-8 dark:border-slate-800">
      <h2 className="mb-4 text-xl font-semibold">Sharing</h2>
      <AccessPicker
        organizationId={organizationId}
        value={access}
        onChange={(value) => {
          setAccess(value);
          change.reset();
        }}
      />
      <ErrorMessage error={change.error} />
      <div className="mt-5 flex items-center gap-3">
        <Button disabled={change.isPending} onClick={() => change.mutate()}>Save sharing</Button>
        <span role="status">{change.isSuccess && "Saved"}</span>
      </div>
    </section>
  );
}
