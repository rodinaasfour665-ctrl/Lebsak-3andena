import streamlit as st
from components.common import header,result_guard,new_analysis
from components.editorial import product,note,stats,weekly_chart,action,save_current
from components.experimental import interval

a=result_guard();f=a.forecast_result['forecast'];p=f['prediction_interval']
header('06','Forecast Results','How might your next product perform? A four-week outlook, with uncertainty in view.')
image,content=st.columns([.85,1.65],gap='large')
with image:
    product(a)
    st.caption('Launch · '+a.launch_date.isoformat())
    with st.expander('Product story'):st.write(a.description)
with content:
    st.subheader(a.product_name)
    st.metric('Expected four-week demand',f"{f['expected_demand']:.4f} units")
    peak=max(range(4),key=lambda i:f['weekly_demand'][i])+1
    stats([('Forecast horizon','4','weeks'),('Peak predicted sales','Week '+str(peak),'model estimate'),('Original interval',f"{p['lower']:.2f}–{p['upper']:.2f}",f"units · nominal {p['level']}%")])
    view=st.radio('Forecast view',['Weekly','Cumulative'],horizontal=True,label_visibility='collapsed')
    st.plotly_chart(weekly_chart(f,view),width='stretch',theme=None,config={'displayModeBar':False},alt='Four weekly model forecasts or their cumulative sum')
    note('FORECAST INTERPRETATION',f"Week {peak} has the highest predicted sales",'Weekly LightGBM outputs are reconciled to the four-week point forecast. Values are expected units, not guaranteed sales. Historical analogs are restricted by the original temporal cutoff.')
    st.caption('Original residual interval: '+f"{p['lower']:.3f} to {p['upper']:.3f} units. No formal coverage guarantee. Historical sales may understate unconstrained demand.")
    if f['uncertainty']['interval_width_exceeds_point_estimate']:st.warning('High uncertainty: the interval width exceeds the entire point forecast. Treat inventory quantities cautiously.')
with st.expander('Original inventory policy — distinct from expected sales'):
    stats([('Policy stock',f['inventory']['recommended_stock'],'units'),('Safety stock',f['inventory']['safety_stock'],'units')])
    st.write('This original policy is not economically optimized. It is not a validated purchase recommendation.')
interval(a)
with st.expander('Historical photographs behind this forecast'):
    from components.historical_image import historical_image
    from src import catalog
    rows=f['similar_products']['multimodal'][:3]
    info={row['article_id']:row for row in catalog.records([row['article_id'] for row in rows])}
    for column,row in zip(st.columns(3),rows):
        with column:
            historical_image(row['article_id'])
            st.caption(info.get(row['article_id'],{}).get('prod_name','Historical article'))
            st.caption(f"Saved similarity {row['similarity']:.4f}; observed sales {row['demand_4w']:.2f} units")
    st.caption('Saved temporally eligible forecast evidence. Photograph availability does not change rankings or the forecast.')
for warning in a.forecast_result.get('validation',{}).get('warnings',[]):st.warning('Explicitly reviewed input conflict: '+warning)
with st.expander('Analysis provenance and measured visual features'):
    st.caption('Analysis '+a.analysis_id+' · '+a.completed_fingerprint)
    st.write('437 raw / 594 transformed features. Original immutable artifacts; reconciled weekly LightGBM models. Scientific production approval FALSE.')
    if a.visual_result:
        v=a.visual_result
        stats([('Texture contrast',f"{v['texture']['glcm_contrast']:.4f}",'local brightness differences'),('Homogeneity',f"{v['texture']['glcm_homogeneity']:.4f}",'image uniformity'),('Edge density',f"{v['texture']['edge_density']:.1%}",'image measurement')])
        st.write(v['limitations'])
buttons=st.columns(3)
with buttons[0]:action('Open Inventory Studio','inventory')
with buttons[1]:action('View Product Insights','insights')
with buttons[2]:action('View Similar Products','explorer')
if st.button('Save Analysis'):
    try:save_current(a)
    except Exception as error:st.error(str(error))
if st.button('Analyze Another Product'):new_analysis()
