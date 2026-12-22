import base64,pathlib
d=pathlib.Path(__file__).parent
s=(d/'src.html').read_text()
b=lambda p:base64.b64encode((d/'assets'/p).read_bytes()).decode()
CY="U+0301, U+0400-045F, U+0490-0491, U+04B0-04B1, U+2116"
LA="U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD"
F=[("Nunito","600 900","nunito_v32_XRXV3I6Li01BKofIMeaBXso.woff2",CY),("Nunito","600 900","nunito_v32_XRXV3I6Li01BKofINeaB.woff2",LA)]
css="\n".join(f"@font-face{{font-family:'{n}';font-weight:{w};font-display:block;src:url(data:font/woff2;base64,{b(f)}) format('woff2');unicode-range:{r}}}" for n,w,f,r in F)
import json
s=s.replace("/*GLYPHS*/",(d/"font"/"glyphs.json").read_text()).replace("/*FONTS*/",css).replace("ART_SRC","data:image/webp;base64,"+b("title_q.webp"))
(d/'index.html').write_text(s.replace("<!--PWA-->\n",""))
pw=d/'pwa';pw.mkdir(exist_ok=True)
(pw/'index.html').write_text(s.replace("<!--PWA-->",'<link rel="manifest" href="manifest.webmanifest"><meta name="theme-color" content="#8fd0f5"><link rel="icon" href="icon-192.png"><link rel="apple-touch-icon" href="icon-192.png">'))
import shutil,hashlib
for f in ['icon-192.png','icon-512.png']: shutil.copy(d/'assets'/f,pw/f)
(pw/'manifest.webmanifest').write_text('''{
  "name": "Сад цветов — пропись",
  "short_name": "Сад цветов",
  "description": "Игра-пропись: буквы, слова и предложения",
  "lang": "ru",
  "id": "/sad-cvetov/",
  "start_url": "./index.html",
  "scope": "./index.html",
  "display": "fullscreen",
  "orientation": "any",
  "background_color": "#a9dcf5",
  "theme_color": "#8fd0f5",
  "icons": [
    {"src": "icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
    {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
    {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}
  ]
}
''')
ver=hashlib.sha1((pw/'index.html').read_bytes()).hexdigest()[:8]
(pw/'sw.js').write_text('''// Сад цветов: всё хранится на устройстве, игра работает без интернета
const C="sad-cvetov-%s";
const FILES=["./","index.html","manifest.webmanifest","icon-192.png","icon-512.png"];
self.addEventListener("install",e=>{e.waitUntil(caches.open(C).then(c=>c.addAll(FILES)).then(()=>self.skipWaiting()))});
self.addEventListener("activate",e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==C&&x.startsWith(C.slice(0,C.lastIndexOf("-")+1))).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
self.addEventListener("fetch",e=>{if(e.request.method!=="GET")return;
  e.respondWith(caches.open(C).then(c=>c.match(e.request,{ignoreSearch:true})).then(r=>r||fetch(e.request).then(res=>{const cp=res.clone();caches.open(C).then(c=>c.put(e.request,cp));return res}).catch(()=>caches.open(C).then(c=>c.match("index.html")))))});
''' % ver)
print(len(s))
