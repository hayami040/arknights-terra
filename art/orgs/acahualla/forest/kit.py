"""料子和攒面的小工具，直接用新沃尔西尼那套（art/orgs/nuova/town/kit.py）。"""
import importlib.util, pathlib
_ = importlib.util.spec_from_file_location('nuova_kit', pathlib.Path(__file__).resolve().parents[2] / 'nuova/town/kit.py'); _K = importlib.util.module_from_spec(_); _.loader.exec_module(_K); G, N, lin = _K.G, _K.N, _K.lin
