function currentStudentId() {
  return parseInt(document.getElementById('student-id').value, 10) || 1;
}

function renderAttempts(attempts) {
  const body = document.getElementById('attempts-body');
  if (!attempts.length) {
    body.innerHTML = '<tr><td colspan="4">No attempts logged yet.</td></tr>';
    return;
  }
  body.innerHTML = attempts
    .map((a) => `
      <tr>
        <td>${a.attempt_date}</td>
        <td>${a.test_name}</td>
        <td>${a.score}</td>
        <td>${a.notes || ''}</td>
      </tr>`)
    .join('');
}

async function loadAttempts() {
  try {
    const attempts = await UniPathAPI.getAptitudeAttempts(currentStudentId());
    renderAttempts(attempts);
  } catch (err) {
    document.getElementById('attempts-body').innerHTML = `<tr><td colspan="4">Could not load attempts: ${err.message}</td></tr>`;
  }
}

document.getElementById('log-btn').addEventListener('click', async () => {
  const payload = {
    student_id: currentStudentId(),
    test_name: document.getElementById('test-name').value.trim(),
    attempt_date: document.getElementById('attempt-date').value,
    score: parseFloat(document.getElementById('score').value),
    notes: document.getElementById('notes').value.trim(),
  };

  if (!payload.test_name || !payload.attempt_date || Number.isNaN(payload.score)) {
    alert('Please fill in test name, date, and score.');
    return;
  }

  try {
    await UniPathAPI.createAptitudeAttempt(payload);
    document.getElementById('test-name').value = '';
    document.getElementById('score').value = '';
    document.getElementById('notes').value = '';
    loadAttempts();
  } catch (err) {
    alert(`Could not log attempt: ${err.message}`);
  }
});

document.getElementById('student-id').addEventListener('change', loadAttempts);

loadAttempts();
