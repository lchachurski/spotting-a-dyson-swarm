#!/usr/bin/env python3
"""Build a local preview of the page, for checking it before it is published.

    python3 page/preview.py        # writes page/_preview.html and page/_page.js
    node --check page/_page.js     # syntax check of the page's script

Open page/_preview.html in a browser. URL parameters help with screenshots of one part:
    ?only=tests          show a single section (its id), or only=footer; several ids with commas: only=flare,tests
    ?theme=light|dark    force a colour theme
    ?set=id:value,...    set a slider or input
    ?click=id,id         click buttons
    ?focus=<selector>    focus an element (shows a chart's hover box)
    ?scrubid=<id>&scrub=<0-1000>   move an animation's slider
page/phone.html?w=390&h=3000&only=tests shows the preview at phone width.
"""
import os, re
here = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(here, 'spotting-a-dyson-swarm.html')).read()
head = """<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<style>:root{color-scheme:light}body{margin:0;font:14px system-ui,sans-serif}img{max-width:100%}[hidden]{display:none!important}</style>
<script>(function(){var q=new URLSearchParams(location.search);var t=q.get('theme');if(t)document.documentElement.setAttribute('data-theme',t);window.addEventListener('error',function(e){console.log('PAGEERROR '+e.message+' @'+e.lineno);});})();</script>
</head><body>"""
tail = """<script>(function(){var q=new URLSearchParams(location.search);var only=q.get('only');if(only){var ids=only.split(',');document.querySelectorAll('section,footer,body>header,nav').forEach(function(el){var keep=ids.some(function(o){return (o==='footer')?(el.tagName==='FOOTER'||!!el.closest('footer')):(el.id===o||!!el.closest('#'+o));});if(!keep)el.style.display='none';});}
window.addEventListener('load',function(){setTimeout(function(){var st=q.get('set');if(st){st.split(',').forEach(function(p){var kv=p.split(':');var e=document.getElementById(kv[0]);if(e){e.value=kv[1];e.dispatchEvent(new Event('input',{bubbles:true}));}});}
var cl=q.get('click');if(cl){cl.split(',').forEach(function(id){var e=document.getElementById(id);if(e)e.click();});}
var fo=q.get('focus');if(fo){var fe=document.querySelector(fo);if(fe)fe.focus();}var sc=q.get('scrub');if(sc){var r=document.getElementById(q.get('scrubid')||'flare-scrub');r.value=sc;r.dispatchEvent(new Event('input',{bubbles:true}));}},900);});})();</script></body></html>"""
open(os.path.join(here, '_preview.html'), 'w').write(head + src + tail)
scripts = re.findall(r'<script>(.*?)</script>', src, flags=re.S)
open(os.path.join(here, '_page.js'), 'w').write(max(scripts, key=len))
print('built _preview.html (%d characters of page source) and _page.js' % len(src))
