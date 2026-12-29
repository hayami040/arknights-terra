import numpy as np, cv2
W = np.load('out/terra_world_d.npz'); G = np.load('out/near/higashi/ground.npz'); H = G['H']; r = float(G['res']); X0, Y0 = float(G['X0']), float(G['Y0']); V = float(G['V']); h, w = H.shape
xx, yy = np.meshgrid(X0 + (np.arange(w) + .5) * r, Y0 + (np.arange(h) + .5) * r); q = cv2.remap(W['H'], ((xx - 30) / .4 - .5).astype('f'), (yy / .4 - .5).astype('f'), 1); q = cv2.GaussianBlur(q, (0, 0), 1. / r); d = cv2.GaussianBlur(H, (0, 0), .5 / r) / V - q; o = G['own'] > .5
print('本国比远景高出（远景单位）：中位 %.2f，99%% %.2f，最大 %.2f' % (np.median(d[o]), np.percentile(d[o], 99), d[o].max())); i = np.unravel_index(np.argmax(np.where(o, d, -9)), d.shape); print('最高处', xx[i], yy[i])
