from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import copy
import json
import uuid
import threading

def validate(resource):
    if not isinstance(resource,dict):raise ValueError('Expected object')
    kind=resource.get('resourceType')
    if kind=='Patient':
        if not isinstance(resource.get('name'),list) or not resource['name'] or not all(isinstance(n,dict) for n in resource['name']):
            raise ValueError('Patient name required for this demo')
    elif kind=='Observation':
        if resource.get('status') not in ('registered','preliminary','final','amended','corrected','cancelled','entered-in-error','unknown'):raise ValueError('Invalid status')
        if not isinstance(resource.get('code'),dict) or not resource['code']:raise ValueError('Observation code required')
        subject=resource.get('subject')
        ref=subject.get('reference','') if isinstance(subject,dict) else ''
        if not isinstance(ref,str) or not ref.startswith('Patient/') or len(ref.split('/'))!=2 or not ref.split('/')[1]:raise ValueError('Patient reference required')
    else:raise ValueError('Unsupported resource type')
    return kind

class Store:
    def __init__(self,max_records=1000):
        if max_records<1:raise ValueError('Invalid capacity')
        self.items={};self.lock=threading.Lock();self.max_records=max_records
    def create(self,r):
        kind=validate(r)
        record=copy.deepcopy(r)
        # Validate the entire object before committing; 1e309 parses as infinity.
        json.dumps(record,allow_nan=False)
        with self.lock:
            if len(self.items)>=self.max_records:raise ValueError('Demo store is full')
            if kind=='Observation' and record['subject']['reference'] not in self.items:raise ValueError('Unknown patient')
            record['id']=str(uuid.uuid4())
            self.items[kind+'/'+record['id']]=record
            return copy.deepcopy(record)
    def get(self,path):
        with self.lock:return copy.deepcopy(self.items.get(path))
    def search(self,kind):
        with self.lock:entries=[{'resource':copy.deepcopy(r)} for k,r in self.items.items() if k.startswith(kind+'/')]
        return {'resourceType':'Bundle','type':'searchset','total':len(entries),'entry':entries}

store=Store()
def reject_constant(value):
    raise ValueError('Non-finite JSON number')

def finite_float(value):
    import math
    number=float(value)
    if not math.isfinite(number):raise ValueError('Non-finite JSON number')
    return number

def unique_object(pairs):
    result={}
    for key,value in pairs:
        if key in result:raise ValueError('Duplicate JSON field')
        result[key]=value
    return result

class Handler(BaseHTTPRequestHandler):
    timeout=5
    def respond(self,status,data):
        b=json.dumps(data,allow_nan=False).encode()
        self.send_response(status)
        self.send_header('Content-Type','application/fhir+json')
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Content-Length',str(len(b)))
        self.end_headers()
        self.wfile.write(b)
    def error(self,status,msg):
        code={400:'invalid',404:'not-found',413:'too-long',415:'not-supported'}.get(status,'processing')
        self.respond(status,{'resourceType':'OperationOutcome','issue':[{'severity':'error','code':code,'diagnostics':msg}]})
    def do_GET(self):
        if self.path in ('/Patient','/Observation'):self.respond(200,store.search(self.path[1:]));return
        r=store.get(self.path.lstrip('/'))
        self.respond(200,r) if r else self.error(404,'Resource not found')
    def do_POST(self):
        try:
            if self.headers.get_content_type() not in ('application/json','application/fhir+json'):
                self.error(415,'JSON content type required');return
            n=int(self.headers.get('Content-Length','0'))
            if n>65536:self.error(413,'Body too large');return
            if n<=0:raise ValueError('Invalid body size')
            raw=self.rfile.read(n)
            if len(raw)!=n:raise ValueError('Incomplete body')
            r=json.loads(raw,parse_constant=reject_constant,parse_float=finite_float,object_pairs_hook=unique_object)
            kind=validate(r)
            if self.path!='/'+kind:raise ValueError('Resource type and route differ')
            self.respond(201,store.create(r))
        except (ValueError,TypeError,KeyError,RecursionError):self.error(400,'Invalid request or resource')
        except TimeoutError:self.close_connection=True

if __name__=='__main__':
    print('Synthetic-data demo: http://127.0.0.1:8000',flush=True)
    ThreadingHTTPServer(('127.0.0.1',8000),Handler).serve_forever()
