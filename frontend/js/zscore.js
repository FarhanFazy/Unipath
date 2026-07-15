async function populateSelects() {
  const streamSelect = document.getElementById('stream');
  const districtSelect = document.getElementById('district');

  try {
    const [streams, districts] = await Promise.all([
      UniPathAPI.getStreams(),
      UniPathAPI.getDistricts(),
    ]);
    streamSelect.innerHTML = streams.map((s) => `<option value="${s}">${s}</option>`).join('');
    districtSelect.innerHTML = districts.map((d) => `<option value="${d}">${d}</option>`).join('');
  } catch (err) {
    console.error('Failed to load reference data:', err);
    streamSelect.innerHTML = '<option>Backend unavailable</option>';
    districtSelect.innerHTML = '<option>Backend unavailable</option>';
  }
}

function readMarks() {
  const marks = {};
  for (let i = 1; i <= 3; i++) {
    const name = document.getElementById(`subject${i}-name`).value.trim();
    const mark = parseFloat(document.getElementById(`subject${i}-mark`).value);
    if (name && !Number.isNaN(mark)) marks[name] = mark;
  }
  return marks;
}

function renderResults(data) {
  const card = document.getElementById('results-card');
  const summary = document.getElementById('zscore-summary');
  const body = document.getElementById('results-body');

  card.style.display = 'block';
  summary.innerHTML = `Estimated Z-score for <strong>${data.stream}</strong> in
    <strong>${data.district}</strong>: <strong>${data.estimated_zscore}</strong>
    <span class="disclaimer">(${data.disclaimer})</span>`;

  if (!data.programs.length) {
    body.innerHTML = `<tr><td colspan="5">No matching programs found for this stream/district combination in the sample dataset.</td></tr>`;
    return;
  }

  body.innerHTML = data.programs
    .map((p) => `
      <tr>
        <td>${p.university}</td>
        <td>${p.program_name}</td>
        <td>${p.quota_type.replace('_', ' ')}</td>
        <td>${p.zscore_cutoff}</td>
        <td>${p.meets_cutoff
          ? '<span class="badge badge-eligible">Likely eligible</span>'
          : '<span class="badge badge-not-eligible">Below cut-off</span>'}</td>
      </tr>`)
    .join('');
}

document.getElementById('predict-btn').addEventListener('click', async () => {
  const stream = document.getElementById('stream').value;
  const district = document.getElementById('district').value;
  const subject_marks = readMarks();

  if (Object.keys(subject_marks).length < 3) {
    alert('Please fill in all three subjects with valid marks (0-100).');
    return;
  }

  try {
    const data = await UniPathAPI.predictZScore({ subject_marks, stream, district });
    renderResults(data);
  } catch (err) {
    alert(`Could not get a prediction: ${err.message}`);
  }
});

populateSelects();
