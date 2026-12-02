import robot_resources as r, cv2, numpy as np, base64
c=r.camera('top'); im=cv2.imdecode(np.frombuffer(base64.b64decode(c['jpeg_base64']),np.uint8),1)
im=im[430:530,835:945]
print('data:image/jpeg;base64,'+base64.b64encode(cv2.imencode('.jpg',im,[cv2.IMWRITE_JPEG_QUALITY,65])[1]).decode())