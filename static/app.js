const API = '';

// ─── Tab routing ───────────────────────────────────────────────────────────────
document.querySelectorAll('.nav-btn').forEach(btn => {
  btn.addEventListener('click', () => {
    document.querySelectorAll('.nav-btn').forEach(b => b.classList.remove('active'));
    document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
    btn.classList.add('active');
    document.getElementById('tab-' + btn.dataset.tab).classList.add('active');
    if (btn.dataset.tab === 'deals') loadDeals();
    if (btn.dataset.tab === 'buyers') loadBuyers();
    if (btn.dataset.tab === 'contracts') loadContracts();
  });
});

// ─── Utility ───────────────────────────────────────────────────────────────────
async function api(method, path, body) {
  const opts = { method, headers: { 'Content-Type': 'application/json' } };
  if (body) opts.body = JSON.stringify(body);
  const res = await fetch(API + path, opts);
  if (!res.ok) { const e = await res.json(); throw new Error(e.detail || 'Error'); }
  return res.json();
}

function badge(status) {
  return `<span class="badge badge-${status}">${status.replace(/_/g, ' ')}</span>`;
}

function fmt(val, prefix = '$') {
  if (val == null) return '—';
  return prefix + Number(val).toLocaleString();
}

// ─── DEALS ─────────────────────────────────────────────────────────────────────
let dealsCache = [];

async function loadDeals() {
  const status = document.getElementById('deal-status-filter').value;
  const qs = status ? `?status=${status}` : '';
  dealsCache = await api('GET', `/api/deals${qs}`);
  const tbody = document.getElementById('deals-body');
  tbody.innerHTML = dealsCache.map(d => `
    <tr>
      <td>${d.address}</td>
      <td>${d.city}, ${d.state}</td>
      <td>${d.acres ?? '—'}</td>
      <td>${fmt(d.asking_price)}</td>
      <td>${badge(d.status)}</td>
      <td>
        <button class="btn-sm btn-edit" onclick="editDeal('${d.id}')">Edit</button>
        <button class="btn-sm btn-delete" onclick="deleteDeal('${d.id}')">Delete</button>
      </td>
    </tr>`).join('');
}

document.getElementById('deal-status-filter').addEventListener('change', loadDeals);

document.getElementById('btn-new-deal').addEventListener('click', () => {
  document.getElementById('modal-deal-title').textContent = 'New Deal';
  document.getElementById('form-deal').reset();
  document.getElementById('deal-id').value = '';
  document.getElementById('modal-deal').classList.remove('hidden');
});

document.getElementById('cancel-deal').addEventListener('click', () => {
  document.getElementById('modal-deal').classList.add('hidden');
});

document.getElementById('form-deal').addEventListener('submit', async e => {
  e.preventDefault();
  const id = document.getElementById('deal-id').value;
  const payload = {
    address: document.getElementById('deal-address').value,
    city: document.getElementById('deal-city').value,
    state: document.getElementById('deal-state').value,
    zip_code: document.getElementById('deal-zip').value || null,
    acres: parseFloat(document.getElementById('deal-acres').value) || null,
    asking_price: parseFloat(document.getElementById('deal-price').value) || null,
    status: document.getElementById('deal-status').value,
    description: document.getElementById('deal-description').value || null,
  };
  if (id) {
    await api('PATCH', `/api/deals/${id}`, payload);
  } else {
    await api('POST', '/api/deals', payload);
  }
  document.getElementById('modal-deal').classList.add('hidden');
  loadDeals();
});

function editDeal(id) {
  const d = dealsCache.find(x => x.id === id);
  if (!d) return;
  document.getElementById('modal-deal-title').textContent = 'Edit Deal';
  document.getElementById('deal-id').value = d.id;
  document.getElementById('deal-address').value = d.address;
  document.getElementById('deal-city').value = d.city;
  document.getElementById('deal-state').value = d.state;
  document.getElementById('deal-zip').value = d.zip_code || '';
  document.getElementById('deal-acres').value = d.acres || '';
  document.getElementById('deal-price').value = d.asking_price || '';
  document.getElementById('deal-status').value = d.status;
  document.getElementById('deal-description').value = d.description || '';
  document.getElementById('modal-deal').classList.remove('hidden');
}

async function deleteDeal(id) {
  if (!confirm('Delete this deal?')) return;
  await api('DELETE', `/api/deals/${id}`);
  loadDeals();
}

// ─── BUYERS ────────────────────────────────────────────────────────────────────
let buyersCache = [];

async function loadBuyers() {
  buyersCache = await api('GET', '/api/buyers');
  const tbody = document.getElementById('buyers-body');
  tbody.innerHTML = buyersCache.map(b => `
    <tr>
      <td>${b.name}</td>
      <td>${b.email}</td>
      <td>${b.phone || '—'}</td>
      <td>${b.buyer_type || '—'}</td>
      <td>
        <button class="btn-sm btn-edit" onclick="editBuyer('${b.id}')">Edit</button>
        <button class="btn-sm btn-delete" onclick="deleteBuyer('${b.id}')">Delete</button>
      </td>
    </tr>`).join('');
}

document.getElementById('btn-new-buyer').addEventListener('click', () => {
  document.getElementById('modal-buyer-title').textContent = 'New Buyer';
  document.getElementById('form-buyer').reset();
  document.getElementById('buyer-id').value = '';
  document.getElementById('modal-buyer').classList.remove('hidden');
});

document.getElementById('cancel-buyer').addEventListener('click', () => {
  document.getElementById('modal-buyer').classList.add('hidden');
});

document.getElementById('form-buyer').addEventListener('submit', async e => {
  e.preventDefault();
  const id = document.getElementById('buyer-id').value;
  const payload = {
    name: document.getElementById('buyer-name').value,
    email: document.getElementById('buyer-email').value,
    phone: document.getElementById('buyer-phone').value || null,
    buyer_type: document.getElementById('buyer-type').value || null,
    notes: document.getElementById('buyer-notes').value || null,
  };
  if (id) {
    await api('PATCH', `/api/buyers/${id}`, payload);
  } else {
    await api('POST', '/api/buyers', payload);
  }
  document.getElementById('modal-buyer').classList.add('hidden');
  loadBuyers();
});

function editBuyer(id) {
  const b = buyersCache.find(x => x.id === id);
  if (!b) return;
  document.getElementById('modal-buyer-title').textContent = 'Edit Buyer';
  document.getElementById('buyer-id').value = b.id;
  document.getElementById('buyer-name').value = b.name;
  document.getElementById('buyer-email').value = b.email;
  document.getElementById('buyer-phone').value = b.phone || '';
  document.getElementById('buyer-type').value = b.buyer_type || '';
  document.getElementById('buyer-notes').value = b.notes || '';
  document.getElementById('modal-buyer').classList.remove('hidden');
}

async function deleteBuyer(id) {
  if (!confirm('Delete this buyer?')) return;
  await api('DELETE', `/api/buyers/${id}`);
  loadBuyers();
}

// ─── CONTRACTS ─────────────────────────────────────────────────────────────────
let contractsCache = [];

async function loadContracts() {
  if (!dealsCache.length) dealsCache = await api('GET', '/api/deals');
  if (!buyersCache.length) buyersCache = await api('GET', '/api/buyers');
  const status = document.getElementById('contract-status-filter').value;
  const qs = status ? `?status=${status}` : '';
  contractsCache = await api('GET', `/api/contracts${qs}`);
  const tbody = document.getElementById('contracts-body');
  tbody.innerHTML = contractsCache.map(c => {
    const deal = dealsCache.find(d => d.id === c.deal_id);
    const buyer = buyersCache.find(b => b.id === c.buyer_id);
    let esignBadge;
    if (c.seller_signed_at && c.buyer_signed_at) esignBadge = badge('signed');
    else if (c.esign_requested_at) esignBadge = badge('pending');
    else esignBadge = badge('not-requested');
    return `
      <tr>
        <td>${deal ? deal.address : c.deal_id}</td>
        <td>${buyer ? buyer.name : c.buyer_id}</td>
        <td>${fmt(c.assignment_fee)}</td>
        <td>${badge(c.status)}</td>
        <td>${esignBadge}</td>
        <td>
          <button class="btn-sm btn-edit" onclick="editContract('${c.id}')">Edit</button>
          <button class="btn-sm btn-esign" onclick="openEsign('${c.id}')">E-Sign</button>
          <button class="btn-sm btn-upload" onclick="openUpload('${c.id}')">Doc</button>
          ${c.document_filename ? `<a href="/api/contracts/${c.id}/document" class="btn-sm btn-edit" style="text-decoration:none">⬇</a>` : ''}
          <button class="btn-sm btn-delete" onclick="deleteContract('${c.id}')">Delete</button>
        </td>
      </tr>`;
  }).join('');
}

document.getElementById('contract-status-filter').addEventListener('change', loadContracts);

document.getElementById('btn-new-contract').addEventListener('click', async () => {
  if (!dealsCache.length) dealsCache = await api('GET', '/api/deals');
  if (!buyersCache.length) buyersCache = await api('GET', '/api/buyers');
  document.getElementById('modal-contract-title').textContent = 'New Contract';
  document.getElementById('form-contract').reset();
  document.getElementById('contract-id').value = '';
  populateContractSelects();
  document.getElementById('modal-contract').classList.remove('hidden');
});

function populateContractSelects(selectedDealId, selectedBuyerId) {
  const ds = document.getElementById('contract-deal');
  ds.innerHTML = dealsCache.map(d => `<option value="${d.id}" ${d.id === selectedDealId ? 'selected' : ''}>${d.address}, ${d.city}</option>`).join('');
  const bs = document.getElementById('contract-buyer');
  bs.innerHTML = buyersCache.map(b => `<option value="${b.id}" ${b.id === selectedBuyerId ? 'selected' : ''}>${b.name}</option>`).join('');
}

document.getElementById('cancel-contract').addEventListener('click', () => {
  document.getElementById('modal-contract').classList.add('hidden');
});

document.getElementById('form-contract').addEventListener('submit', async e => {
  e.preventDefault();
  const id = document.getElementById('contract-id').value;
  const payload = {
    deal_id: document.getElementById('contract-deal').value,
    buyer_id: document.getElementById('contract-buyer').value,
    assignment_fee: parseFloat(document.getElementById('contract-fee').value) || null,
    purchase_price: parseFloat(document.getElementById('contract-purchase-price').value) || null,
    closing_date: document.getElementById('contract-closing-date').value || null,
    notes: document.getElementById('contract-notes').value || null,
  };
  if (id) {
    const statusVal = document.getElementById('contract-status').value;
    await api('PATCH', `/api/contracts/${id}`, { ...payload, status: statusVal });
  } else {
    await api('POST', '/api/contracts', payload);
  }
  document.getElementById('modal-contract').classList.add('hidden');
  loadContracts();
});

function editContract(id) {
  const c = contractsCache.find(x => x.id === id);
  if (!c) return;
  document.getElementById('modal-contract-title').textContent = 'Edit Contract';
  document.getElementById('contract-id').value = c.id;
  populateContractSelects(c.deal_id, c.buyer_id);
  document.getElementById('contract-fee').value = c.assignment_fee || '';
  document.getElementById('contract-purchase-price').value = c.purchase_price || '';
  document.getElementById('contract-closing-date').value = c.closing_date || '';
  document.getElementById('contract-status').value = c.status;
  document.getElementById('contract-notes').value = c.notes || '';
  document.getElementById('modal-contract').classList.remove('hidden');
}

async function deleteContract(id) {
  if (!confirm('Delete this contract?')) return;
  await api('DELETE', `/api/contracts/${id}`);
  loadContracts();
}

// ─── UPLOAD ────────────────────────────────────────────────────────────────────
document.getElementById('cancel-upload').addEventListener('click', () => {
  document.getElementById('modal-upload').classList.add('hidden');
});

function openUpload(contractId) {
  document.getElementById('upload-contract-id').value = contractId;
  document.getElementById('form-upload').reset();
  document.getElementById('upload-contract-id').value = contractId;
  document.getElementById('modal-upload').classList.remove('hidden');
}

document.getElementById('form-upload').addEventListener('submit', async e => {
  e.preventDefault();
  const contractId = document.getElementById('upload-contract-id').value;
  const file = document.getElementById('upload-file').files[0];
  if (!file) return;
  const fd = new FormData();
  fd.append('file', file);
  const res = await fetch(`/api/contracts/${contractId}/document`, { method: 'POST', body: fd });
  if (!res.ok) { alert('Upload failed'); return; }
  document.getElementById('modal-upload').classList.add('hidden');
  loadContracts();
});

// ─── E-SIGN ────────────────────────────────────────────────────────────────────
document.getElementById('cancel-esign').addEventListener('click', () => {
  document.getElementById('modal-esign').classList.add('hidden');
});

async function openEsign(contractId) {
  const c = contractsCache.find(x => x.id === contractId);
  if (!c) return;
  const content = document.getElementById('esign-content');

  let html = '';
  if (!c.esign_requested_at) {
    html = `<p>No e-sign request sent yet.</p>
      <button class="btn-primary" id="btn-request-esign" style="margin-top:0.75rem">Request Signatures</button>`;
    content.innerHTML = html;
    document.getElementById('btn-request-esign').addEventListener('click', async () => {
      const updated = await api('POST', `/api/contracts/${contractId}/request-esign`);
      contractsCache = contractsCache.map(x => x.id === contractId ? updated : x);
      openEsign(contractId);
    });
  } else {
    html = `<div class="esign-row"><strong>Seller token:</strong> <div class="token-box">${c.seller_sign_token || '(hidden)'}</div></div>
      <div class="esign-row"><strong>Buyer token:</strong> <div class="token-box">${c.buyer_sign_token || '(hidden)'}</div></div>
      <div class="esign-row">Seller: ${c.seller_signed_at ? '✅ Signed' : '⏳ Pending'}</div>
      <div class="esign-row">Buyer: ${c.buyer_signed_at ? '✅ Signed' : '⏳ Pending'}</div>`;

    if (!c.seller_signed_at || !c.buyer_signed_at) {
      html += `<div class="sign-form">
        <strong>Submit signature:</strong>
        <input id="sign-token" placeholder="Paste token here" />
        <select id="sign-who"><option value="seller">Seller</option><option value="buyer">Buyer</option></select>
        <button class="btn-primary" id="btn-sign">Sign</button>
      </div>`;
    }
    content.innerHTML = html;

    const btnSign = document.getElementById('btn-sign');
    if (btnSign) {
      btnSign.addEventListener('click', async () => {
        const token = document.getElementById('sign-token').value.trim();
        const signer = document.getElementById('sign-who').value;
        try {
          const updated = await api('POST', `/api/contracts/${contractId}/sign`, { token, signer });
          contractsCache = contractsCache.map(x => x.id === contractId ? updated : x);
          openEsign(contractId);
          loadContracts();
        } catch (err) {
          alert(err.message);
        }
      });
    }
  }
  document.getElementById('modal-esign').classList.remove('hidden');
}

// ─── Init ──────────────────────────────────────────────────────────────────────
loadDeals();
