/* advanced_quiz.js — Quizzy full-screen quiz engine */
document.addEventListener('DOMContentLoaded', () => {
  if (!questionsData || questionsData.length === 0) return;

  /* ── State ───────────────────────────────────────── */
  let currentIndex = 0;
  let isSubmitting = false;
  let timerInterval = null;
  let timeLeft = TIMER_SECS;

  const answers  = {};                  // { q_id: 'A' }
  const qStatus  = {};                  // 'unvisited'|'visited'|'answered'|'review'

  questionsData.forEach((q, i) => {
    qStatus[q.id] = i === 0 ? 'visited' : 'unvisited';
  });

  /* ── DOM refs ────────────────────────────────────── */
  const qTitle     = document.getElementById('question-title');
  const qCounter   = document.getElementById('q-counter');
  const qText      = document.getElementById('question-text');
  const optGroup   = document.getElementById('options-group');
  const navGrid    = document.getElementById('navigator-grid');
  const progressB  = document.getElementById('progress-bar');
  const progressL  = document.getElementById('progress-label');
  const timerEl    = document.getElementById('timer');
  const btnPrev    = document.getElementById('btn-prev');
  const btnNext    = document.getElementById('btn-next');
  const btnReview  = document.getElementById('btn-review');
  const btnClear   = document.getElementById('btn-clear');
  const btnSubmit  = document.getElementById('btn-submit');
  const btnExit    = document.getElementById('btn-exit');

  /* ── Modal ───────────────────────────────────────── */
  function showModal(title, body, onConfirm, confirmLabel = 'Confirm') {
    document.getElementById('quiz-modal')?.remove();
    const overlay = document.createElement('div');
    overlay.id = 'quiz-modal';
    overlay.className = 'q-modal-overlay';
    overlay.innerHTML = `
      <div class="q-modal">
        <h3>${title}</h3>
        <p>${body}</p>
        <div class="q-modal-btns">
          <button id="mc" class="btn btn-ghost" style="font-size:.82rem;">Cancel</button>
          <button id="mk" class="btn btn-primary" style="font-size:.82rem;">${confirmLabel}</button>
        </div>
      </div>`;
    document.body.appendChild(overlay);
    overlay.querySelector('#mc').onclick = () => overlay.remove();
    overlay.querySelector('#mk').onclick = () => { overlay.remove(); onConfirm(); };
    overlay.addEventListener('click', e => { if (e.target === overlay) overlay.remove(); });
  }

  /* ── Navigator sidebar ───────────────────────────── */
  function renderNav() {
    navGrid.innerHTML = '';
    const answered = Object.keys(answers).length;
    progressB.style.width = `${(answered / questionsData.length) * 100}%`;
    progressL.textContent = `${answered} / ${questionsData.length}`;

    questionsData.forEach((q, i) => {
      const btn = document.createElement('button');
      btn.className = 'nav-btn';
      btn.textContent = i + 1;
      const st = qStatus[q.id];
      btn.classList.add(
        st === 'answered' ? 'nav-answered' :
        st === 'review'   ? 'nav-review'   :
        st === 'visited'  ? 'nav-visited'  : 'nav-unvisited'
      );
      if (i === currentIndex) btn.classList.add('current');
      btn.addEventListener('click', () => goTo(i));
      navGrid.appendChild(btn);
    });
  }

  /* ── Question renderer ───────────────────────────── */
  function renderQ() {
    const q = questionsData[currentIndex];
    qTitle.textContent   = `Question ${currentIndex + 1}`;
    qCounter.textContent = `${currentIndex + 1} of ${questionsData.length}`;
    qText.textContent    = q.text;

    optGroup.innerHTML = '';
    ['A','B','C','D'].forEach(key => {
      const label = document.createElement('label');
      label.className = 'option-label';
      const radio = document.createElement('input');
      radio.type  = 'radio';
      radio.name  = `q_${q.id}`;
      radio.value = key;
      if (answers[q.id] === key) radio.checked = true;
      radio.addEventListener('change', () => {
        answers[q.id] = key;
        if (qStatus[q.id] !== 'review') qStatus[q.id] = 'answered';
        renderNav();
      });
      const keyBadge = document.createElement('span');
      keyBadge.className = 'option-key';
      keyBadge.textContent = key;
      label.appendChild(radio);
      label.appendChild(keyBadge);
      label.appendChild(document.createTextNode(q.options[key]));
      optGroup.appendChild(label);
    });

    btnPrev.disabled        = currentIndex === 0;
    btnNext.textContent     = currentIndex === questionsData.length - 1 ? 'Finish →' : 'Next →';
    btnReview.textContent   = qStatus[q.id] === 'review' ? '🔖 Unmark' : '🔖 Review';
    renderNav();
  }

  function goTo(i) {
    const cur = questionsData[currentIndex];
    if (qStatus[cur.id] === 'unvisited') qStatus[cur.id] = 'visited';
    currentIndex = i;
    const nxt = questionsData[currentIndex];
    if (qStatus[nxt.id] === 'unvisited') qStatus[nxt.id] = 'visited';
    renderQ();
  }

  /* ── Buttons ─────────────────────────────────────── */
  btnPrev.addEventListener('click', () => { if (currentIndex > 0) goTo(currentIndex - 1); });

  btnNext.addEventListener('click', () => {
    if (currentIndex < questionsData.length - 1) {
      goTo(currentIndex + 1);
    } else {
      const a = Object.keys(answers).length;
      showModal('Finish Quiz?',
        `Answered <strong>${a}</strong> of <strong>${questionsData.length}</strong>. Submit now?`,
        submitQuiz, 'Submit ✓');
    }
  });

  btnReview.addEventListener('click', () => {
    const id = questionsData[currentIndex].id;
    qStatus[id] = qStatus[id] === 'review'
      ? (answers[id] ? 'answered' : 'visited')
      : 'review';
    renderQ();
  });

  btnClear.addEventListener('click', () => {
    const id = questionsData[currentIndex].id;
    delete answers[id];
    qStatus[id] = 'visited';
    renderQ();
  });

  btnSubmit.addEventListener('click', () => {
    if (isSubmitting) return;
    const a = Object.keys(answers).length;
    showModal('Submit Quiz?',
      `Answered <strong>${a}</strong> of <strong>${questionsData.length}</strong>. Are you sure?`,
      submitQuiz, 'Submit ✓');
  });

  btnExit.addEventListener('click', () => {
    showModal('Exit Quiz?',
      'Progress will not be saved.',
      () => { window.location.href = exitUrl; }, 'Exit');
  });

  /* ── Timer ───────────────────────────────────────── */
  function updateTimer() {
    const m = Math.floor(timeLeft / 60);
    const s = timeLeft % 60;
    timerEl.textContent = `${String(m).padStart(2,'0')}:${String(s).padStart(2,'0')}`;
    if (timeLeft <= 0) {
      clearInterval(timerInterval);
      timerEl.classList.add('danger');
      showModal("⏱ Time's Up!", 'Quiz will be submitted now.', submitQuiz, 'OK');
    } else if (timeLeft <= 60) {
      timerEl.classList.add('danger');
    }
    timeLeft--;
  }
  updateTimer();
  timerInterval = setInterval(updateTimer, 1000);

  /* ── Submission ──────────────────────────────────── */
  function submitQuiz() {
    if (isSubmitting) return;
    isSubmitting = true;
    clearInterval(timerInterval);

    btnSubmit.disabled = true;
    btnSubmit.textContent = 'Submitting…';

    // Loading overlay
    const ov = document.createElement('div');
    ov.className = 'q-modal-overlay';
    ov.innerHTML = `<div style="display:flex;flex-direction:column;align-items:center;gap:1rem;">
      <div class="spinner"></div>
      <div style="color:#fff;font-size:.9rem;">Submitting your quiz…</div>
    </div>`;
    document.body.appendChild(ov);

    fetch('/submit_quiz', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ answers, question_ids: questionsData.map(q => q.id) })
    })
    .then(r => { if (!r.ok) throw new Error(`HTTP ${r.status}`); return r.json(); })
    .then(data => {
      if (data.redirect) window.location.href = data.redirect;
      else throw new Error('No redirect received.');
    })
    .catch(err => {
      ov.remove();
      isSubmitting = false;
      btnSubmit.disabled = false;
      btnSubmit.textContent = 'Submit ✓';
      showModal('Error', `Submission failed: ${err.message}. Please try again.`, () => {}, 'OK');
    });
  }

  /* ── Init ────────────────────────────────────────── */
  renderQ();
});
