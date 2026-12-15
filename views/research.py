import streamlit as st
import pandas as pd
import plotly.graph_objects as graph
from components.common import header,ROOT
from components.editorial import note,stats,themed
from src.research_evidence import facts,inventory,PACKAGE

header('12','Research & Scientific Insights','The evidence behind Lebsak 3andena. Recorded experiments, current functionality and explicit scientific limits.')
f=facts();classification=f['classifier']['all_test_products'];release=f['release']
st.warning('Research prototype. Retrospective diagnostics passed only 2 of 6 checks. Production approval is FALSE; stockout risk may be substantially underestimated. No independent external validation.')
overview,methods,evidence,limits=st.tabs(['Overview','Methodology','Recorded results','Limitations & future work'])
with overview:
    note('MULTIMODAL FASHION INTELLIGENCE','From a new design to a four-week outlook','Images and product language meet historical analogs and temporal features. The deployed application uses preserved trained artifacts; experiments remain separately identified.')
    stats([('Visual representation','1,280','EfficientNet-B0 dimensions'),('Text representation','384','Sentence-BERT dimensions'),('Forecast inputs','437 → 594','raw → transformed'),('Forecast horizon','4','weeks')])
    st.markdown('**Image & text → category confirmation → temporally eligible historical retrieval → PCA fusion → LightGBM demand forecast → reconciled weekly forecasts → uncertainty → optional inventory simulation.**')
    note('CURRENT DEPLOYED FUNCTIONALITY','Original forecast, optional experiments','Four weekly artifacts are LightGBM regressors; older Random Forest labels are historical metadata errors. Experimental Grouped Scaled uncertainty and all three inventory strategies are implemented behind explicit opt-in. Export-time pending flags in the original Section 7 release file describe that historical export, not current backend availability.')
with methods:
    for label,title,body in [
      ('COMPUTER VISION','EfficientNet-B0 + Linear SVM','A local pretrained encoder produces 1,280 image features. Linear SVM category suggestions require user confirmation; scores are not probabilities.'),
      ('LANGUAGE','Sentence-BERT all-MiniLM-L6-v2','The preserved product-name/category/description template produces a 384-dimensional text representation. Keyword consistency rules do not establish complete semantic agreement.'),
      ('FUSION','Training-time PCA alignment','Image PCA uses 256 dimensions and text PCA 128. Original modality alignment, masks and fitted transforms are preserved.'),
      ('RETRIEVAL','Temporal historical evidence','Forecast analogs obey the original availability cutoff. Historical sales profiles are observed outcomes, not identified unconstrained demand. Standalone catalog similarity is a separate future experience.'),
      ('FORECAST','LightGBM with four-week reconciliation','The original total forecast uses 437 raw and 594 transformed features. Nonnegative weekly model outputs are scaled to the total; original model artifacts are unchanged.')]:note(label,title,body)
    pca=pd.read_csv(ROOT/'research_insights/person1_fusion_outputs/pca_summary.csv')
    st.dataframe(pca,hide_index=True)
    st.caption('Source: research_insights/person1_fusion_outputs/pca_summary.csv. Recorded training-time PCA analysis.')
with evidence:
    st.subheader('Category recognition — recorded independent test')
    stats([('Top-1 accuracy',f"{classification['accuracy']:.2%}",str(classification['samples'])+' test images'),('Top-3 accuracy',f"{classification['top3_accuracy']:.2%}",'AI suggestions'),('Macro F1',f"{classification['macro_f1']:.2%}",'class imbalance matters')])
    st.caption('Source: artifacts/product_classification/classification_test_report.json · all_test_products. Recorded evaluation, not a fresh re-evaluation or external validation.')
    st.subheader('Regression model comparison')
    models=pd.read_csv(ROOT/'research_insights/person4_regression_outputs/optimized_full_model_comparison.csv').head(10)
    fig=graph.Figure(graph.Bar(x=models['MAE'],y=models['Candidate ID'],orientation='h',marker_color='#85816A',hovertemplate='%{y}<br>Recorded MAE %{x:.3f} units<extra></extra>'));fig.update_xaxes(title='Recorded MAE (units)');fig.update_yaxes(autorange='reversed')
    st.plotly_chart(themed(fig),width='stretch',theme=None,config={'displayModeBar':False},alt='Recorded model comparison by mean absolute error')
    st.caption('Source: research_insights/person4_regression_outputs/optimized_full_model_comparison.csv. Historical model selection; candidates were not retrained in this application.')
    st.subheader('Weekly model correction')
    weekly=pd.read_csv(PACKAGE/'research_evidence/weekly_verification/final_weekly_test_metrics.csv')
    fig=graph.Figure(graph.Bar(x=weekly['Week'],y=weekly['MAE'],marker_color='#4B6051'));fig.update_yaxes(title='Recorded MAE (units)')
    st.plotly_chart(themed(fig,240),width='stretch',theme=None,config={'displayModeBar':False},alt='Recorded reconciled weekly LightGBM error')
    st.caption('Source: Section7 research_evidence/weekly_verification/final_weekly_test_metrics.csv. Original predictions verified; metadata labels corrected, no retraining.')
    st.subheader('Scientific acceptance')
    for name,passed in release['diagnostic_checks'].items():
        st.write(('✓ PASS — ' if passed else '✕ FAIL — ')+name.replace('_',' ').capitalize())
    stats([('Retrospective coverage',f"{release['retrospective_coverage_pct']:.2f}%",'recorded diagnostic'),('Mean interval width',f"{release['retrospective_average_interval_width']:.2f}",'units'),('Mean normalized loss',f"{release['retrospective_mean_normalized_loss']:.4f}",'recorded diagnostic')])
    st.caption('Source: updates/TrendPilot_Section7_Update/TrendPilot_Section7_Update/SCIENTIFIC_RELEASE_REPORT.json. Fixed-origin exploratory checks passed; retrospective acceptance did not.')
    st.subheader('Temporal backtesting, fixed-origin and inventory experiments')
    st.write('The evidence library includes rolling temporal experiments, fixed-origin reconstruction and evaluation, forecast-bias investigations, distribution-shift diagnosis and inventory/uncertainty comparisons. Select an artifact to inspect its actual recorded results. These are historical experiments, not claims of current-market validation.')
    files=inventory()
    choices=[p for p in files if p.suffix in {'.csv','.json'}]
    selected=st.selectbox('Inspect exported scientific evidence',choices,format_func=lambda p:p.relative_to(ROOT).as_posix())
    with st.expander('Recorded artifact preview',expanded=False):
        if selected.suffix=='.csv':st.dataframe(pd.read_csv(selected,nrows=200),hide_index=True)
        else:st.json(__import__('json').loads(selected.read_text(encoding='utf-8')))
        st.caption('Source: '+selected.relative_to(ROOT).as_posix()+'. CSV previews are limited to 200 rows.')
    with st.expander('Research artifact inventory'):
        st.dataframe([{'Artifact':p.relative_to(ROOT).as_posix(),'Format':p.suffix,'KiB':round(p.stat().st_size/1024,1)} for p in files],hide_index=True)
with limits:
    for title,body in [
      ('Uncertain demand','Observed sales may be constrained by inventory and availability. The first observed sales week is a launch proxy. A point forecast is not guaranteed sales.'),
      ('Uncertainty is experimental','Original residual intervals have no formal coverage guarantee. The Grouped Scaled candidate is optional. Retrospective risk estimates may substantially understate stockouts; 4 of 6 acceptance checks failed.'),
      ('Simulation is not actual profit','Empirical single-product inventory scenarios depend on supplied cost, price, salvage, budget and existing-stock assumptions. Existing-stock acquisition cost, supplier lead times and multi-product allocation are not optimized.'),
      ('Vision does not identify fabric','Image-level colors, folds, texture and pattern measurements are exploratory. No validated material classifier or complete semantic consistency model exists.'),
      ('Future scientific work','Fresh external validation, improved calibration under temporal shift and stock constraints, robust service-level evaluation, authenticated persistence and verified deployment resources remain necessary.')]:note('LIMITATION',title,body)
