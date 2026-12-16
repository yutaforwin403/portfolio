// DOM layer: renders the board, handles forms, drag & drop and saving to localStorage.
import { addTask, COLUMNS, deleteTask, isOverdue, moveTask, parseBoard, progress, tasksIn } from "./board.js";
const STORAGE_KEY = "kanban-board-v1";
let board = parseBoard(localStorage.getItem(STORAGE_KEY));
let query = "";
const $ = (sel) => document.querySelector(sel);
const save = () => localStorage.setItem(STORAGE_KEY, JSON.stringify(board));
function toast(msg) {
    const el = $("#toast");
    el.textContent = msg;
    el.classList.add("show");
    setTimeout(() => el.classList.remove("show"), 2200);
}
function card(task) {
    const el = document.createElement("article");
    el.className = `task p-${task.priority}${isOverdue(task) ? " overdue" : ""}`;
    el.draggable = true;
    el.dataset.id = task.id;
    el.setAttribute("data-testid", "task");
    const title = document.createElement("h3");
    title.textContent = task.title; // textContent: user input is never parsed as HTML
    const meta = document.createElement("div");
    meta.className = "meta";
    const pr = document.createElement("span");
    pr.className = `prio ${task.priority}`;
    pr.textContent = task.priority;
    meta.append(pr);
    if (task.tag) {
        const tag = document.createElement("span");
        tag.className = "tag";
        tag.textContent = `#${task.tag}`;
        meta.append(tag);
    }
    if (task.due) {
        const due = document.createElement("span");
        due.className = "due";
        due.textContent = (isOverdue(task) ? "⚠ " : "") + task.due;
        meta.append(due);
    }
    const del = document.createElement("button");
    del.className = "delete";
    del.setAttribute("aria-label", `Delete ${task.title}`);
    del.textContent = "✕";
    del.onclick = () => { board = deleteTask(board, task.id); save(); render(); };
    el.append(title, meta, del);
    el.addEventListener("dragstart", (e) => { e.dataTransfer.setData("text/plain", task.id); el.classList.add("dragging"); });
    el.addEventListener("dragend", () => el.classList.remove("dragging"));
    return el;
}
function render() {
    const wrap = $("#columns");
    wrap.replaceChildren(...COLUMNS.map((col) => {
        const tasks = tasksIn(board, col.id, query);
        const section = document.createElement("section");
        section.className = "column";
        section.dataset.column = col.id;
        const head = document.createElement("header");
        head.innerHTML = `<h2></h2><span class="count"></span>`;
        head.querySelector("h2").textContent = col.title;
        head.querySelector(".count").textContent = col.limit ? `${tasksIn(board, col.id).length}/${col.limit}` : String(tasks.length);
        const list = document.createElement("div");
        list.className = "list";
        list.append(...tasks.map(card));
        if (!tasks.length) {
            const empty = document.createElement("p");
            empty.className = "empty";
            empty.textContent = "Drop tasks here";
            list.append(empty);
        }
        section.append(head, list);
        section.addEventListener("dragover", (e) => { e.preventDefault(); section.classList.add("over"); });
        section.addEventListener("dragleave", () => section.classList.remove("over"));
        section.addEventListener("drop", (e) => {
            e.preventDefault();
            section.classList.remove("over");
            try {
                board = moveTask(board, e.dataTransfer.getData("text/plain"), col.id);
                save();
                render();
            }
            catch (err) {
                toast(err.message);
            }
        });
        return section;
    }));
    const pct = progress(board);
    $("#progress-bar").style.width = `${pct}%`;
    $("#progress-text").textContent = `${pct}% done · ${board.tasks.length} tasks`;
}
$("#new-task").addEventListener("submit", (e) => {
    e.preventDefault();
    const form = e.target;
    const data = new FormData(form);
    try {
        board = addTask(board, {
            title: String(data.get("title") ?? ""),
            priority: data.get("priority"),
            tag: String(data.get("tag") ?? ""),
            due: String(data.get("due") ?? ""),
        });
        save();
        form.reset();
        render();
    }
    catch (err) {
        toast(err.message);
    }
});
$("#search").addEventListener("input", (e) => { query = e.target.value; render(); });
$("#clear-done").addEventListener("click", () => {
    board = { tasks: board.tasks.filter((t) => t.column !== "done") };
    save();
    render();
});
render();
