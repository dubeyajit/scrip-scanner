(function () {
  const filterInput = document.getElementById("filter");
  const table = document.getElementById("results");
  const modal = document.getElementById("detail-modal");
  const detailTitle = document.getElementById("detail-title");
  const detailBody = document.getElementById("detail-body");
  const detailClose = document.getElementById("detail-close");

  if (filterInput && table) {
    filterInput.addEventListener("input", (e) => {
      const q = e.target.value.toLowerCase().trim();
      table.querySelectorAll("tbody tr").forEach((tr) => {
        tr.style.display = tr.textContent.toLowerCase().includes(q) ? "" : "none";
      });
    });
  }

  if (table) {
    let lastSort = { key: null, asc: true };
    table.querySelectorAll("th[data-sort]").forEach((th) => {
      th.addEventListener("click", () => {
        const key = th.dataset.sort;
        const asc = lastSort.key === key ? !lastSort.asc : true;
        lastSort = { key, asc };
        const tbody = table.tBodies[0];
        const rows = Array.from(tbody.querySelectorAll("tr"));
        const idx = Array.from(th.parentNode.children).indexOf(th);
        rows.sort((a, b) => {
          const av = a.children[idx].textContent.trim();
          const bv = b.children[idx].textContent.trim();
          const an = parseFloat(av.replace(/[^\d.\-]/g, ""));
          const bn = parseFloat(bv.replace(/[^\d.\-]/g, ""));
          if (!isNaN(an) && !isNaN(bn)) return asc ? an - bn : bn - an;
          return asc ? av.localeCompare(bv) : bv.localeCompare(av);
        });
        rows.forEach((r) => tbody.appendChild(r));
      });
    });
  }

  document.querySelectorAll("[data-detail]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const symbol = btn.dataset.detail;
      detailTitle.textContent = symbol;
      detailBody.innerHTML = '<p class="muted">Loading…</p>';
      if (modal && modal.showModal) modal.showModal();
      try {
        const resp = await fetch(`/api/stock/${encodeURIComponent(symbol)}`);
        if (!resp.ok) throw new Error("not found");
        const r = await resp.json();
        detailBody.innerHTML = `
          <dl>
            <dt>Close</dt><dd>${r.close.toFixed(2)}</dd>
            <dt>RSI</dt><dd>${r.rsi.toFixed(2)}</dd>
            <dt>MACD</dt><dd>${r.macd.toFixed(4)}</dd>
            <dt>Signal</dt><dd>${r.signal.toFixed(4)}</dd>
            <dt>Histogram</dt><dd>${r.hist.toFixed(4)}</dd>
            <dt>MACD cross up</dt><dd>${r.macd_cross_up ? "Yes" : "No"}</dd>
            <dt>DMA 50</dt><dd>${r.dma50.toFixed(2)}</dd>
            <dt>DMA 200</dt><dd>${r.dma200.toFixed(2)}</dd>
            <dt>Price &gt; DMA 50</dt><dd>${r.price_above_dma50 ? "Yes" : "No"}</dd>
            <dt>Price &gt; DMA 200</dt><dd>${r.price_above_dma200 ? "Yes" : "No"}</dd>
            <dt>DMA 50 &gt; DMA 200</dt><dd>${r.dma50_above_dma200 ? "Yes" : "No"}</dd>
            <dt>Volume / 20-day avg</dt><dd>${r.volume_strength.toFixed(2)}×</dd>
          </dl>
          <div class="row-notes muted">${r.notes || "—"}</div>
        `;
      } catch (e) {
        detailBody.innerHTML = `<p class="muted">Could not load details.</p>`;
      }
    });
  });

  if (detailClose && modal) {
    detailClose.addEventListener("click", () => modal.close());
    modal.addEventListener("click", (e) => {
      if (e.target === modal) modal.close();
    });
  }
})();
