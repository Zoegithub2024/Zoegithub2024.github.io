const root = document.documentElement;
const toggle = document.getElementById('language');
const englishTitle = document.title;

function showLanguage(chinese) {
  root.lang = chinese ? 'zh-Hans' : 'en';
  root.dataset.language = root.lang;
  document.title = chinese ? root.dataset.titleZh : englishTitle;
  toggle.lang = chinese ? 'en' : 'zh-Hans';
  toggle.textContent = chinese ? 'English' : '中文';

  for (const link of document.querySelectorAll('a[href]')) {
    const target = new URL(link.getAttribute('href'), location.href);
    if (target.protocol !== location.protocol || target.host !== location.host ||
        !target.pathname.endsWith('.html')) continue;
    if (chinese) target.searchParams.set('lang', 'zh');
    else target.searchParams.delete('lang');
    link.href = target.href;
  }
}

toggle.hidden = false;
showLanguage(new URL(location.href).searchParams.get('lang') === 'zh');
toggle.addEventListener('click', () => {
  const chinese = root.lang === 'en';
  const here = new URL(location.href);
  if (chinese) here.searchParams.set('lang', 'zh');
  else here.searchParams.delete('lang');
  history.replaceState(null, '', here);
  showLanguage(chinese);
});
