import { test } from "node:test";
import assert from "node:assert/strict";
import { addTask, Board, isOverdue, moveTask, parseBoard, progress, tasksIn } from "../src/board.js";

const empty: Board = { tasks: [] };

test("adds a task to To do with defaults", () => {
  const b = addTask(empty, { title: "  Write README  " });
  assert.equal(b.tasks.length, 1);
  assert.equal(b.tasks[0].title, "Write README");
  assert.equal(b.tasks[0].column, "todo");
  assert.equal(b.tasks[0].priority, "medium");
});

test("rejects empty titles and bad dates", () => {
  assert.throws(() => addTask(empty, { title: "   " }), /empty/);
  assert.throws(() => addTask(empty, { title: "x", due: "16/12/2026" }), /YYYY-MM-DD/);
});

test("does not change the original board (immutable)", () => {
  const b = addTask(empty, { title: "A" });
  assert.equal(empty.tasks.length, 0);
  moveTask(b, b.tasks[0].id, "done");
  assert.equal(b.tasks[0].column, "todo");
});

test("moves tasks and respects the WIP limit of In progress", () => {
  let b = empty;
  for (const t of ["A", "B", "C", "D"]) b = addTask(b, { title: t });
  const [a, bb, c, d] = b.tasks.map((t) => t.id);
  b = moveTask(moveTask(moveTask(b, a, "doing"), bb, "doing"), c, "doing");
  assert.equal(tasksIn(b, "doing").length, 3);
  assert.throws(() => moveTask(b, d, "doing"), /full/);
});

test("sorts by priority, then by creation time", () => {
  let b = addTask(empty, { title: "low", priority: "low" });
  b = addTask(b, { title: "high", priority: "high" });
  b = addTask(b, { title: "medium" });
  assert.deepEqual(tasksIn(b, "todo").map((t) => t.title), ["high", "medium", "low"]);
});

test("search matches title and tag, case-insensitive", () => {
  let b = addTask(empty, { title: "Fix login bug", tag: "backend" });
  b = addTask(b, { title: "New logo", tag: "Design" });
  assert.equal(tasksIn(b, "todo", "LOGIN").length, 1);
  assert.equal(tasksIn(b, "todo", "design").length, 1);
});

test("overdue only when not done and date has passed", () => {
  const b = addTask(empty, { title: "Old", due: "2026-01-01" });
  assert.equal(isOverdue(b.tasks[0], "2026-12-16"), true);
  assert.equal(isOverdue(moveTask(b, b.tasks[0].id, "done").tasks[0], "2026-12-16"), false);
});

test("progress percentage", () => {
  let b = addTask(addTask(empty, { title: "A" }), { title: "B" });
  b = moveTask(b, b.tasks[0].id, "done");
  assert.equal(progress(b), 50);
  assert.equal(progress(empty), 0);
});

test("parseBoard survives broken or tampered data", () => {
  assert.deepEqual(parseBoard(null), { tasks: [] });
  assert.deepEqual(parseBoard("{not json"), { tasks: [] });
  const b = parseBoard(JSON.stringify({ tasks: [{ id: "1", title: "ok", column: "todo" }, { id: 2, column: "hack" }] }));
  assert.equal(b.tasks.length, 1);
});
