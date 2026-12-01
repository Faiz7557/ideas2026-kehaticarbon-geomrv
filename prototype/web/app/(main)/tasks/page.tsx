"use client";

import { useCallback, useEffect, useState } from "react";
import { useT } from "@/components/ui/lang";
import { PageHeader } from "@/components/ui/page-header";
import { api } from "@/lib/api";
import { TaskCard, type Task } from "./task-card";

export default function TasksPage() {
  const t = useT();
  const [mine, setMine] = useState(true);
  const [tasks, setTasks] = useState<Task[] | null>(null);
  const load = useCallback(() => {
    api<{ tasks: Task[] }>(`/v1/tasks?mine=${mine}`).then((r) => setTasks(r.tasks)).catch(() => setTasks([]));
  }, [mine]);
  useEffect(load, [load]);

  const n = tasks?.length ?? 0;
  return (
    <>
      <PageHeader
        question={t("Apa yang perlu saya putuskan?", "What do I need to decide?")}
        headline={tasks === null ? "…" : n === 0 ? t("Tidak ada tugas terbuka.", "No open tasks.") : t(`${n} tugas menunggu keputusan.`, `${n} tasks await a decision.`)}
      />
      <div role="tablist" className="mb-4 inline-flex rounded-[10px] border border-line bg-panel p-1 text-[13px]">
        {[[true, "Tugas saya", "My tasks"], [false, "Semua", "All"]].map(([v, id, en]) => (
          <button key={String(v)} role="tab" aria-selected={mine === v} onClick={() => setMine(v as boolean)}
            className={`rounded-[8px] px-3 py-1.5 ${mine === v ? "bg-ink text-white" : "text-ink-2"}`}>{t(id as string, en as string)}</button>
        ))}
      </div>
      <div className="grid max-w-3xl gap-3">
        {tasks?.map((task) => <TaskCard key={task.id} task={task} onDone={load} />)}
      </div>
    </>
  );
}
