function getCompanyLogo(company) {
  if (!company) return null;
  
  company = company.toLowerCase();
  
  if (company.includes('hapag')) {
    return '/static/img/companies/hapag-lloyd.svg';
  } else if (company.includes('maersk')) {
    return '/static/img/companies/maersk.png';
  } else if (company.includes('oocl')) {
    return '/static/img/companies/oocl.svg';
  }
  
  return null;
}

function displayCompanyLogo(element, company) {
  const logoPath = getCompanyLogo(company);
  
  if (logoPath) {
    const img = document.createElement('img');
    img.src = logoPath;
    img.alt = company;
    img.className = 'company-logo';
    img.style.maxHeight = '24px';
    img.style.maxWidth = '60px';
    img.style.marginRight = '5px';
    element.appendChild(img);
  } else {
    element.textContent = company || '';
  }
}

document.addEventListener('DOMContentLoaded', function() {
  document.querySelectorAll('.company-cell').forEach(cell => {
    const company = cell.getAttribute('data-company') || cell.textContent;
    cell.innerHTML = '';
    displayCompanyLogo(cell, company);
  });
}); 