function showJsonData(id) {
  fetch(`/view_json/${id}`)
    .then(res => res.json())
    .then(data => {
      const formattedData = JSON.stringify(data, null, 2);
      document.getElementById("json-content").textContent = formattedData;
      document.getElementById("json-modal").style.display = "block";
    })
    .catch(err => {
      alert('Error: ' + err);
    });
}

function closeModal() {
  document.getElementById("json-modal").style.display = "none";
}
