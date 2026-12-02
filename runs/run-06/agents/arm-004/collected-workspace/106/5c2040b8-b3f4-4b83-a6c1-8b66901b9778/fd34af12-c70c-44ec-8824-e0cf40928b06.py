import robot_resources as r,cv2,numpy as np,base64
c=r.camera('top'); im=cv2.imdecode(np.frombuffer(base64.b64decode(c['jpeg_base64']),np.uint8),1)
h,w=im.shape[:2];im=im[int(380*h/720):int(570*h/720),int(360*w/1280):int(970*w/1280)]
im=cv2.resize(im,(366,114))
print('data:image/jpeg;base64,'+base64.b64encode(cv2.imencode('.jpg',im,[cv2.IMWRITE_JPEG_QUALITY,45])[1]).decode())
