"""Escaped editorial presentation and charts; no model loading."""
from html import escape
import streamlit as st

def note(label,title,body='',tone=''):
    st.html(f'<section class="editorial-note {escape(tone)}"><span class="eyebrow">{escape(label)}</span><h2>{escape(title)}</h2><p>{escape(body)}</p></section>')

def stats(items):
    st.html('<div class="editorial-stats">'+''.join(f'<div><span>{escape(str(label))}</span><strong>{escape(str(value))}</strong><small>{escape(str(unit))}</small></div>' for label,value,unit in items)+'</div>')

def palette(a):
    if a.visual_result:
        st.html('<div class="editorial-palette">'+''.join(f'<span style="background:{p["hex"]}" title="{p["hex"]}: {p["proportion"]:.1%}"></span>' for p in a.visual_result['palette'])+'</div>')
        st.caption(a.visual_result['scope'])

def product(a,caption='CURRENT PRODUCT'):
    st.image(a.image_bytes,width='stretch')
    st.caption(caption+' · '+a.product_type)
    palette(a)

def themed(fig,height=330):
    fig.update_layout(height=height,paper_bgcolor='rgba(0,0,0,0)',plot_bgcolor='rgba(0,0,0,0)',
        font=dict(family='Arial',color='#202421',size=12),margin=dict(l=45,r=15,t=20,b=20),
        colorway=['#4B6051','#B59472','#85816A','#D5BFB1'],legend=dict(orientation='h',y=1.16))
    fig.update_xaxes(showgrid=False,zeroline=False)
    fig.update_yaxes(gridcolor='#DDD5C8',zeroline=False,automargin=True,title_standoff=12)
    return fig

def weekly_chart(f,view='Weekly'):
    import plotly.graph_objects as go
    values=f['weekly_demand'];cumulative=[];total=0
    for value in values:total+=value;cumulative.append(total)
    x=['Week '+str(i+1) for i in range(len(values))]
    if view=='Cumulative':
        fig=go.Figure(go.Scatter(x=x,y=cumulative,mode='lines+markers',fill='tozeroy',line=dict(color='#4B6051',width=3),hovertemplate='%{x}<br>Cumulative %{y:.3f} units<extra></extra>'))
    else:
        shares=[v/f['expected_demand']*100 if f['expected_demand'] else 0 for v in values]
        fig=go.Figure(go.Bar(x=x,y=values,customdata=shares,marker_color=['#B59472' if v==max(values) else '#85816A' for v in values],hovertemplate='%{x}<br>%{y:.3f} units<br>%{customdata:.1f}% of four-week forecast<extra></extra>'))
    fig.update_yaxes(title='Predicted sales (units)')
    return themed(fig)

def action(label,route,key=None):
    from components.navigation import go
    if st.button(label,key=key,width='stretch'):go(route)

def save_current(a):
    from application.persistence import save_product,save_analysis
    from src.workspace_store import WorkspaceStore
    if not WorkspaceStore().analysis_exists(a.completed_job_id):
        save_product(a);save_analysis(a)
    st.success('Analysis saved in this local workspace.')
