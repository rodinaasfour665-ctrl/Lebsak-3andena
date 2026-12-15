import streamlit as st
from components.common import header,workspace,result_guard
from components.navigation import go
from components.editorial import product,note
from components.historical_image import historical_image
from components.product_cards import gallery
from application.similarity_workflow import run_search
from application.similarity_state import SearchState
from src import catalog,services
from src.workspace_store import WorkspaceStore

w=workspace();a=w.current
if not hasattr(w,'similarity'):w.similarity=SearchState()
s=w.similarity
header('09','Similar Products','Find the connections. Explore the catalog, or revisit the exact evidence behind an analysis.')
contexts=['Explore Similar Products','Evidence Used in Your Forecast']
if 'tp_similarity_context_widget' not in st.session_state:
    st.session_state['tp_similarity_context_widget']=contexts[1] if st.session_state.get('tp_similarity_context','evidence' if a.has_current_result() else 'explore')=='evidence' else contexts[0]
def context_changed():st.session_state['tp_similarity_context']='evidence' if st.session_state['tp_similarity_context_widget']==contexts[1] else 'explore'
context=st.radio('Similarity context',contexts,horizontal=True,key='tp_similarity_context_widget',on_change=context_changed)
methods=['Visual Similarity','Text Similarity','Multimodal Similarity'];method_ids=['image','text','multimodal']
left,right=st.columns([.8,1.7],gap='large')
if context==contexts[1]:
    a=result_guard()
    with left:
        product(a);st.subheader(a.product_name);st.caption('Confirmed category · '+a.product_type)
        note('SAVED FORECAST EVIDENCE','Recorded, not recomputed','These neighbors retain their original temporal eligibility, maturity, order and scores. They belong only to the completed analysis shown here.')
        st.caption('Analysis '+a.analysis_id+' · execution '+a.completed_job_id)
    with right:
        method=method_ids[methods.index(st.radio('Evidence modality',methods,horizontal=True))]
        original=services.historical_results(a.forecast_result)[method]
        metadata={row['article_id']:row for row in catalog.records([r['article_id'] for r in original])}
        rows=[dict(metadata.get(row['article_id'],{}),**row,rank=rank) for rank,row in enumerate(original,1)]
        st.caption(f'{len(rows)} recorded neighbors · temporal forecast evidence · scores are not probabilities')
        page=int(st.number_input('Evidence page',min_value=1,max_value=max(1,(len(rows)+5)//6),value=1,step=1))
        with st.container(key='similarity-gallery'):gallery(rows[(page-1)*6:page*6],'evidence_'+a.analysis_id+'_'+method,True)
    if st.button('Back to Forecast Results'):go('results')
else:
    incoming=st.session_state.pop('catalog_similarity_query',None)
    if incoming:
        st.session_state['similarity_source']='Historical article';st.session_state['similarity_historical_id']=incoming
    with left:
        sources=['Upload photograph','Current product','My Collection','Historical article']
        source=st.selectbox('Query source',sources,key='similarity_source')
        source_record=None;historical_id=None
        if source=='Upload photograph':
            def upload_changed():
                if st.session_state.get('similarity_upload') is None:s.set_image(None)
            uploaded=st.file_uploader('Query photograph',type=['jpg','jpeg','png','webp'],key='similarity_upload',on_change=upload_changed)
            if uploaded:
                try:services.load_image(uploaded.getvalue());s.set_image(uploaded.getvalue(),uploaded.name)
                except ValueError as error:s.set_image(None);st.error(str(error))
            source_key='upload'
            if s.image_bytes:st.image(s.image_bytes,width='stretch')
        elif source=='Current product':
            source_key='current:'+a.analysis_id
            s.set_image(a.image_bytes,a.image_filename)
            if a.image_features is not None and a.image_fingerprint==s.image_fingerprint:s.features=a.image_features
            if s.image_bytes:product(a);st.subheader(a.product_name)
            else:st.info('Add a product or choose another query source.')
        elif source=='My Collection':
            store=WorkspaceStore();products=store.products()
            if products:
                pid=st.selectbox('Your uploaded product',[r['id'] for r in products],format_func=lambda value:next(r['metadata']['product_name'] for r in products if r['id']==value))
                selected=next(r for r in products if r['id']==pid)
                try:s.set_image(store.image(selected['image_hash']),selected['metadata'].get('image_filename',''));st.image(s.image_bytes,width='stretch')
                except OSError:st.error('The stored photograph is missing.');s.set_image(None)
                source_key='collection:'+pid;st.caption(selected['metadata']['product_name'])
            else:source_key='collection:empty';s.set_image(None);st.info('No user products have been saved.')
        else:
            historical_id=st.text_input('Historical article ID',key='similarity_historical_id',max_chars=10)
            source_key='historical:'+historical_id
            found=catalog.records([historical_id]) if historical_id else []
            if found:
                source_record=found[0];historical_image(historical_id);st.subheader(source_record['prod_name'])
                st.caption(source_record['product_type_name']+' · '+source_record['colour_group_name'])
            else:st.info('Enter an exact ten-character catalog article ID, including its leading zero.')
        use_catalog_text=source=='Historical article' and st.checkbox('Use original aligned catalog text',value=True)
        if 'tp_similarity_text' not in st.session_state:st.session_state['tp_similarity_text']=s.text
        text=st.text_area('Text description (semantic query)',key='tp_similarity_text',disabled=bool(use_catalog_text),help='Free text is encoded directly with the existing Sentence-BERT encoder. The structured forecasting product template is not injected.')
        s.set_text(text)
        source_key+=':catalog_text' if use_catalog_text else ':free_text'
        st.caption('Visual search needs no description. Text search needs no photograph. Multimodal search requires both. Historical queries use original aligned embeddings, not re-encoded thumbnails.')
    with right:
        method=method_ids[methods.index(st.radio('Search mode',methods,horizontal=True))]
        opts=catalog.options();c1,c2=st.columns(2)
        category=c1.selectbox('Match category',['All']+opts['product_type_name']);color=c2.selectbox('Match color',['All']+opts['colour_group_name'])
        images_only=st.checkbox('Available Images Only',value=False)
        category='' if category=='All' else category;color='' if color=='All' else color
        fingerprint=s.fingerprint(method,source_key,category,color,images_only)
        if st.button('Find Similar Products',type='primary'):
            try:
                with st.spinner('Comparing original historical representations…'):
                    run_search(s,method,source_key,historical_id=historical_id,use_catalog_text=use_catalog_text,category=category,color=color,images_only=images_only)
            except (ValueError,OSError) as error:st.error(str(error))
        if s.results and s.completed_fingerprint==fingerprint:
            rows=s.results['records'];st.caption(f"{len(rows)} matches shown from {s.results['candidate_count']:,} eligible catalog candidates")
            st.caption(s.results['methodology'])
            if historical_id:st.caption('Query article '+historical_id+' is excluded from these results.')
            if rows:
                page=int(st.number_input('Matches page',min_value=1,max_value=max(1,(len(rows)+5)//6),value=1,step=1))
                with st.container(key='similarity-gallery'):gallery(rows[(page-1)*6:page*6],'standalone_'+fingerprint,True)
            else:note('YOUR SEARCH','No matching neighbors','Try a different category, color or available-image filter.')
        elif s.results:st.info('Query or filters changed. Run a new search to see matches for the current inputs; old results are hidden.')
        else:note('CATALOG EXPLORATION','Similarity, on your terms','Choose an image, text or both. This search does not require or generate a demand forecast.')
        st.caption('Standalone search spans the unrestricted aligned catalog. It is separate from the temporally restricted evidence used in forecasting. Scores are not calibrated probabilities.')
