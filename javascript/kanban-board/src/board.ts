// Pure board logic: no DOM here, so everything is easy to test.

export type ColumnId = "todo" | "doing" | "review" | "done";
export type Priority = "low" | "medium" | "high";

export interface Task {
  id: string;
  title: string;
  column: ColumnId;
  priority: Priority;
  tag?: string;
  due?: string; // YYYY-MM-DD
  createdAt: number;
}

export interface Board {
  tasks: Task[];
}

export const COLUMNS: { id: ColumnId; title: string; limit?: number }[] = [
  { id: "todo", title: "To do" },
  { id: "doing", title: "In progress", limit: 3 },
  { id: "review", title: "Review" },
  { id: "done", title: "Done" },
];

const PRIORITY_ORDER: Record<Priority, number> = { high: 0, medium: 1, low: 2 };

let counter = 0;
const newId = () => `t${Date.now().toString(36)}${(counter++).toString(36)}`;

export function addTask(board: Board, input: { title: string; priority?: Priority; tag?: string; due?: string }): Board {
  const title = input.title.trim();
  if (!title) throw new Error("Task title cannot be empty");
  if (title.length > 120) throw new Error("Task title is too long (max 120 characters)");
  if (input.due && !/^\d{4}-\d{2}-\d{2}$/.test(input.due)) throw new Error("Due date must be YYYY-MM-DD");
  const task: Task = {
    id: newId(), title, column: "todo", priority: input.priority ?? "medium",
    tag: input.tag?.trim() || undefined, due: input.due || undefined, createdAt: Date.now(),
  };
  return { tasks: [...board.tasks, task] };
}

export function moveTask(board: Board, id: string, to: ColumnId): Board {
  const task = board.tasks.find((t) => t.id === id);
  if (!task) throw new Error(`Task ${id} not found`);
  if (task.column === to) return board;
  const limit = COLUMNS.find((c) => c.id === to)?.limit;
  if (limit && tasksIn(board, to).length >= limit) {
    throw new Error(`"${COLUMNS.find((c) => c.id === to)!.title}" is full (limit ${limit})`);
  }
  return { tasks: board.tasks.map((t) => (t.id === id ? { ...t, column: to } : t)) };
}

export function deleteTask(board: Board, id: string): Board {
  return { tasks: board.tasks.filter((t) => t.id !== id) };
}

export function tasksIn(board: Board, column: ColumnId, query = ""): Task[] {
  const q = query.trim().toLowerCase();
  return board.tasks
    .filter((t) => t.column === column)
    .filter((t) => !q || t.title.toLowerCase().includes(q) || (t.tag ?? "").toLowerCase().includes(q))
    .sort((a, b) => PRIORITY_ORDER[a.priority] - PRIORITY_ORDER[b.priority] || a.createdAt - b.createdAt);
}

export function isOverdue(task: Task, today = new Date().toISOString().slice(0, 10)): boolean {
  return !!task.due && task.column !== "done" && task.due < today;
}

export function progress(board: Board): number {
  if (!board.tasks.length) return 0;
  return Math.round((tasksIn(board, "done").length / board.tasks.length) * 100);
}

/** Safely read a saved board; returns an empty board if the data is missing or broken. */
export function parseBoard(json: string | null): Board {
  try {
    const data = JSON.parse(json ?? "");
    if (!Array.isArray(data?.tasks)) return { tasks: [] };
    const valid = data.tasks.filter((t: Task) =>
      typeof t?.id === "string" && typeof t?.title === "string" && COLUMNS.some((c) => c.id === t.column));
    return { tasks: valid };
  } catch {
    return { tasks: [] };
  }
}
