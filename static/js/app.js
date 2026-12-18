document.addEventListener("DOMContentLoaded", () => {
  const toggle = document.querySelector("[data-nav-toggle]");
  const links = document.querySelector("[data-nav-links]");
  if (toggle && links) toggle.addEventListener("click", () => links.classList.toggle("open"));

  const amount = document.getElementById("emiAmount");
  const rate = document.getElementById("emiRate");
  const tenure = document.getElementById("emiTenure");
  function emiPreview() {
    if (!amount || !rate || !tenure) return;
    const p = parseFloat(amount.value) || 0;
    const r = (parseFloat(rate.value) || 0) / 100 / 12;
    const n = parseInt(tenure.value) || 0;
    if (p <= 0 || n <= 0) return;
    let emi = r === 0 ? p / n : p * r * Math.pow(1 + r, n) / (Math.pow(1 + r, n) - 1);
    amount.dataset.preview = emi.toFixed(2);
  }
  [amount, rate, tenure].forEach(element => element && element.addEventListener("input", emiPreview));
});
