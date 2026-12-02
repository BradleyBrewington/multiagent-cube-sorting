import robot_resources as r,cv2,numpy as np,base64,json
out={}
for role in ['top','wrist']:
 c=r.camera(role);a=cv2.imdecode(np.frombuffer(base64.b64decode(c['jpeg_base64']),np.uint8),1)
 if role=='top': a=a[280:680,150:550]
 else: a=a[300:720,400:1100]
 a=cv2.resize(a,(200,160));out[role]='data:image/jpeg;base64,'+base64.b64encode(cv2.imencode('.jpg',a,[cv2.IMWRITE_JPEG_QUALITY,20])[1]).decode()
print(json.dumps(out))