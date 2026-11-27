"""Generate editable GoView assets from explicitly fictional demo records."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / 'app/yudao-ui-go-view/public/templates'

def request_params():
    return {'Body': {'form-data': {}, 'x-www-form-urlencoded': {}, 'json': '', 'xml': ''}, 'Header': {}, 'Params': {}}

def component(key, category, package, x, y, w, h, option):
    return {
        'id': f'{key}-{x}-{y}', 'key': key, 'isGroup': False,
        'chartConfig': {'key': key, 'chartKey': 'V' + key, 'conKey': 'VC' + key, 'title': key,
                        'category': category, 'categoryName': category, 'package': package,
                        'chartFrame': 'echarts' if package == 'Charts' else 'common', 'image': ''},
        'attr': {'x': x, 'y': y, 'w': w, 'h': h, 'offsetX': 0, 'offsetY': 0, 'zIndex': -1},
        'styles': {'filterShow': False, 'hueRotate': 0, 'saturate': 1, 'contrast': 1, 'brightness': 1,
                   'opacity': 1, 'rotateZ': 0, 'rotateX': 0, 'rotateY': 0, 'skewX': 0, 'skewY': 0,
                   'blendMode': 'normal', 'animations': [], 'animationsOpen': False, 'styleEnhance': ''},
        'preview': {'overFlowHidden': False}, 'status': {'lock': False, 'hide': False},
        'request': {'requestDataType': 0, 'requestHttpType': 'get', 'requestUrl': '',
                    'requestIntervalUnit': 'second', 'requestContentType': 0, 'requestParamsBodyType': 'none',
                    'requestSQLContent': {'sql': ''}, 'requestParams': request_params()},
        'events': {'baseEvent': {}, 'advancedEvents': {}, 'interactEvents': []}, 'option': option
    }

def text(value, x, y, w, h, size=22, color='#cbd5e1'):
    return component('TextCommon', 'Texts', 'Informations', x, y, w, h, {
        'dataset': str(value), 'fontSize': size, 'fontColor': color, 'paddingX': 8, 'paddingY': 4,
        'textAlign': 'left', 'fontWeight': 'bold' if size >= 28 else 'normal', 'borderWidth': 0,
        'borderColor': '#ffffff', 'borderRadius': 4, 'letterSpacing': 1,
        'writingMode': 'horizontal-tb', 'backgroundColor': '#00000000'
    })

def bar(title, source, dimensions, x, y, w, h, color):
    return component('BarCommon', 'Bars', 'Charts', x, y, w, h, {
        'title': {'text': title, 'textStyle': {'color': '#e2e8f0', 'fontSize': 21}, 'left': 12},
        'tooltip': {'show': True, 'trigger': 'axis'},
        'legend': {'show': True, 'top': 34, 'textStyle': {'color': '#94a3b8'}},
        'grid': {'left': 65, 'right': 25, 'top': 85, 'bottom': 45},
        'xAxis': {'type': 'category', 'boundaryGap': True, 'axisLabel': {'color': '#cbd5e1'}},
        'yAxis': {'type': 'value', 'axisLabel': {'color': '#94a3b8'}, 'splitLine': {'lineStyle': {'color': '#1e3550'}}},
        'dataset': {'dimensions': dimensions, 'source': source},
        'series': [{'type': 'bar', 'barMaxWidth': 32, 'itemStyle': {'color': c}} for c in [color, '#64748b'][:len(dimensions)-1]]
    })

def records():
    rows = []
    for month in range(6, 12):
        for index, category in enumerate(['办公数码', '品质生活', '文创礼赠', '园区设备']):
            count = 16 + month * 3 + index * 7
            rows.append({'no': f'DEMO-{month:02d}-{index+1:02d}', 'month': f'2026-{month:02d}',
                         'category': category, 'region': ['华东', '华南', '华北', '西部'][index],
                         'quantity': count, 'amount': count * [29900, 12900, 9900, 45900][index],
                         'status': '已完成' if (month+index)%3 else '进行中'})
    return rows

def design(kind):
    specs = {
        'operations': ('企业经营总览', '#38bdf8', ['合同金额', '交付项目', '服务客户', '履约率'], ['268.4 万', '128', '86', '92.4%']),
        'mall': ('商城运营分析', '#fb923c', ['累计成交', '演示订单', '商品类别', '复购率'], ['36.8 万', '1,286', '6', '38.6%']),
        'iot': ('园区设备监测', '#34d399', ['在线设备', '采集点位', '今日告警', '在线率'], ['240', '1,680', '6', '98.8%'])
    }
    name, color, labels, values = specs[kind]
    items = [text(name, 40, 24, 1050, 64, 36, '#f1f5f9'), text('虚构演示数据 · 可编辑图表 / 文字 / 数据 · 支持保存与预览', 40, 90, 1100, 35, 18, '#94a3b8')]
    for i, (label, value) in enumerate(zip(labels, values)):
        items += [text(label, 44 + 310*i, 154, 295, 36, 20), text(value, 44 + 310*i, 195, 295, 66, 40, color)]
    items += [bar('近六期趋势', [[f'{m}月', 20+m*3, 16+m*3] for m in range(6, 12)], ['月份', '本期', '同期'], 35, 300, 760, 385, color),
              bar('业务分布', [[k, v] for k, v in zip(['一组', '二组', '三组', '四组'], [42, 36, 28, 22])], ['分组', '数量'], 820, 300, 420, 385, color),
              text('统计口径：模板中的数据为展示用样本，并非业务实时统计。', 40, 710, 1150, 30, 16, '#94a3b8')]
    return {'editCanvasConfig': {'projectName': name, 'width': 1280, 'height': 760,
             'filterShow': False, 'hueRotate': 0, 'saturate': 1, 'contrast': 1, 'brightness': 1, 'opacity': 1,
             'rotateZ': 0, 'rotateX': 0, 'rotateY': 0, 'skewX': 0, 'skewY': 0, 'blendMode': 'normal',
             'background': '#071329', 'selectColor': True, 'chartThemeColor': 'dark',
             'chartThemeSetting': {}, 'previewScaleType': 'fit'},
            'requestGlobalConfig': {'requestOriginUrl': '', 'requestDataPond': [], 'requestInterval': 30,
                                    'requestIntervalUnit': 'second', 'requestParams': request_params()}, 'componentList': items}

def cover(kind):
    color, name = {'operations': ('#38bdf8', '企业经营总览'), 'mall': ('#fb923c', '商城运营分析'), 'iot': ('#34d399', '园区设备监测')}[kind]
    bars = ''.join(f'<rect x="{40+i*40}" y="{195-v}" width="22" height="{v}" fill="{color}" rx="3"/>' for i, v in enumerate([35, 56, 68, 53, 85, 98]))
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 480 270"><rect width="480" height="270" rx="12" fill="#071329"/><text x="28" y="42" fill="#e2e8f0" font-size="23" font-family="Microsoft YaHei,sans-serif">{name}</text><text x="28" y="70" fill="#94a3b8" font-size="12">DEMO · EDITABLE DASHBOARD</text><path d="M28 210H300" stroke="#334155"/>{bars}<circle cx="385" cy="156" r="50" fill="none" stroke="#1e3550" stroke-width="14"/><circle cx="385" cy="156" r="50" fill="none" stroke="{color}" stroke-width="14" stroke-dasharray="235 80"/><text x="350" y="163" fill="#e2e8f0" font-size="20">92.4%</text><text x="28" y="248" fill="#94a3b8" font-size="12">虚构演示数据 · 图表与文字可编辑</text></svg>'

if __name__ == '__main__':
    TARGET.mkdir(parents=True, exist_ok=True)
    for kind in ['operations', 'mall', 'iot']:
        (TARGET / f'{kind}.json').write_text(json.dumps(design(kind), ensure_ascii=False, indent=2), 'utf8')
        (TARGET / f'{kind}.svg').write_text(cover(kind), 'utf8')
    print('Three editable report templates generated.')
