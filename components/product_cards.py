"""Visible-page-only historical photography and real metadata, one resolver."""
import streamlit as st
from components.historical_image import historical_image
from components.navigation import go

def gallery(rows,key_prefix,show_scores=False):
    for start in range(0,len(rows),3):
      columns=st.columns(3,gap='medium')
      for column,row in zip(columns,rows[start:start+3]):
        with column,st.container(border=True):
            historical_image(row['article_id'],caption=False)
            st.markdown('**'+str(row.get('prod_name','Historical article'))+'**')
            st.caption(str(row.get('product_type_name',''))+' · '+str(row.get('colour_group_name','')))
            if show_scores:
                st.write(f"#{row['rank']} · Similarity {row['similarity']:.4f}")
                if not row.get('has_image',True):st.caption('Visual representation unavailable; this candidate uses text only.')
                observed=row.get('demand_4w')
                st.caption(f'Observed four-week sales: {observed:.2f} units' if observed is not None else 'Four-week sales profile unavailable')
            st.caption('Article '+str(row['article_id']))
            if st.button('View product',key=key_prefix+'_'+str(row['article_id']),width='stretch'):
                st.session_state['catalog_selected']=row['article_id'];go('discover')
