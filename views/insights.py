import streamlit as st
from components.common import header,result_guard
from components.editorial import product,note,stats,weekly_chart,action,save_current
from components.historical_image import historical_image
from src.insight_summaries import summarize
from src.workspace_store import WorkspaceStore
from src import services

a=result_guard();f=a.forecast_result['forecast']
header('08','Product Insights','Your product, interpreted with care. An intelligence report grounded in its saved analysis.')
if a.visual_result is None:
    from src.visual_descriptors import describe
    a.visual_result=describe(a.image_bytes)
left,right=st.columns([.85,1.65],gap='large')
with left:
    product(a)
    st.subheader(a.product_name);st.write(a.description)
    st.caption('Confirmed category · '+a.forecast_result['confirmed_product_type'])
    note('VISUAL OBSERVATIONS','Appearance, measured',a.visual_result['limitations'])
    v=a.visual_result
    stats([('Local contrast',f"{v['texture']['glcm_contrast']:.3f}",'16-level GLCM'),('Edge density',f"{v['texture']['edge_density']:.1%}",'image measurement')])
    st.caption('Image palette proportions: '+', '.join(p['hex']+' '+format(p['proportion'],'.1%') for p in v['palette']))
    correlation=v['pattern']['maximum_offset_correlation']
    st.caption('Brightness complexity: '+format(v['pattern']['gray_entropy_bits'],'.3f')+' bits. Offset repetition: '+(format(correlation,'.3f') if correlation is not None else 'unavailable')+'. Exploratory image characteristics, not semantic pattern labels.')
with right:
    note('DEMAND INTELLIGENCE',f"{f['expected_demand']:.3f} expected units",'Four weeks from '+a.launch_date.isoformat()+'. Scientific production approval FALSE.')
    st.plotly_chart(weekly_chart(f),width='stretch',theme=None,config={'displayModeBar':False},alt='Current product four-week sales forecast')
    for sentence in summarize(f):st.write(sentence)
    st.subheader('Inventory intelligence')
    scenarios=WorkspaceStore().scenarios(a.completed_job_id)
    if scenarios:
        ids=[item['id'] for item in scenarios]
        selected=st.selectbox('Saved inventory scenario',ids,format_func=lambda value:next(item['created']+' · '+item['snapshot']['result']['strategy'] for item in scenarios if item['id']==value),index=ids.index(st.session_state.get('selected_scenario_'+a.completed_job_id,ids[0])) if st.session_state.get('selected_scenario_'+a.completed_job_id,ids[0]) in ids else 0)
        st.session_state['selected_scenario_'+a.completed_job_id]=selected
        scenario=next(item for item in scenarios if item['id']==selected)['snapshot'];r=scenario['result']
        stats([('Experimental order',r['order_quantity'],'units'),('Investment',r['required_investment'],'EGP'),('Remaining budget',r['remaining_budget'] if r['remaining_budget'] is not None else 'Unconstrained','EGP')])
        st.write('Strategy: '+r['strategy']+'. Estimated stockout risk '+format(r['estimated_stockout_risk'],'.1%')+'; estimated overstock risk '+format(r['estimated_overstock_risk'],'.1%')+'.')
        with st.expander('Saved business assumptions'):
            inputs=scenario['inputs']
            if isinstance(inputs,dict):
                for key,value in inputs.items():st.write(key.replace('_',' ').capitalize()+': '+str(value))
            else:st.write('Legacy snapshot business inputs (budget, cost, price, salvage, existing stock, strategy, service, quantity, unconstrained):',inputs)
        st.warning('Experimental simulation: retrospective diagnostics passed 2/6 checks. Risk may be substantially underestimated. Simulated proceeds are not actual profit.')
    else:
        st.info('No inventory scenario has been saved for this analysis. No purchase decision is inferred.')
st.subheader('Similarity intelligence')
neighbors=services.historical_results(a.forecast_result)
ids=[row['article_id'] for rows in neighbors.values() for row in rows]
if not a.metadata:
    try:a.metadata={row['article_id']:row for row in services.historical_metadata(ids)}
    except Exception as error:st.caption('Metadata unavailable: '+str(error))
for tab,method in zip(st.tabs(['Visual evidence','Text evidence','Multimodal evidence']),['image','text','multimodal']):
    with tab:
        columns=st.columns(3)
        for column,row in zip(columns,neighbors[method][:3]):
            with column,st.container(border=True):
                info=a.metadata.get(row['article_id'],{})
                historical_image(row['article_id'])
                st.write(info.get('prod_name',row['article_id']))
                st.caption(info.get('product_type_name','Historical article'))
                st.write(f"Similarity {row['similarity']:.4f} · observed four-week sales {row['demand_4w']:.2f} units")
                st.caption('Article '+str(row['article_id']))
st.caption('These saved neighbors belong to analysis '+a.analysis_id+'. They are temporally restricted forecast evidence, distinct from future standalone similarity search.')
actions=st.columns(4)
for column,label,route in zip(actions,['Review Forecast','Adjust Inventory Scenario','View Similar Products','My Collection'],['results','inventory','explorer','collection']):
    with column:action(label,route)
if st.button('Save Analysis'):
    try:save_current(a)
    except Exception as error:st.error(str(error))
