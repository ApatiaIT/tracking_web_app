function renderTimeline(data, containerId, containerElement) {
  const card = document.createElement('div');
  card.className = 'container-card';

  const logoSrc = (data.company || '').toLowerCase().includes('hapag') 
    ? '/static/img/shipping-lines/hapag-lloyd.png' 
    : '/static/img/shipping-lines/maersk.png';

  const headerHTML = `
    <div class="card-header">
      <div class="container-title">Container Information</div>
      <div class="container-number">
        <span>${data.container_number || containerId}</span>
        <img src="${logoSrc}" alt="${data.company}" class="shipping-logo">
      </div>
    </div>
  `;

  const info = data['Container Information'] || {};
  const detailsHTML = `
    <div class="details-grid">
      <div class="property">Description</div><div class="value">${info['Description'] || '—'}</div>
      <div class="property">Dimension</div><div class="value">${info['Dimension'] || '—'}</div>
      <div class="property">Max. Payload</div><div class="value">${info['Max. Payload (kg)'] || '—'}</div>
      <div class="property">Tare</div><div class="value">${info['Tare (kg)'] || '—'}</div>
      <div class="property">Type</div><div class="value">${info['Type'] || '—'}</div>
    </div>
  `;

  const lastMovementHTML = `
    <div class="last-movement">
      <div class="last-movement-title">Last Movement</div>
      <div class="last-movement-value">${data['Last Movement'] || '—'}</div>
    </div>
  `;

  const timeline = document.createElement('div');
  timeline.className = 'timeline-container';

  const citiesMap = {};
  (data['Movements'] || []).forEach(move => {
    const city = move['Place of Activity'] || 'Unknown';
    if (!citiesMap[city]) citiesMap[city] = [];
    citiesMap[city].push(move);
  });

  const cities = Object.keys(citiesMap);
  cities.forEach((city, i) => {
    const flagCode = getCountryCode(city);
    const block = document.createElement('div');
    block.className = 'city-block';
    block.innerHTML = `
      <h4>${city} ${flagCode ? '<img class="flag" src="/static/img/flags/' + flagCode + '.png" />' : ''}</h4>
      ${citiesMap[city].map(step => '<div class="step">🕒 ' + step.Date + ' — ' + step.Status + '</div>').join('')}
    `;
    timeline.appendChild(block);
    if (i < cities.length - 1) {
      const arrow = document.createElement('div');
      arrow.className = 'timeline-arrow';
      arrow.textContent = '→';
      timeline.appendChild(arrow);
    }
  });

  card.innerHTML = headerHTML + detailsHTML + lastMovementHTML;
  card.appendChild(timeline);
  containerElement.appendChild(card);
}
