function updateContainerByTimer(containerId) {
  const containerRow = document.querySelector(`tr[data-id="${containerId}"]`);
  if (containerRow) {
    const arrivalCol = containerRow.querySelector('.route-col');
    if (arrivalCol && arrivalCol.textContent.trim() === 'Arrival') {
      console.log(`Container ${containerId} already arrived, skipping timer update`);
      return Promise.resolve({ success: true, skipped: true });
    }
  }

  return fetch(`/refresh/${containerId}`, { 
    method: 'POST',
    headers: {
      'Content-Type': 'application/json'
    }
  })
  .then(response => response.json())
  .then(data => {
    console.log(`Timer update for container ${containerId}:`, data);
    return data;
  })
  .catch(error => {
    console.error(`Timer update failed for container ${containerId}:`, error);
    return { success: false, error: error.message };
  });
}

function handleTimerClick(event, containerId) {
  event.stopPropagation();
  
  const timerElement = event.currentTarget;
  const originalText = timerElement.textContent;
  timerElement.textContent = 'Loading...';
  timerElement.disabled = true;
  
  updateContainerByTimer(containerId)
    .then(result => {
      if (result.success) {
        timerElement.textContent = 'OK';
        setTimeout(() => location.reload(), 1000);
      } else {
        timerElement.textContent = 'Error';
        setTimeout(() => {
          timerElement.textContent = originalText;
          timerElement.disabled = false;
        }, 2000);
      }
    });
}

function checkAllTimers() {
  const now = new Date();
  const currentHours = now.getHours();
  const currentMinutes = now.getMinutes();
  
  const rows = document.querySelectorAll('tr.main-row');
  
  rows.forEach(row => {
    const containerId = row.getAttribute('data-id');
    const timerElement = row.querySelector('.timer-col button');
    
    if (!timerElement || !containerId) return;
    
    const timerText = timerElement.textContent.trim();
    if (!timerText || timerText === 'Set') return;
    
    const [timerHours, timerMinutes] = timerText.split(':').map(Number);
    
    if (currentHours === timerHours && currentMinutes === timerMinutes) {
      console.log(`Timer triggered for container ${containerId} at ${timerHours}:${timerMinutes}`);
      
      updateContainerByTimer(containerId)
        .then(result => {
          if (result.success) {
            timerElement.textContent = 'OK';
            if (!result.skipped) {
              setTimeout(() => location.reload(), 1000);
            }
          }
        });
    }
  });
}

setInterval(checkAllTimers, 60000);

document.addEventListener('DOMContentLoaded', checkAllTimers); 