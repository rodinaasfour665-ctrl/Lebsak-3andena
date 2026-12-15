"""Derived collection state; completed snapshots never mutate with product edits."""
def product_status(product,analyses):
    linked=[record for record in analyses if record['product_id']==product['id']]
    if not linked:return 'Not analyzed',None
    latest=max(linked,key=lambda record:record['created']);snapshot=latest['snapshot'];metadata=product['metadata']
    matches=snapshot['image_fingerprint']==product['image_hash']
    for key in ['product_name','product_type','description','launch_date']:
        left,right=str(snapshot.get(key,'')),str(metadata.get(key,''))
        if key=='product_type':left,right=left.strip().casefold(),right.strip().casefold()
        matches &= left==right
    return ('Forecast available' if matches else 'Reanalysis needed'),latest

def filter_products(products,analyses,search='',category='All',status='All',sort='Recently added'):
    rows=[]
    for product in products:
        state,latest=product_status(product,analyses)
        name=product['metadata'].get('product_name','')
        if search.casefold() not in name.casefold():continue
        if category!='All' and product['metadata'].get('product_type')!=category:continue
        if status!='All' and state!=status:continue
        rows.append(dict(product,status=state,latest_analysis=latest))
    if sort=='Name':rows.sort(key=lambda row:row['metadata'].get('product_name','').casefold())
    else:rows.sort(key=lambda row:row.get('created') or row['updated'],reverse=sort!='Oldest first')
    return rows
