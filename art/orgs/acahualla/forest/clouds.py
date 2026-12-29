"""天上的云团，用风情街那套（art/orgs/volcano/street/clouds.py）算。写 out/orgs/acahualla/forest/cloud_bank.bin 和 .json。用法：art/r.sh …/clouds.py"""
import importlib.util, pathlib
H = pathlib.Path(__file__).resolve(); _ = importlib.util.spec_from_file_location('c', H.parents[2] / 'volcano/street/clouds.py'); c = importlib.util.module_from_spec(_); _.loader.exec_module(c); c.OUT = H.parents[4] / 'out/orgs/acahualla/forest'
# x、y、底多高、半宽、多高、几团（千米）；画面上的横坐标是 720+1247*x/y，高是 250-1247*z/y
c.save('bank', c.cumulus(7, [(3.5, 10, .42, 1.7, 1.30, 110), (2.2, 10.6, .40, 1.1, .85, 60), (5.3, 10.6, .42, 1.2, 1.0, 60), (.7, 12, .36, 1.5, .42, 44), (-3.0, 11.6, .36, 1.7, .46, 50), (-5.4, 10.8, .38, 1.2, .80, 50), (-1.2, 12.4, .34, 1.2, .30, 30), (-6.6, 11, .36, 1.0, .6, 30), (6.8, 11, .36, 1.1, .7, 34), (.2, 9.4, 1.62, .8, .20, 24), (-1.6, 9.2, 1.42, .55, .14, 16)]), [(-7.8, 8.0, .12), (7.8, 13.6, 2.15)], (460, 150, 120), .10, None)
