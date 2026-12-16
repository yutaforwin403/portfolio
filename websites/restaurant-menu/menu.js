// Menu data. In a real project this could come from a JSON file or an API.
const DISHES = [
  { id: 1, name: "Burrata & Heirloom Tomato", cat: "Starters", price: 12.5, desc: "Creamy burrata, basil oil, sea salt.", tags: ["veg", "gf"], hot: false },
  { id: 2, name: "Grilled Octopus", cat: "Starters", price: 16, desc: "Smoked paprika, lemon, crispy potatoes.", tags: ["gf"], hot: true },
  { id: 3, name: "Hummus Trio", cat: "Starters", price: 9.5, desc: "Classic, beetroot and roasted pepper, warm pita.", tags: ["veg"], hot: false },
  { id: 4, name: "Margherita", cat: "Pizza", price: 13, desc: "San Marzano tomato, fior di latte, basil.", tags: ["veg"], hot: false },
  { id: 5, name: "Spicy Salami", cat: "Pizza", price: 15.5, desc: "Calabrian salami, chili honey, mozzarella.", tags: [], hot: true },
  { id: 6, name: "Mushroom & Truffle", cat: "Pizza", price: 17, desc: "Wild mushrooms, truffle cream, thyme.", tags: ["veg"], hot: false },
  { id: 7, name: "Lamb Kofta Plate", cat: "Mains", price: 21, desc: "Charred lamb, tahini yogurt, herb salad.", tags: ["gf"], hot: false },
  { id: 8, name: "Sea Bass Fillet", cat: "Mains", price: 24, desc: "Fennel, capers, brown butter.", tags: ["gf"], hot: false },
  { id: 9, name: "Aubergine Parmigiana", cat: "Mains", price: 18, desc: "Layered aubergine, tomato, parmesan.", tags: ["veg", "gf"], hot: false },
  { id: 10, name: "Pistachio Baklava", cat: "Desserts", price: 7.5, desc: "Honey syrup, clotted cream.", tags: ["veg"], hot: false },
  { id: 11, name: "Olive Oil Cake", cat: "Desserts", price: 8, desc: "Citrus glaze, mascarpone.", tags: ["veg"], hot: false },
  { id: 12, name: "Fresh Mint Lemonade", cat: "Drinks", price: 4.5, desc: "Made to order.", tags: ["veg", "gf"], hot: false },
];
const CATEGORIES = ["All", ...new Set(DISHES.map((d) => d.cat))];
const state = { cat: "All", query: "", veg: false, gf: false, order: new Map() };

const $ = (id) => document.getElementById(id);
const money = (n) => `$${n.toFixed(2)}`;

function filtered() {
  const q = state.query.trim().toLowerCase();
  return DISHES.filter((d) =>
    (state.cat === "All" || d.cat === state.cat) &&
    (!state.veg || d.tags.includes("veg")) &&
    (!state.gf || d.tags.includes("gf")) &&
    (!q || `${d.name} ${d.desc}`.toLowerCase().includes(q)));
}

function renderTabs() {
  $("tabs").innerHTML = CATEGORIES.map((c) =>
    `<button role="tab" aria-selected="${c === state.cat}" data-cat="${c}">${c}</button>`).join("");
}

function renderMenu() {
  const list = filtered();
  $("count").textContent = `${list.length} dish${list.length === 1 ? "" : "es"}`;
  $("menu").innerHTML = list.length ? list.map((d) => `
    <article class="dish" data-testid="dish">
      <div class="dish-top"><h3>${d.name}</h3><span class="price">${money(d.price)}</span></div>
      <p>${d.desc}</p>
      <div class="dish-bottom">
        <div class="tags">
          ${d.tags.includes("veg") ? '<span class="tag veg">Vegetarian</span>' : ""}
          ${d.tags.includes("gf") ? '<span class="tag gf">Gluten-free</span>' : ""}
          ${d.hot ? '<span class="tag hot">Spicy</span>' : ""}
        </div>
        <button class="add" data-id="${d.id}" aria-label="Add ${d.name}">+ Add</button>
      </div>
    </article>`).join("")
    : `<p class="empty">No dishes match your filters.</p>`;
}

function renderOrder() {
  const items = [...state.order.entries()].map(([id, qty]) => ({ ...DISHES.find((d) => d.id === id), qty }));
  const count = items.reduce((s, i) => s + i.qty, 0);
  const total = items.reduce((s, i) => s + i.qty * i.price, 0);
  $("order-count").textContent = count;
  $("order-total").textContent = money(total);
  $("order-list").innerHTML = items.map((i) => `
    <li><span class="qty">${i.qty}×</span> ${i.name}
      <span class="line">${money(i.qty * i.price)}</span>
      <button class="remove" data-id="${i.id}" aria-label="Remove one ${i.name}">−</button></li>`).join("")
    || '<li class="muted">Nothing added yet.</li>';
}

$("tabs").addEventListener("click", (e) => {
  const cat = e.target.dataset.cat;
  if (cat) { state.cat = cat; renderTabs(); renderMenu(); }
});
$("search").addEventListener("input", (e) => { state.query = e.target.value; renderMenu(); });
$("veg").addEventListener("change", (e) => { state.veg = e.target.checked; renderMenu(); });
$("gf").addEventListener("change", (e) => { state.gf = e.target.checked; renderMenu(); });
$("menu").addEventListener("click", (e) => {
  const id = Number(e.target.dataset.id);
  if (id) { state.order.set(id, (state.order.get(id) || 0) + 1); renderOrder(); }
});
$("order-list").addEventListener("click", (e) => {
  const id = Number(e.target.dataset.id);
  if (!id) return;
  const qty = state.order.get(id) - 1;
  qty > 0 ? state.order.set(id, qty) : state.order.delete(id);
  renderOrder();
});

renderTabs(); renderMenu(); renderOrder();
