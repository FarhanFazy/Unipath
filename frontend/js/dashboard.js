async function loadDashboard() {
  const studentId = parseInt(document.getElementById('student-id').value, 10) || 1;
  const countEl = document.getElementById('attempts-count');
  const recentBody = document.getElementById('recent-attempts');

  try {
    const attempts = await UniPathAPI.getAptitudeAttempts(studentId);
    countEl.textContent = `${attempts.length} attempt${attempts.length === 1 ? '' : 's'} logged so far.`;

    if (!attempts.length) {
      recentBody.innerHTML = '<tr><td colspan="3">No attempts yet.</td></tr>';
      return;
    }

    recentBody.innerHTML = attempts
      .slice(0, 5)
      .map((a) => `<tr><td>${a.attempt_date}</td><td>${a.test_name}</td><td>${a.score}</td></tr>`)
      .join('');
  } catch (err) {
    countEl.textContent = `Could not load data: ${err.message}`;
    recentBody.innerHTML = `<tr><td colspan="3">Could not load: ${err.message}</td></tr>`;
  }
}

document.getElementById('student-id').addEventListener('change', loadDashboard);
loadDashboard();
