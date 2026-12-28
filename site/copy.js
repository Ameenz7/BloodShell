// A button in each example that copies what is typed there, without the prompt and the answers.
// The icons are from Bootstrap Icons 1.11.3 (MIT), as is the one of GitHub in the pages: https://icons.getbootstrap.com
const icon = path => `<svg viewBox="0 0 16 16" width="16" height="16" fill="currentColor" aria-hidden="true">${path}</svg>`;
const COPY = icon('<path fill-rule="evenodd" d="M4 2a2 2 0 0 1 2-2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2zm2-1a1 1 0 0 0-1 1v8a1 1 0 0 0 1 1h8a1 1 0 0 0 1-1V2a1 1 0 0 0-1-1zM2 5a1 1 0 0 0-1 1v8a1 1 0 0 0 1 1h8a1 1 0 0 0 1-1v-1h1v1a2 2 0 0 1-2 2H2a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h1v1z"/>');
const DONE = icon('<path d="M13.854 3.646a.5.5 0 0 1 0 .708l-7 7a.5.5 0 0 1-.708 0l-3.5-3.5a.5.5 0 1 1 .708-.708L6.5 10.293l6.646-6.647a.5.5 0 0 1 .708 0"/>');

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
