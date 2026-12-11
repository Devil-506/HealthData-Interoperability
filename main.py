from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import json,uuid,threading

def validate(resource):
    if not isinstance(resource,dict):raise ValueError('Expected object')
    kind=resource.get('resourceType')
    if kind=='Patient':
        if not isinstance(resource.get('name'),list) or not resource['name']:raise ValueError('Patient name required for this demo')
    elif kind=='Observation':
        if resource.get('status') not in ('registered','preliminary','final','amended','corrected','cancelled','entered-in-error','unknown'):raise ValueError('Invalid status')
        if not isinstance(resource.get('code'),dict) or not resource['code']:raise ValueError('Observation code required')
        subject=resource.get('subject');ref=subject.get('reference','') if isinstance(subject,dict) else ''
        if not isinstance(ref,str) or not ref.startswith('Patient/') or len(ref.split('/'))!=2 or not ref.split('/')[1]:raise ValueError('Patient reference required')
    else:raise ValueError('Unsupported resource type')
    return kind
class Store:
    def __init__(self):self.items={};self.lock=threading.Lock()
    def create(self,r):
        kind=validate(r)
        with self.lock:
            if kind=='Observation' and r['subject']['reference'] not in self.items:raise ValueError('Unknown patient')
            record={**r,'id':str(uuid.uuid4())};self.items[kind+'/'+record['id']]=record;return record
    def get(self,path):
        with self.lock:return self.items.get(path)
    def search(self,kind):
        with self.lock:entries=[{'resource':r} for k,r in self.items.items() if k.startswith(kind+'/')]
        return {'resourceType':'Bundle','type':'searchset','total':len(entries),'entry':entries}
store=Store()
class Handler(BaseHTTPRequestHandler):
    def respond(self,status,data):
        b=json.dumps(data).encode();self.send_response(status);self.send_header('Content-Type','application/fhir+json');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
    def error(self,status,msg):self.respond(status,{'resourceType':'OperationOutcome','issue':[{'severity':'error','code':'invalid' if status==400 else 'not-found','diagnostics':msg}]})
    def do_GET(self):
        if self.path in ('/Patient','/Observation'):self.respond(200,store.search(self.path[1:]));return
        r=store.get(self.path.lstrip('/'));self.respond(200,r) if r else self.error(404,'Resource not found')
    def do_POST(self):
        try:
            n=int(self.headers.get('Content-Length','0'))
            if not 0<n<=65536:raise ValueError('Invalid body size')
            r=json.loads(self.rfile.read(n));kind=validate(r)
            if self.path!='/'+kind:raise ValueError('Resource type and route differ')
            self.respond(201,store.create(r))
        except (ValueError,TypeError,KeyError) as e:self.error(400,str(e))
if __name__=='__main__':
    print('Synthetic-data demo: http://127.0.0.1:8000',flush=True);ThreadingHTTPServer(('127.0.0.1',8000),Handler).serve_forever()
