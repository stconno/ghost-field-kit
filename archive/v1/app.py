from flask import Flask, render_template, jsonify
import psutil, socket, os
app=Flask(__name__)
@app.get('/')
def home(): return render_template('index.html')
@app.get('/api/status')
def status():
 m=psutil.virtual_memory(); d=psutil.disk_usage(os.path.abspath('.'))
 return jsonify(host=socket.gethostname(),cpu=psutil.cpu_percent(),memory=m.percent,storage=d.percent,ram=round(m.total/1024**3,1),temperature=None)
if __name__=='__main__': app.run(host='0.0.0.0',port=3000,debug=False)
