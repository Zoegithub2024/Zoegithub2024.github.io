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

const menu = document.getElementById('menu');
const nav = document.getElementById('nav');
root.classList.add('has-menu');
menu.hidden = false;
menu.addEventListener('click', () => {
  menu.setAttribute('aria-expanded', String(nav.classList.toggle('open')));
});

// Old homepage section links now lead to their own pages.
const moved = {
  research: 'research/index.html', portfolio: 'research/index.html#portfolio',
  'masters-research': 'research/index.html#masters-research',
  'phd-confirmation': 'research/index.html#phd-confirmation',
  'waikato-presentation': 'research/index.html#waikato-presentation',
  teaching: 'teaching/index.html', philosophy: 'teaching/index.html#philosophy',
  experience: 'experience/index.html', cv: 'cv/index.html',
  contact: 'contact/index.html', blog: 'blog/index.html'
};
function redirectLegacySection() {
  const section = location.hash.slice(1);
  if (document.body.dataset.page === 'home' && Object.hasOwn(moved, section)) {
    const next = new URL(moved[section], location.href);
    if (root.lang !== 'en') next.searchParams.set('lang', 'zh');
    location.replace(next);
  }
}
redirectLegacySection();
window.addEventListener('hashchange', redirectLegacySection);
