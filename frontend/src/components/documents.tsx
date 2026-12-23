import { useQuery } from "@tanstack/react-query";
import { api } from "../services/api";
import type { Access, Document, Status, Visibility } from "../types/documents";
import type { Member } from "../types/organizations";
import { ErrorMessage, inputStyle } from "./ui";

const STATUS: Record<Status, { label: string; color: string }> = {
  uploaded: { label: "Waiting", color: "bg-slate-200 text-slate-800 dark:bg-slate-700 dark:text-slate-100" },
  processing: { label: "Processing", color: "bg-amber-100 text-amber-900 dark:bg-amber-900 dark:text-amber-100" },
  ready: { label: "Ready", color: "bg-emerald-100 text-emerald-900 dark:bg-emerald-900 dark:text-emerald-100" },
  failed: { label: "Failed", color: "bg-red-100 text-red-900 dark:bg-red-900 dark:text-red-100" },
};

export function StatusBadge({ status }: { status: Status }) {
  const { label, color } = STATUS[status];
  return <span className={`rounded-full px-2.5 py-1 text-sm font-medium ${color}`}>{label}</span>;
}

export function isBusy(document: Document): boolean {
  return document.status === "uploaded" || document.status === "processing";
}

export function readableSize(bytes: number): string {
  if (bytes < 1024) return `${bytes} bytes`;
  if (bytes < 1024 * 1024) return `${Math.round(bytes / 1024)} KB`;
  return `${(bytes / 1024 / 1024).toFixed(1)} MB`;
}

type PickerProps = { organizationId: string; value: Access; onChange: (value: Access) => void };

export function AccessPicker({ organizationId, value, onChange }: PickerProps) {
  const members = useQuery({
    queryKey: [organizationId, "members"],
    queryFn: () => api<Member[]>(`/organizations/${organizationId}/members`),
  });
  // Admins can always read everything, so only members are listed.
  const people = members.data?.filter((member) => member.role === "member") ?? [];

  function toggle(id: string, chosen: boolean) {
    const others = value.reader_ids.filter((reader) => reader !== id);
    onChange({ ...value, reader_ids: chosen ? [...others, id] : others });
  }

  return (
    <div>
      <label className="text-sm font-medium">
        Who can read it
        <select
          value={value.visibility}
          onChange={(event) => onChange({ ...value, visibility: event.target.value as Visibility })}
          className={`mt-1 block font-normal ${inputStyle}`}
        >
          <option value="restricted">Admins and chosen people</option>
          <option value="organization">Everyone in the organization</option>
        </select>
      </label>
      <ErrorMessage error={members.error} />
      {value.visibility === "restricted" && members.data && (
        <fieldset className="mt-4">
          <legend className="text-sm font-medium">Chosen people</legend>
          {people.length === 0 && (
            <p className="mt-1 text-sm text-slate-600 dark:text-slate-400">
              There are no members yet. Only admins will be able to read it.
            </p>
          )}
          <div className="mt-1 flex max-h-48 flex-col gap-1 overflow-y-auto">
            {people.map((person) => (
              <label key={person.user_id} className="flex items-center gap-2">
                <input
                  type="checkbox"
                  checked={value.reader_ids.includes(person.user_id)}
                  onChange={(event) => toggle(person.user_id, event.target.checked)}
                />
                {person.full_name}
              </label>
            ))}
          </div>
        </fieldset>
      )}
    </div>
  );
}
