  const revealEls = document.querySelectorAll('.reveal');
  const io = new IntersectionObserver((entries)=>{
    entries.forEach(e=>{ if(e.isIntersecting){ e.target.classList.add('in'); io.unobserve(e.target);} });
  }, {threshold:0.1});
  revealEls.forEach(el=>io.observe(el));

  // language toggle: this page is single-language (Arabic content lives at
  // genuinely separate /ar/ URLs so search engines can index it, instead of
  // an in-place JS swap), so the button just navigates to the matching page
  // in the other language.
  const langToggle = document.getElementById('langToggle');
  const isArPage = document.documentElement.lang === 'ar';
  const isFaqPage = /faq(\.html)?$/.test(location.pathname); // live URLs have no .html
  langToggle.addEventListener('click', ()=>{
    location.href = isArPage ? (isFaqPage ? '../faq.html' : '../') : (isFaqPage ? 'ar/faq.html' : 'ar/');
  });

// hero video pause/play control (same behaviour as main.js, which this page
// does not load). The icon swap is done in CSS from aria-pressed.
(function(){
  const video = document.getElementById('heroVideo');
  const btn = document.getElementById('heroVideoToggle');
  if(!video || !btn) return;
  function setState(playing){
    btn.setAttribute('aria-pressed', String(!playing));
    btn.setAttribute('aria-label', playing ? btn.dataset.pauseLabel : btn.dataset.playLabel);
  }
  btn.addEventListener('click', ()=>{
    if(video.paused){ video.play(); setState(true); }
    else { video.pause(); setState(false); }
  });
  if(window.matchMedia('(prefers-reduced-motion: reduce)').matches){
    video.pause();
    setState(false);
  }
})();
