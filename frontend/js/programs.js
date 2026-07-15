function renderPrograms(programs) {
  const grid = document.getElementById('programs-grid');
  if (!programs.length) {
    grid.innerHTML = '<p>No programs found for this stream.</p>';
    return;
  }
  grid.innerHTML = programs
    .map((p) => {
      const streams = JSON.parse(p.eligible_streams);
      return `
        <div class="feature-card">
          <i class="fa-solid fa-building-columns"></i>
          <h3>${p.program_name}</h3>
          <p><strong>${p.university}</strong></p>
          <p>${p.faculty || ''}</p>
          <p style="margin-top:8px; color: var(--text-muted); font-size: 0.82rem;">
            Eligible streams: ${streams.join(', ')}
          </p>
        </div>`;
    })
    .join('');
}

async function loadPrograms(stream) {
  try {
    const programs = await UniPathAPI.getPrograms(stream);
    renderPrograms(programs);
  } catch (err) {
    document.getElementById('programs-grid').innerHTML = `<p>Could not load programs: ${err.message}</p>`;
  }
}

async function init() {
  const streamFilter = document.getElementById('stream-filter');
  try {
    const streams = await UniPathAPI.getStreams();
    streamFilter.innerHTML += streams.map((s) => `<option value="${s}">${s}</option>`).join('');
  } catch (err) {
    console.error('Failed to load streams:', err);
  }
  streamFilter.addEventListener('change', () => loadPrograms(streamFilter.value));
  loadPrograms('');
}

init();
