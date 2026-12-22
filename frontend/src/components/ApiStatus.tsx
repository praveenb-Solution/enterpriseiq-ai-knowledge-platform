import { useEffect, useState } from "react";
import { isApiRunning } from "../services/api";

export default function ApiStatus() {
  const [running, setRunning] = useState<boolean | null>(null);

  useEffect(() => {
    isApiRunning().then(setRunning);
  }, []);

  const text = running === null ? "Checking the API…" : running ? "API is running" : "API is not running";
  const dot = running === null ? "bg-slate-400" : running ? "bg-emerald-500" : "bg-red-500";

  return (
    <p role="status" className="flex items-center gap-2 text-sm">
      <span aria-hidden="true" className={`size-2.5 rounded-full ${dot}`} />
      {text}
    </p>
  );
}
