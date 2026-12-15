import streamlit as st
from components.common import header,workspace
from components.navigation import go
from components.forms import text_field,checkbox_field
from application.workflow import recognize,prepare_job
from application.persistence import save_product
from src.visual_descriptors import describe,crops

w=workspace();a=w.current
header('04','Visual Feature Intelligence','What the image can tell us — measured appearance, with explicit limits.')
if not a.image_bytes:
    st.info('Add your product photograph to begin.')
    if st.button('Add Product'):go('studio')
    st.stop()
try:
    if a.visual_result is None:
        with st.spinner('Measuring image colors, texture and directional structure…'):a.visual_result=describe(a.image_bytes)
    with st.spinner('Reading category suggestions…'):recognize(a)
except Exception as error:
    st.error(str(error))
    if st.button('Edit Product'):go('studio')
    st.stop()
v=a.visual_result
left,right=st.columns([1,1.3],gap='large')
with left:
    st.image(a.image_bytes,width='stretch');st.subheader(a.product_name or 'Your product')
    st.caption(a.product_type)
    columns=st.columns(2)
    for column,crop in zip(columns,crops(a.image_bytes)):
        column.image(crop,caption='Actual image detail',width='stretch')
with right:
    st.subheader('Dominant Colors');st.caption(v['scope'])
    st.html('<div class="palette-row">'+''.join(f'<div class="swatch" style="--swatch:{p["hex"]}">{p["hex"]}</div>' for p in v['palette'])+'</div>')
    import pandas as pd
    st.bar_chart(pd.DataFrame(v['palette']).set_index('hex'),horizontal=True,height=160,color='#4B6051')
    st.subheader('Texture Analysis')
    metrics=st.columns(3)
    for column,key,label in zip(metrics,['glcm_contrast','glcm_homogeneity','edge_density'],['Local contrast','Homogeneity','Edge density']):
        column.metric(label,f'{v["texture"][key]:.4f}')
    st.caption('Contrast measures local brightness differences; homogeneity measures local uniformity. Edge density includes folds and object boundaries.')
    st.subheader('Visual Pattern Observations')
    pattern_columns=st.columns(2)
    pattern_columns[0].metric('Brightness complexity',f'{v["pattern"]["gray_entropy_bits"]:.3f} bits')
    correlation=v['pattern']['maximum_offset_correlation']
    pattern_columns[1].metric('Offset repetition',f'{correlation:.3f}' if correlation is not None else 'Unavailable')
    st.caption('Offset correlation is a brightness repetition measure, not a semantic pattern label.')
    st.subheader('Category Recognition')
    st.dataframe(a.recognition_result['top_categories'],hide_index=True)
    st.caption('SVM decision scores are not probabilities. Confirm or correct this suggestion.')
    text_field('product_type','Product category')
    checkbox_field('category_confirmed','I confirm the selected product category')
    checkbox_field('review_acknowledged','I reviewed the consistency warnings and confirm my correction')
st.warning(v['limitations'])
with st.expander('Technical measurements and deep visual features'):
    st.write('EfficientNet-B0: 1,280 dimensions. No individual dimension has an assigned semantic interpretation. The representation is reused for this image; these supplementary descriptors do not enter the original 437 / 594 forecasting feature schema.')
    st.json(v)
if a.validation_result:
    for warning in a.validation_result['warnings']:st.warning(warning)
if a.error_message:st.error(a.error_message)
buttons=st.columns(4)
if buttons[0].button('Continue to Full Analysis',type='primary'):
    status=prepare_job(w)
    if status in ('VALIDATED','SUCCESS'):
        try:save_product(a)
        except Exception as error:st.error(f'Could not save product: {error}');st.stop()
        go('results' if status=='SUCCESS' else 'processing')
    st.rerun()
if buttons[1].button('Save to My Collection'):
    try:save_product(a);st.success('Saved in this local workspace.')
    except Exception as error:st.error(str(error))
if buttons[2].button('Edit Product'):go('studio')
if buttons[3].button('Find Similar Products'):go('explorer')
