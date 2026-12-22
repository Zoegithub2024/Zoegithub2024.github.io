// Copy-link button on blog posts. Email and LinkedIn are plain links and need no script.
const copyButton = document.querySelector('.share-copy');
const copyStatus = document.querySelector('.share-status');
let copyTimer;

async function copyText(text) {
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
    copyButton.focus();
    return done;
  }
}

copyButton.hidden = false;
copyButton.addEventListener('click', async () => {
  const chinese = document.documentElement.lang !== 'en';
  const url = chinese ? copyButton.dataset.urlZh : copyButton.dataset.urlEn;
  const done = await copyText(url);
  clearTimeout(copyTimer);
  copyStatus.lang = chinese ? 'zh-Hans' : 'en';
  // If the browser blocks copying, show the address so it can be copied by hand.
  copyStatus.textContent = done ? (chinese ? '已复制' : 'Copied') : url;
  if (done) copyTimer = setTimeout(() => { copyStatus.textContent = ''; }, 3000);
});
