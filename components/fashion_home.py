"""Local layered fashion composition. No scientific model imports or API calls."""
import base64
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import streamlit as st
import streamlit.components.v2 as v2
from components.navigation import go

ROOT=Path(__file__).resolve().parents[1]
ALLOWED={'home','studio','results','explorer','inventory','research','history','discover','visual','collection','insights'}


@lru_cache(maxsize=16)
def asset_uri(name):
    path=ROOT/'frontend/assets'/name
    mime='font/ttf' if path.suffix=='.ttf' else 'image/webp'
    return 'data:'+mime+';base64,'+base64.b64encode(path.read_bytes()).decode('ascii')


@lru_cache(maxsize=2)
def renderer(home=True, revision=""):
    navigation=(ROOT/'frontend/navigation.html').read_text(encoding='utf-8')
    html=(ROOT/'frontend/home.html').read_text(encoding='utf-8') if home else navigation
    html=html.replace('{{navigation}}',navigation)
    if home:
        for name in ['background','podium','ribbon','hoodie','sweater','trousers','jacket','bag']:
            html=html.replace('{{'+name+'}}',asset_uri('phase03/'+name+'.webp'))
    css=(ROOT/'frontend/css/home.css').read_text(encoding='utf-8')
    css+='\n@font-face{font-family:"Lebsak Editorial";src:url('+asset_uri('fonts/CormorantGaramond-Italic.ttf')+') format("truetype");font-style:italic;font-weight:300 700;font-display:swap;}'
    return v2.component(('lebsak_home_' if home else 'lebsak_navigation_')+revision,html=html,css=css,
        js=(ROOT/'frontend/js/home.js').read_text(encoding='utf-8'))


def handle_action(action):
    if action=='what_if':
        # Select the existing What-if mode; do not bypass experimental opt-in.
        from components.common import workspace
        identifier=workspace().current.analysis_id
        st.session_state['business_'+identifier+'_strategy_stored']='What-if Simulation'
        return 'inventory'
    if action=='about':
        st.session_state['lebsak_scroll_about']=True
        return 'home'
    return action if action in ALLOWED else None


def render(home=False):
    products={name:{'image':asset_uri('phase03/'+name+'.webp'),'title':title,'category':category}
        for name,title,category in [('hoodie','Oversized Zip Hoodie','OUTERWEAR / HOODIE'),
            ('trousers','Charcoal Cargo Trousers','BOTTOMS / TROUSERS'),('bag','Olive Crossbody Bag','ACCESSORIES / BAG')]} if home else {}
    revision=sha256(''.join(str((ROOT/name).stat().st_mtime_ns) for name in ['frontend/home.html','frontend/navigation.html','frontend/css/home.css','frontend/js/home.js']).encode()).hexdigest()[:10]
    result=renderer(home,revision)(key='lebsak_home' if home else 'lebsak_nav',data={'products':products,
        'font':asset_uri('fonts/CormorantGaramond-Italic.ttf'),
        'signatureFont':asset_uri('fonts/Caveat.ttf'),
        'activeRoute':st.session_state.get('tp_active_route','home'),
        'scrollAbout':st.session_state.pop('lebsak_scroll_about',False) if home else False},on_action_change=lambda:None)
    route=handle_action(result.action)
    if route:
        go(route)
