(function(){
  var overlay = document.getElementById('rayzrsMarqueeNotice');
  if (!overlay) return;
  function close(){
    overlay.classList.remove('is-open');
    overlay.setAttribute('aria-hidden','true');
    try { sessionStorage.setItem('rayzrs_marquee_notice_seen','1'); } catch(e) {}
  }
  overlay.querySelectorAll('[data-close-marquee]').forEach(function(button){button.addEventListener('click',close);});
  overlay.addEventListener('click',function(event){if(event.target===overlay)close();});
  document.addEventListener('keydown',function(event){if(event.key==='Escape'&&overlay.classList.contains('is-open'))close();});
  var seen=false;
  try{seen=sessionStorage.getItem('rayzrs_marquee_notice_seen')==='1';}catch(e){}
  if(!seen){window.setTimeout(function(){overlay.classList.add('is-open');overlay.setAttribute('aria-hidden','false');},1100);}
})();