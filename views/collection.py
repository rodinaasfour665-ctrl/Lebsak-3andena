import streamlit as st
from components.common import header,workspace
from components.navigation import go
from components.editorial import note,stats
from application.persistence import reopen,reopen_analysis
from application.library import filter_products,product_status
from src.workspace_store import WorkspaceStore

header('10','My Collection','A personal lookbook of your designs. Saved uploads, ready for their next chapter.')
st.caption('Local, unauthenticated installation workspace. People using this installation share these records; cloud persistence is not guaranteed.')
store=WorkspaceStore();products=store.products();analyses=store.analyses();w=workspace()
if st.button('＋ Add Product',type='primary'):w.new_analysis();go('studio')
selected=st.session_state.get('collection_selected')
record=next((item for item in products if item['id']==selected),None)
def open_product(item,route):
    w.current=reopen(item);go(route)
if record:
    if st.button('← Back to collection'):
        st.session_state.pop('collection_selected',None);st.rerun()
    state,latest=product_status(record,analyses)
    image,details=st.columns([1,1.4],gap='large')
    with image:
        try:st.image(store.image(record['image_hash']),width='stretch')
        except OSError:st.warning('The managed upload file is missing. Replace the image before analysis.')
    with details:
        metadata=record['metadata'];st.subheader(metadata['product_name']);st.caption(metadata['product_type']+' · '+state)
        st.write(metadata['description']);st.caption('Product '+record['id'])
        st.caption('Added '+record['created'] if record['created'] else 'Original creation date unavailable for this legacy record. Last recorded '+record['updated'])
        if state=='Forecast available':
            stats([('Latest forecast',f"{latest['snapshot']['forecast_result']['forecast']['expected_demand']:.3f}",'expected units over four weeks')])
            if st.button('View latest forecast'):
                w.current=reopen_analysis(latest);go('results')
        c1,c2=st.columns(2)
        if c1.button('Edit Product',width='stretch'):open_product(record,'studio')
        if c2.button('View Visual Features',width='stretch'):open_product(record,'visual')
        if st.button('Reanalyze Product' if latest else 'Analyze Product',type='primary'):
            open_product(record,'studio')
        if st.button('View Previous Analyses'):
            st.session_state['archive_product_filter']=record['id'];go('history')
        with st.expander('Delete Product'):
            st.warning('Remove this product from the active collection. Existing analyses, scenarios and original images are retained for historical review. This is not permanent erasure.')
            confirm=st.checkbox('I confirm removal from My Collection',key='delete_confirm_'+record['id'])
            if st.button('Delete Product',disabled=not confirm,key='delete_'+record['id']):
                store.delete_product(record['id'],confirmed=confirm)
                if w.current.product_id==record['id']:w.new_analysis()
                st.session_state.pop('collection_selected',None);st.success('Product removed; saved analyses are retained.');st.rerun()
else:
    filters=st.columns([2,1,1,1])
    query=filters[0].text_input('Search your products')
    category=filters[1].selectbox('Category',['All']+sorted({item['metadata'].get('product_type','') for item in products}))
    status=filters[2].selectbox('Analysis status',['All','Not analyzed','Forecast available','Reanalysis needed'])
    sort=filters[3].selectbox('Sort',['Recently added','Oldest first','Name'])
    rows=filter_products(products,analyses,query,category,status,sort)
    if not products:
        note('YOUR NEXT COLLECTION','Every design starts with one image','Upload your first product to create a personal collection. Historical catalog products are never added here automatically.')
    elif not rows:st.info('No products match these filters.')
    page=st.number_input('Collection page',min_value=1,value=1,step=1)
    page=min(page,max(1,(len(rows)+11)//12));st.caption(f'{len(rows)} products · page {page}')
    columns=st.columns(3)
    for i,item in enumerate(rows[(page-1)*12:page*12]):
        with columns[i%3],st.container(border=True):
            try:st.image(store.image(item['image_hash']),width='stretch')
            except OSError:st.caption('Managed image missing')
            st.subheader(item['metadata']['product_name']);st.caption(item['metadata']['product_type'])
            st.write(item['status'])
            st.caption('Added '+item['created'][:10] if item['created'] else 'Legacy record · creation date unavailable')
            if item['status']=='Forecast available':st.caption(f"Latest forecast: {item['latest_analysis']['snapshot']['forecast_result']['forecast']['expected_demand']:.3f} units")
            if st.button('View Product',key='view_'+item['id'],width='stretch'):
                st.session_state['collection_selected']=item['id'];st.rerun()
