async function loadRevenue() {
  const res = await fetch("http://127.0.0.1:8000/api/revenue");
  const data = await res.json();

  const labels = data.map(d => d.order_year_month);
  const values = data.map(d => d.amount);

  new Chart(document.getElementById("revenueChart"), {
    type: "line",
    data: {
      labels: labels,
      datasets: [{ label: "Revenue", data: values }]
    }
  });
}

async function loadCustomers() {
  const res = await fetch("http://127.0.0.1:8000/api/top-customers");
  const data = await res.json();

  let html = "<tr><th>Name</th><th>Region</th><th>Spend</th></tr>";

  data.forEach(c => {
    html += `<tr><td>${c.name}</td><td>${c.region}</td><td>${c.total_spend}</td></tr>`;
  });

  document.getElementById("customers").innerHTML = html;
}

loadRevenue();
loadCustomers();