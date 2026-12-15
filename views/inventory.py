import streamlit as st
from components.common import header,result_guard
from components.navigation import go
from components.editorial import note,stats,themed,action
from components.experimental import opt_in

a=result_guard();f=a.forecast_result['forecast'];legacy=f['inventory']
header('07','Inventory Decision Studio','Explore the trade-offs. Choose a strategy, set your constraints, and compare possible decisions.')
with st.expander('Original stock policy — preserved separately'):
    stats([('Expected sales',f"{f['expected_demand']:.4f}",'units'),('Legacy policy stock',legacy['recommended_stock'],'units'),('Legacy safety stock',legacy['safety_stock'],'units')])
    st.write('This original policy is not economically optimized. Its large uncertainty buffer is not guaranteed demand or a validated purchasing recommendation.')
if opt_in(a):
    from src.inventory_simulation import simulate
    from src.experimental_distribution import demand_distribution
    import plotly.graph_objects as graph
    prefix='business_'+a.analysis_id+'_'
    def number(name,label,default,**kwargs):
        key=prefix+name;stored=key+'_stored'
        st.session_state[key]=st.session_state.get(stored,default)
        def changed():st.session_state[stored]=st.session_state[key]
        return st.number_input(label,key=key,on_change=changed,**kwargs)
    left,right=st.columns([.9,1.65],gap='large')
    with left,st.container(border=True):
        st.subheader('Your business inputs')
        st.caption('EGP · one product · four-week planning horizon')
        budget=number('budget','Available budget (EGP, one product)',0.,min_value=0.)
        cost=number('cost','Unit cost (EGP)',float(a.business_inputs.get('production_cost') or 1),min_value=.01)
        price=number('price','Selling price (EGP)',float(a.business_inputs.get('selling_price') or 2),min_value=.01)
        salvage=number('salvage','Salvage value (EGP)',0.,min_value=0.)
        existing=number('existing','Existing inventory (units)',0,min_value=0,step=1)
        service=number('service','Target cycle service level',.9,min_value=.01,max_value=.99,step=.01)
        custom=number('quantity','Custom order quantity (units)',0,min_value=0,step=1)
        unlimited_key=prefix+'unconstrained'
        unlimited=st.checkbox('Unconstrained budget',value=st.session_state.get(unlimited_key+'_stored',False),key=unlimited_key)
        st.session_state[unlimited_key+'_stored']=unlimited
        st.caption('Require selling price > production cost > salvage value ≥ 0. Existing stock acquisition costs are excluded from simulated proceeds.')
        st.button('Run experimental simulation',type='primary',help='Recompute this scenario. Valid inputs also update results automatically.')
    with right:
        st.subheader(a.product_name)
        choices=['Economic Optimization','Availability Priority','What-if Simulation']
        strategy_key=prefix+'strategy';stored=strategy_key+'_stored'
        strategy=st.radio('Inventory strategy',choices,index=choices.index(st.session_state.get(stored,choices[0])),horizontal=True,key=strategy_key)
        st.session_state[stored]=strategy
        selected=dict(zip(choices,['economic','availability','what_if']))[strategy]
        signature=(budget,cost,price,salvage,existing,strategy,service,custom,unlimited)
        inputs=dict(cost=cost,price=price,salvage=salvage,budget=None if unlimited else budget,existing_inventory=existing)
        try:
            result=simulate(f['expected_demand'],experimental_opt_in=True,strategy=selected,service_level=service,order_quantity=custom,**inputs)
            quantities=st.multiselect('Compare order quantities (units)',sorted(set([0,1,3,5,10,20,50,100,custom,result['order_quantity']])),default=sorted(set([0,3,5,10,20,custom])))
            comparisons=[simulate(f['expected_demand'],experimental_opt_in=True,strategy='what_if',order_quantity=q,**inputs) for q in sorted(set(quantities+[result['order_quantity']]))]
            st.session_state[prefix+'result']=result;st.session_state[prefix+'comparisons']=comparisons;st.session_state[prefix+'input_signature']=signature
        except (ValueError,OSError) as error:
            st.session_state.pop(prefix+'result',None);st.error(str(error));st.stop()
        stats([('Experimental order',result['order_quantity'],'units'),('Planned stock',result['total_planned_stock'],'units incl. existing'),('Investment',result['required_investment'],'EGP'),('Remaining budget',result['remaining_budget'] if result['remaining_budget'] is not None else 'Unconstrained','EGP')])
        if not result['within_budget']:st.error('This what-if order exceeds the available budget. It is not a feasible purchase scenario.')
        if result.get('service_level_feasible') is False:st.warning(result['service_message']+' Additional budget required: '+result['additional_budget_required']+' EGP.')
        chart_view=st.radio('Scenario view',['Budget','Demand & stock','Quantity comparison'],horizontal=True)
        if chart_view=='Budget':
            values=[float(result['required_investment'])]
            names=['Investment']
            if result['remaining_budget'] is not None:values.append(float(result['remaining_budget']));names.append('Remaining budget')
            fig=graph.Figure(graph.Bar(x=values,y=names,orientation='h',marker_color=['#4B6051','#B59472'],hovertemplate='%{y}: %{x:,.2f} EGP<extra></extra>'));fig.update_xaxes(title='EGP')
        elif chart_view=='Demand & stock':
            names=['Planned stock','Estimated sold','Estimated excess','Estimated shortage']
            values=[result['total_planned_stock'],result['expected_sold_units'],result['expected_excess_units'],result['expected_shortage_units']]
            fig=graph.Figure(graph.Bar(x=names,y=values,marker_color=['#4B6051','#85816A','#B59472','#AE988A'],hovertemplate='%{x}<br>%{y:.3f} units<extra></extra>'));fig.update_yaxes(title='Units (separate estimates, not additive)')
        else:
            fig=graph.Figure(graph.Scatter(x=[r['order_quantity'] for r in comparisons],y=[r['simulated_net_proceeds'] for r in comparisons],mode='lines+markers',customdata=[[r['estimated_stockout_risk']*100,r['within_budget']] for r in comparisons],line_color='#4B6051',hovertemplate='Order %{x} units<br>Simulated proceeds %{y:.2f} EGP<br>Estimated stockout %{customdata[0]:.1f}%<br>Within budget %{customdata[1]}<extra></extra>'));fig.update_xaxes(title='Order quantity (units)');fig.update_yaxes(title='Simulated net proceeds (EGP)')
        st.plotly_chart(themed(fig,270),width='stretch',theme=None,config={'displayModeBar':False},alt='Calculated inventory scenario comparison')
        stats([('Stockout risk',f"{result['estimated_stockout_risk']:.1%}",'experimental estimate'),('Overstock risk',f"{result['estimated_overstock_risk']:.1%}",'experimental estimate'),('Cycle service',f"{result['estimated_cycle_service_level']:.1%}",'estimated P(sales ≤ stock)'),('Fill rate',f"{result['estimated_fill_rate']:.1%}",'estimated sold / mean sales')])
        note('SIMULATED ECONOMICS',f"{result['simulated_net_proceeds']:,.2f} EGP",f"Net proceeds under the empirical distribution, not actual profit. Estimated loss: {result['simulated_economic_loss']:,.2f} EGP. Risk may be substantially underestimated.")
        with st.expander('Quantity trade-offs and calculation audit'):
            import pandas as pd
            st.dataframe(pd.DataFrame(comparisons)[['order_quantity','within_budget','expected_sold_units','expected_excess_units','expected_shortage_units','estimated_stockout_risk','simulated_net_proceeds']],hide_index=True)
            st.json(result)
        if st.button('Save scenario to My Analyses'):
            try:
                from components.editorial import save_current
                from src.workspace_store import WorkspaceStore
                save_current(a)
                identifier=WorkspaceStore().save_scenario(a.completed_job_id,{'inputs':dict(inputs,strategy=selected,service_level=service,order_quantity=custom),'result':result,'scientific_production_approved':False})
                st.session_state['selected_scenario_'+a.completed_job_id]=identifier
                st.success('Scenario saved locally against this analysis.')
            except Exception as error:st.error(str(error))
else:
    note('EXPERIMENTAL WORKSPACE','Explore decisions with the assumptions in view','Enable the experimental distribution above to use the business controls. Your original forecast and stock policy remain unchanged.')
actions=st.columns(2)
with actions[0]:action('Back to Forecast Results','results')
with actions[1]:action('Product Insights','insights')
