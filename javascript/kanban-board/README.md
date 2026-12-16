# Kanban Task Board (TypeScript)

A drag-and-drop task board that runs in the browser and saves to local storage. Written in strict TypeScript with the board logic separated from the UI and covered by unit tests.

![Screenshot](screenshot.png)

## Features
- Four columns: To do, In progress (**WIP limit 3**), Review, Done
- Drag & drop between columns, with a friendly message when a column is full
- Priority (high / medium / low, sorted automatically), tags, due dates
- **Overdue** tasks are highlighted
- Search by title or tag, progress bar, "Clear done"
- Saved in `localStorage`; corrupted or tampered data is ignored safely
- User text is rendered with `textContent` (no HTML injection)

## Tech
TypeScript (strict) · HTML5 Drag and Drop API · CSS Grid · Node.js test runner

## Run
```bash
npm install
npm run build        # compiles src/ to dist/
# then serve the folder, e.g.:  npx serve .   or   python -m http.server
```
The compiled files are included, so you can also just serve the folder without building.

## Tests
```bash
npm test             # 9 unit tests for the board logic
```

---
*Built with the help of AI coding tools; logic reviewed and tested by me.*
