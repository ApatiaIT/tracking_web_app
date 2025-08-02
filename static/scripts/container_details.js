function renderFullCard(data, containerId, containerElement) {
  const containerCard = document.createElement('div');
  containerCard.className = 'container-card';

  const company = (data.company || '').toLowerCase();
  const logoUrl = company.includes('maersk') ? '/static/img/shipping-lines/maersk.png'
                  : company.includes('hapag') ? '/static/img/shipping-lines/hapag-lloyd.png'
                  : '';

  const movements = data.Movements || [];

  const grouped = {};
  for (const move of movements) {
    const city = move['Place of Activity'] || 'Unknown';
    if (!grouped[city]) grouped[city] = [];
    grouped[city].push(move);
  }

  const cities = Object.keys(grouped);

  const timelineBlocks = cities.map((city, idx) => {
    const flagCode = getCountryCode(city);
    const flagHTML = flagCode ? `<img class="flag" src="/static/img/flags/${flagCode}.png">` : '';
    const steps = grouped[city].map(step => `<div class="step">🕒 ${step.Date} — ${step.Status}</div>`).join('');
    return `
      <div class="city-block">
        <h4>${city} ${flagHTML}</h4>
        ${steps}
      </div>
      ${idx < cities.length - 1 ? `<div class="timeline-arrow">→</div>` : ''}
    `;
  }).join('');

  containerCard.innerHTML = `
    <div class="card-header">
      <div class="container-title">Container Information</div>
      <div class="container-number">
        <span>${data.container_number || containerId}</span>
        ${logoUrl ? `<img src="${logoUrl}" alt="Company" class="shipping-logo">` : ''}
      </div>
    </div>

    <div class="details-grid">
      <div class="property">Description</div><div class="value">${data["Container Information"]?.Description || '—'}</div>
      <div class="property">Dimension</div><div class="value">${data["Container Information"]?.Dimension || '—'}</div>
      <div class="property">Max. Payload</div><div class="value">${data["Container Information"]?.["Max. Payload (kg)"] || '—'}</div>
      <div class="property">Tare</div><div class="value">${data["Container Information"]?.["Tare (kg)"] || '—'}</div>
      <div class="property">Type</div><div class="value">${data["Container Information"]?.Type || '—'}</div>
    </div>

    <div class="last-movement">
      <div class="last-movement-title">Last Movement</div>
      <div class="last-movement-value">${data["Last Movement"] || '—'}</div>
    </div>

    <div class="timeline-container">${timelineBlocks}</div>
  `;

  containerElement.appendChild(containerCard);
}

function getCountryCode(cityName) {
  const mapping = {
    'NEW YORK': 'us',
    'HAMBURG': 'de',
    'KLAIPEDA': 'lt',
    'SINGAPORE': 'sg',
    'LOS ANGELES': 'us',
    'NINGBO': 'cn',
    'POTI': 'ge',
    'ISTANBUL': 'tr',
  };
  return mapping[cityName.toUpperCase()] || '';
}
