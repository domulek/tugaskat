// frontend/app.js
const API_BASE = "http://localhost:5000/api";

async function loadData() {
  const dashRes = await fetch(`${API_BASE}/dashboard`);
  const dash = await dashRes.json();
  document.getElementById("total-prod").innerText = dash.total_products;
  document.getElementById("total-cat").innerText = dash.total_categories;
  document.getElementById("total-trx").innerText = dash.total_transactions;

  const prodRes = await fetch(`${API_BASE}/products`);
  const products = await prodRes.json();
  const tbody = document.getElementById("product-table");
  const select = document.getElementById("trx-product");
  tbody.innerHTML = "";
  select.innerHTML = "";

  products.forEach(p => {
    tbody.innerHTML += `<tr><td>${p.product_id}</td><td>${p.product_name}</td><td>Rp ${p.price.toLocaleString()}</td><td>${p.stock}</td></tr>`;
    select.innerHTML += `<option value="${p.product_id}">${p.product_name} (Stok: ${p.stock})</option>`;
  });
}

document.getElementById("trx-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const payload = {
    product_id: document.getElementById("trx-product").value,
    quantity: document.getElementById("trx-qty").value
  };
  const res = await fetch(`${API_BASE}/transactions`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });
  if (res.ok) {
    alert("Transaksi berhasil & stok diperbarui!");
    loadData();
  } else {
    const err = await res.json();
    alert(err.error);
  }
});

loadData();