// Copy-link buttons and the site share menu. Email and LinkedIn are plain links and need no script.
async function copyText(text, button) {
  try {
    await navigator.clipboard.writeText(text);
    return true;
  } catch {
    const box = document.createElement('textarea');
    box.value = text;
    box.readOnly = true;
    box.style.cssText = 'position:fixed;top:0;opacity:0';
    document.body.append(box);
    box.select();
    let done = false;
    try { done = document.execCommand('copy'); } catch { /* fall through */ }
    box.remove();
    button.focus();
    return done;
  }
}

for (const button of document.querySelectorAll('.share-copy')) {
  const status = button.parentElement.querySelector('.share-status');
  let timer;
  button.hidden = false;
  button.addEventListener('click', async () => {
    const chinese = document.documentElement.lang !== 'en';
    const url = chinese ? button.dataset.urlZh : button.dataset.urlEn;
    const done = await copyText(url, button);
    clearTimeout(timer);
    status.lang = chinese ? 'zh-Hans' : 'en';
    // If the browser blocks copying, show the address so it can be copied by hand.
    status.textContent = done ? (chinese ? '已复制' : 'Copied') : url;
    if (done) timer = setTimeout(() => { status.textContent = ''; }, 3000);
  });
}

// Close the site share menu with Escape or a click elsewhere.
const siteShare = document.querySelector('.site-share');
if (siteShare) {
  document.addEventListener('click', (event) => {
    if (!siteShare.contains(event.target)) siteShare.open = false;
  });
  siteShare.addEventListener('keydown', (event) => {
    if (event.key === 'Escape' && siteShare.open) {
      siteShare.open = false;
      siteShare.querySelector('summary').focus();
    }
  });
}
