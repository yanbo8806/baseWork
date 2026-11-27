def main(request,catalog):
    import json
    if isinstance(request,str):request=json.loads(request)
    if isinstance(catalog,list):catalog=json.loads(catalog[0])
    if isinstance(catalog,str):catalog=json.loads(catalog)
    products=catalog.get('products',[])
    if not products:return {'error':'未查到商品，请核对编号','demo':True}
    p=products[0];total=round(request['quantity']*p['unitPrice'],2)
    return {'product':p['name'],'sku':p['sku'],'quantity':request['quantity'],'unitPrice':p['unitPrice'],'total':total,'budget':request['budget'],'budgetBalance':round(request['budget']-total,2),'withinBudget':total<=request['budget'],'stockEnough':p['stock']>=request['quantity'],'leadDays':p['leadDays'],'approvalRequired':total>=5000,'assumptions':request.get('assumptions',[]),'source':'Work 虚构商品目录 + 确定性计算','demo':True}
