// A button in each example that copies what is typed there, without the prompt and the answers.
const icon = path => `<svg viewBox="0 0 16 16" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.5"
  stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${path}</svg>`;
const COPY = icon('<rect x="5.5" y="5.5" width="8" height="8" rx="1.5"/><path d="M10.5 3.5v-.5a.5.5 0 0 0-.5-.5H3a.5.5 0 0 0-.5.5v7a.5.5 0 0 0 .5.5h.5"/>');
const DONE = icon('<path d="M3 8.5l3.5 3.5L13 4.5"/>');

for (const box of document.querySelectorAll('pre:not(.logo, .plain)')) {
  const typed = [...box.querySelectorAll('b')].map(b => b.textContent).join('\n');
  const button = document.createElement('button');
  let timer;
  const show = done => {
    button.innerHTML = done ? DONE : COPY;
    button.classList.toggle('done', done);
    button.setAttribute('aria-label', done ? 'Copied' : 'Copy');
  };
  button.type = 'button';
  show(false);
  button.addEventListener('click', async () => {
    await navigator.clipboard.writeText(typed);
    show(true);
    clearTimeout(timer);
    timer = setTimeout(show, 1500, false);
  });
  box.append(button);
}
