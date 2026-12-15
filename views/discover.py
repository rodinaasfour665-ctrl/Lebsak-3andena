import streamlit as st
from html import escape
from components.common import header
from components.navigation import go
from components.editorial import note,themed
from components.historical_image import historical_image
from components.product_cards import gallery
from src import catalog
from src.historical_images import thumbnails_available

header('02','Discover Products','A historical fashion collection. Explore the designs, colors and observed sales behind the evidence.')
if not thumbnails_available():
    st.warning('The local photograph package is unavailable. Catalog metadata remains readable; missing photographs are labeled.')
selected=st.session_state.get('catalog_selected')
if selected:
    try:item=catalog.detail(selected)
    except ValueError:
        st.session_state.pop('catalog_selected',None);st.info('This article is not in the aligned catalog.');st.stop()
    if st.button('← Back to catalog'):
        st.session_state.pop('catalog_selected',None);st.rerun()
    left,right=st.columns([1,1.25],gap='large')
    with left:historical_image(selected)
    with right:
        st.caption('HISTORICAL ARTICLE · '+selected)
        st.subheader(item['prod_name']);st.write(item['detail_desc'] or 'No catalog description is available.')
        fields=[('Category','product_type_name'),('Color','colour_group_name'),('Graphical appearance','graphical_appearance_name'),('Department','department_name'),('Introduction week','introduction_week')]
        st.html('<div class="historical-specs">'+''.join('<div><span>'+escape(label)+'</span><strong>'+escape(str(item[key]))+'</strong></div>' for label,key in fields)+'</div>')
        if st.button('Find Similar Products',type='primary'):
            st.session_state['catalog_similarity_query']=selected;go('explorer',similarity_context='explore')
        st.caption('This is an observed historical product, not an unseen new-launch forecast. The query article is excluded from standalone retrieval.')
    st.subheader('Historical weekly sales')
    if item['sales']:
        import plotly.graph_objects as graph
        row=item['sales'][0];values=[row['demand_w'+str(i)] for i in range(1,5)]
        fig=graph.Figure(graph.Bar(x=['Week '+str(i) for i in range(1,5)],y=values,marker_color='#85816A',hovertemplate='%{x}<br>%{y:.2f} observed units<extra></extra>'));fig.update_yaxes(title='Observed sales (units)')
        st.plotly_chart(themed(fig,260),width='stretch',theme=None,config={'displayModeBar':False},alt='Four historical weekly observed sales values for this article')
        st.caption(f"Observed four-week total: {row['demand_4w']:.2f} units. Historical sales are not necessarily unconstrained demand.")
    else:st.info('No eligible four-week observed-sales profile is included for this article.')
    st.caption('Images: H&M Personalized Fashion Recommendations export, resolved by exact article ID. Redistribution rights remain unverified; this package is for local use only.')
else:
    opts=catalog.options()
    query=st.text_input('Search product names or categories',key='catalog_search',placeholder='Find a dress, jacket, knit…')
    c1,c2,c3,c4=st.columns([1.2,1.2,1.1,1.3])
    category=c1.selectbox('Category',['All']+opts['product_type_name'])
    color=c2.selectbox('Color',['All']+opts['colour_group_name'])
    sort=c3.selectbox('Sort by',['Article ID','Name','Category'])
    images_only=c4.checkbox('Available Images Only',value=False)
    signature=(query,category,color,sort,images_only)
    if st.session_state.get('catalog_filters')!=signature:
        st.session_state['catalog_page']=1;st.session_state['catalog_filters']=signature
    page=int(st.number_input('Page',min_value=1,step=1,key='catalog_page'))
    results=catalog.browse(query,'' if category=='All' else category,'' if color=='All' else color,sort,page,images_only=images_only)
    st.caption(f"{results['total']:,} articles · Page {results['page']} of {results['pages']} · 12 per page")
    if page!=results['page']:st.info('Showing the last available page for these filters.')
    if not results['records']:note('YOUR SEARCH','No matching designs','Try another category, color or search phrase.')
    with st.container(key='catalog-gallery'):gallery(results['records'],'catalog')
    st.caption('Photographs are matched to exact historical article IDs. Missing photographs are labeled. No prices, popularity or trends are inferred.')
