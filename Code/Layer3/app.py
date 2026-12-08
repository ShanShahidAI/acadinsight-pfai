"""Run this file from VS Code. Flask when installed; built-in HTTP fallback otherwise."""
import json, csv, io, sqlite3, mimetypes
from pathlib import Path
from urllib.parse import urlparse, parse_qs, unquote
from config import DATA, UI, PORT
import database as db
from prediction import Predictor
from analytics import recommendations, GRADE_TABLE

PAGES={'dashboard','students','academics','prediction','simulator','gpa','attendance','clustering','dataset','models','recommendations','reports'}

def initialize():
    db.init(); return Predictor()

def response(obj,status=200): return status,'application/json; charset=utf-8',json.dumps(obj,allow_nan=False).encode()
def file_response(root,relative):
    root=root.resolve(); path=(root/relative).resolve()
    if not path.is_relative_to(root) or not path.is_file(): return response({'error':'Not found'},404)
    return 200,mimetypes.guess_type(str(path))[0] or 'application/octet-stream',path.read_bytes()

def dispatch(method,url,payload,predictor):
    """One simple routing function shared by both server adapters."""
    path=urlparse(url).path; parts=path.strip('/').split('/')
    try:
        if method=='GET':
            if path=='/' or path.strip('/') in PAGES: return file_response(UI/'templates','base.html')
            if path.startswith('/static/'): return file_response(UI/'static',unquote(path[8:]))
            if path.startswith('/figures/'): return file_response(DATA/'figures',unquote(path[9:]))
            if path=='/api/health': return response({'status':'ok','models_loaded':True})
            if path=='/api/dataset': return file_response(DATA/'results','dataset_summary.json')
            if path=='/api/models': return response(predictor.info)
            if path=='/api/students': return response(db.list_students())
            if len(parts)==3 and parts[:2]==['api','students']: return response(db.details(int(parts[2])))
            if path=='/api/history': return response(db.history())
            if path=='/api/grading': return response(GRADE_TABLE)
            if path=='/api/export':
                out=io.StringIO(); writer=csv.writer(out); writer.writerow(['id','student','date','score','category','cluster'])
                for r in db.history(): writer.writerow([r['id'],r['student_name'] or 'Unlinked',r['created'],r['result']['score'],r['result']['category'],r['result']['cluster']])
                return 200,'text/csv; charset=utf-8',out.getvalue().encode('utf-8-sig')
            if path.startswith('/api/download/'):
                name=parts[-1]; allowed={'classification_results.csv','regression_results.csv','clustering_results.csv','classification_predictions.csv','regression_predictions.csv','cluster_assignments.csv'}
                if name in allowed: return file_response(DATA/('results' if name.endswith('_results.csv') else 'predictions'),name)
        if method=='POST':
            if path=='/api/predict':
                result=predictor.predict(payload['features']); result['recommendations']=recommendations(result)
                if payload.get('save'): result['id']=db.save_prediction(payload.get('student_id') or None,result)
                return response(result)
            if path=='/api/simulate':
                before=predictor.predict(payload['before']); after=predictor.predict(payload['after']); return response({'before':before,'after':after,'delta':round(after['score']-before['score'],2)})
            if len(parts)==2 and parts[0]=='api' and parts[1] in ('students','subjects','assessments','attendance'): return response({'id':db.write(parts[1],payload)})
        if method=='DELETE' and len(parts)==3 and parts[0]=='api': db.delete(parts[1],int(parts[2])); return response({'ok':True})
        return response({'error':'Not found'},404)
    except (ValueError,TypeError,KeyError,sqlite3.IntegrityError) as error: return response({'error':str(error)},400)

def run():
    predictor=initialize()
    print('[OK] ML models loaded\n[OK] Database connected\n[OK] Frontend initialized',flush=True)
    try:
        from flask import Flask, request, Response
    except ImportError:
        from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
        class Handler(BaseHTTPRequestHandler):
            def handle_request(self):
                try:
                    size=int(self.headers.get('Content-Length',0)); payload=json.loads(self.rfile.read(size)) if size else {}
                    status,mime,body=dispatch(self.command,self.path,payload,predictor)
                except (ValueError,TypeError): status,mime,body=response({'error':'Invalid JSON'},400)
                self.send_response(status); self.send_header('Content-Type',mime); self.send_header('Content-Length',str(len(body))); self.end_headers(); self.wfile.write(body)
            do_GET=do_POST=do_DELETE=handle_request
        server=ThreadingHTTPServer(('127.0.0.1',PORT),Handler)
        print(f'AcadInsight running (built-in local server): http://127.0.0.1:{PORT}',flush=True)
        try: server.serve_forever()
        except KeyboardInterrupt: pass
        finally: server.server_close()
    else:
        app=Flask(__name__,static_folder=None)
        @app.route('/',defaults={'path':''},methods=['GET','POST','DELETE'])
        @app.route('/<path:path>',methods=['GET','POST','DELETE'])
        def route(path):
            status,mime,body=dispatch(request.method,'/'+path,request.get_json(silent=True) or {},predictor)
            return Response(body,status=status,content_type=mime)
        print(f'AcadInsight running (Flask): http://127.0.0.1:{PORT}',flush=True)
        app.run(host='127.0.0.1',port=PORT,debug=False,use_reloader=False)

if __name__=='__main__': run()
