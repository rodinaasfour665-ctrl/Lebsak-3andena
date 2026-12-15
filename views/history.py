import streamlit as st
from components.common import header,workspace
from components.navigation import go
from components.editorial import note,stats
from application.state import HISTORY_LIMIT
from application.persistence import reopen_analysis
from src.workspace_store import WorkspaceStore

w=workspace();store=WorkspaceStore()
header('11','My Analyses','Your previous outlooks and decisions. Immutable snapshots, ready to reopen.')
st.info(f'The latest {HISTORY_LIMIT} session analyses are held in memory. Persistent snapshots belong to this local unauthenticated installation; this is not permanent cloud storage or secure multi-user authentication.')
# Session actions remain available first for legacy workflows and transient results.
if w.prediction_history:
    with st.expander('Current session analyses',expanded=False):
        for entry in reversed(w.prediction_history):
            st.write(entry['analysis'].product_name+' · '+entry['completed_at'])
            if st.button('Open saved analysis',key='history_'+entry['job_id']):
                w.open_history(entry['job_id']);go('results')
records=store.analyses();products={item['id']:item for item in store.products(include_deleted=True)}
search,category,sort=st.columns([2,1,1])
query=search.text_input('Search saved analyses')
category_value=category.selectbox('Confirmed category',['All']+sorted({r['snapshot'].get('product_type','') for r in records}))
order=sort.selectbox('Analysis order',['Newest first','Oldest first','Product name'])
product_filter=st.session_state.get('archive_product_filter')
if product_filter:
    st.caption('Showing analyses for selected product '+product_filter)
    if st.button('Show all products'):
        st.session_state.pop('archive_product_filter',None);st.rerun()
rows=[r for r in records if query.casefold() in r['snapshot'].get('product_name','').casefold() and (category_value=='All' or category_value==r['snapshot'].get('product_type')) and (not product_filter or r['product_id']==product_filter)]
if order=='Oldest first':rows.reverse()
elif order=='Product name':rows.sort(key=lambda r:r['snapshot'].get('product_name','').casefold())
if not records:
    note('YOUR ANALYSIS ARCHIVE','Your next decision belongs here','Complete and save your first analysis. Each future analysis keeps its own inputs, forecast, similarity evidence and inventory scenarios.')
    if not w.prediction_history and st.button('Start Analysis',type='primary'):go('studio')
elif not rows:st.info('No saved analyses match these filters.')
page=st.number_input('Archive page',min_value=1,value=1,step=1);page=min(page,max(1,(len(rows)+5)//6))
for record in rows[(page-1)*6:page*6]:
    snapshot=record['snapshot'];f=snapshot['forecast_result']['forecast']
    with st.container(border=True):
        image,details=st.columns([.65,2],gap='large')
        with image:
            try:st.image(store.image(snapshot['image_fingerprint']),width='stretch')
            except OSError:st.caption('Saved image unavailable; the forecast snapshot remains accessible as evidence.')
        with details:
            st.subheader(snapshot['product_name']);st.caption(record['created']+' · '+snapshot['product_type'])
            stats([('Expected sales',f"{f['expected_demand']:.3f}",'four-week units'),('Scientific status','Research','production approval FALSE')])
            st.caption('Analysis '+snapshot['analysis_id']+' · execution '+record['id'])
            if products.get(record['product_id'],{}).get('deleted_at'):st.caption('Product removed from the active collection. This historical analysis is preserved.')
            with st.expander('Input snapshot, model identity and saved scenarios'):
                st.write(snapshot['description']);st.caption('Launch '+snapshot['launch_date'])
                identity=snapshot.get('model_versions',{})
                if identity:st.caption('Model '+identity['regression_config']['candidate_id']+' · SHA-256 '+identity['regression_artifact_sha256'])
                else:st.caption(snapshot.get('model_provenance','Legacy saved model identity; full hash not recorded at creation'))
                neighbors=f.get('similar_products',{});st.caption('Saved historical neighbors: '+', '.join(k+' '+str(len(v)) for k,v in neighbors.items()))
                for scenario in store.scenarios(record['id']):
                    r=scenario['snapshot']['result'];st.write(scenario['created']+' · '+r.get('strategy','saved scenario')+' · order '+str(r.get('order_quantity','unavailable')))
            destination=st.selectbox('Open saved analysis in',['Forecast Results','Visual Feature Intelligence','Similar Products evidence','Inventory Studio','Product Insights'],key='destination_'+record['id'])
            routes=dict(zip(['Forecast Results','Visual Feature Intelligence','Similar Products evidence','Inventory Studio','Product Insights'],['results','visual','explorer','inventory','insights']))
            if st.button('Open analysis',key='open_'+record['id'],type='primary'):
                try:w.current=reopen_analysis(record);go(routes[destination])
                except (OSError,ValueError) as error:st.error('Could not reopen saved image: '+str(error))
