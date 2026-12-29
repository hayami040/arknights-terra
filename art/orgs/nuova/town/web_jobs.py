"""写 web.sh 要的单子：白天、天黑、立牌子的、牌子轮廓各一张，八家的灯各渲一小块。python3 web_jobs.py，web.sh 会自己叫。
BOX 是每家的灯照得到的范围（画面比例，左上右下），用小图量过再放宽一点；挪了楼要重量：整张各渲一遍小的，和没亮灯的那张比。w 开头是横窗，t 开头是竖窗。"""
import json, pathlib
W = pathlib.Path(__file__).resolve().parents[4] / 'out/orgs/nuova/town/web'; W.mkdir(parents=True, exist_ok=True)
BOX = {
    'wcourt': [0.03, 0.04, 0.64, 0.7],
    'wcity': [0.0, 0.118, 0.321, 0.616],
    'wvenice': [0.389, 0.11, 0.913, 0.878],
    'wwine': [0.129, 0.574, 0.498, 0.916],
    'westate': [0.104, 0.756, 0.393, 1.0],
    'wband': [0.187, 0.74, 0.524, 1.0],
    'wtailor': [0.329, 0.11, 0.817, 0.884],
    'wtruck': [0.022, 0.556, 0.245, 0.788],
    'tcourt': [0, 0.25, 0.7, 0.7],
    'tcity': [0.13, 0.06, 0.5, 0.35],
    'tvenice': [0.354, 0.341, 1.0, 0.772],
    'twine': [0.0, 0.569, 0.523, 0.81],
    'testate': [0.0, 0.746, 0.395, 0.9],
    'tband': [0.049, 0.733, 0.531, 0.964],
    'ttailor': [0.494, 0.299, 0.929, 0.794],
    'ttruck': [0.559, 0.216, 0.861, 0.359],
}
KEYS = 'court city venice wine estate band tailor truck'.split(); (W / 'boxes.json').write_text(json.dumps(BOX))
for m in 'wt':
    (W / f'{m}_day_jobs.json').write_text(json.dumps([{'out': f'{m}_day.png'}, {'out': f'{m}_day_signs.png', 'signs': True}, {'out': f'{m}_mask.png', 'mask': True, 'spp': 24}]))
    (W / f'{m}_night_jobs.json').write_text(json.dumps([{'out': f'{m}_night.png'}, {'out': f'{m}_night_signs.png', 'signs': True}] + [{'out': f'{m}_lit_{k}.png', 'lit': [k], 'crop': BOX[m + k]} for k in KEYS]))
