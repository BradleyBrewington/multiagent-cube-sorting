import robot_resources as r, cv2, numpy as np, base64
c=r.camera('top')
im=cv2.imdecode(np.frombuffer(base64.b64decode(c['jpeg_base64']),np.uint8),1)
im=cv2.resize(im[420:555,825:955],None,fx=3,fy=3)
print('data:image/jpeg;base64,'+base64.b64encode(cv2.imencode('.jpg',im)[1]).decode())