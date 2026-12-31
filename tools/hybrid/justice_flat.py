"""The Palace of Justice's front from one head-on photograph, 30 pixels a metre, u southwards from the middle. Trees hide the
north wing and the south wing's ground floor: clean bays are put together from the one clear bay, and the north end mirrors the south."""
import numpy as np
from PIL import Image
import atlas
D = atlas.photos('justice'); S, H, U = 30, 47.0, 64.5
K, X0, Y0 = 43.3, 2916.5, 2612      # the photograph: pixels a metre, the middle, the ground

a = np.array(Image.open(D/'front.jpg').convert('RGB'))
for x in (2266, 2420, 3472, 3606, 3908):      # lamp and tram poles
    a[1900:2600, x-9:x+10] = a[1900:2600, x-30:x-11]
for x0, x1 in ((2748, 2848), (2996, 3096)):      # banners beside the middle door
    a[2462:2566, x0:x1] = a[2352:2456, x0:x1]
s = a.astype(int); sky = (s[..., 2] > s[..., 0]+28) & (s[..., 2] > 130); a[sky] = (176, 168, 150)
crop = Image.fromarray(a[int(Y0-H*K):Y0, int(X0-U*K):int(X0+U*K)])
sheet = np.array(crop.resize((int(2*U*S), int(H*S)), Image.LANCZOS))
# one clean bay of the south wing: the column's strip, half a window, mirrored; ground and basement windows pasted in
bay = np.concatenate([a[:, 4081:4128], a[:, 4107:4153]], 1); bay = np.concatenate([bay, bay[:, ::-1]], 1)
for y0, y1, x0, x1 in ((2322, 2443, 3967, 4035), (2526, 2587, 4158, 4214)):
    w = a[y0:y1, x0:x1]; c = bay.shape[1]//2-w.shape[1]//2; bay[y0:y1, c:c+w.shape[1]] = w
bay = np.array(Image.fromarray(bay[int(Y0-H*K):Y0]).resize((int(round(bay.shape[1]*S/K)), int(H*S)), Image.LANCZOS))
def strip(u0, u1, h1, first):
    """bays from the column at u = first, between u0 and u1, up to h1"""
    y = int((H-h1)*S)
    for x in range(int((U+u0)*S), int((U+u1)*S)):
        sheet[y:, x] = bay[y:, int(x-(U+first)*S) % bay.shape[1]]
strip(24.1, 52.4, 23.0, 26.73); strip(52.4, U, 13.0, 52.4)
n = int((U-24.1)*S); sheet[:, :n] = sheet[:, -n:][:, ::-1]
Image.fromarray((sheet*.86).astype(np.uint8)).save(   # the photo is sunlit; the city lights it again
    D/'front_flat.png')
