# Genera pwa/index.html a partir de app-interfaz/index.html añadiendo manifest, iconos y service worker.
import os,sys
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
s=open(os.path.join(R,'app-interfaz','index.html'),encoding='utf-8').read()
head='<meta name="theme-color" content="#1f2226">'
assert head in s
s=s.replace(head,head+'\n<link rel="manifest" href="manifest.webmanifest">\n<link rel="icon" href="icons/icon-192.png">\n<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">\n<meta name="apple-mobile-web-app-capable" content="yes">\n<meta name="mobile-web-app-capable" content="yes">\n<meta name="apple-mobile-web-app-title" content="Tests máster">\n<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">',1)
i=s.rfind('</body>')
s=s[:i]+"<script>if('serviceWorker' in navigator&&location.protocol==='https:'){var had=!!navigator.serviceWorker.controller,re=false;navigator.serviceWorker.addEventListener('controllerchange',function(){if(had&&!re){re=true;location.reload()}});addEventListener('load',function(){navigator.serviceWorker.register('sw.js',{updateViaCache:'none'}).then(function(r){document.addEventListener('visibilitychange',function(){if(!document.hidden)r.update().catch(function(){})})}).catch(function(){});});}</script>\n"+s[i:]
open(os.path.join(R,'pwa','index.html'),'w',encoding='utf-8').write(s); print('pwa/index.html',len(s))
