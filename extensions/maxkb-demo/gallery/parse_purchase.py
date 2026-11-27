def main(text):
    import json,re
    text=str(text or '').strip()
    try:
        data=json.loads(text)
        if not isinstance(data,dict):data={}
    except Exception:data={}
    sku=str(data.get('sku') or (re.search(r'(ST-100|GW-200|CAM-300)',text,re.I).group(1) if re.search(r'(ST-100|GW-200|CAM-300)',text,re.I) else 'ST-100')).upper()
    amount=re.search(r'(?:数量|采购|购买)\s*[:：]?\s*(\d+)',text)
    budget=re.search(r'预算\s*[:：]?\s*(\d+(?:\.\d+)?)',text)
    quantity=int(data.get('quantity') or (amount.group(1) if amount else 10))
    ceiling=float(data.get('budget') or (budget.group(1) if budget else 8000))
    if quantity<1 or quantity>10000 or ceiling<0:raise ValueError('数量或预算无效')
    return {'sku':sku,'quantity':quantity,'budget':ceiling,'assumptions':[] if amount or data.get('quantity') else ['未提供数量，演示按10套测算'],'source':'用户输入的规则提取；默认值会明确标记'}
