import http.server, json, sys
DATA=open(sys.argv[1],'rb').read()
class H(http.server.BaseHTTPRequestHandler):
    def _h(self,code=200,ct='application/json'):
        self.send_response(code); self.send_header('Content-Type',ct); self.send_header('Access-Control-Allow-Origin','*'); self.send_header('Access-Control-Allow-Headers','Content-Type'); self.end_headers()
    def do_OPTIONS(self): self._h(204)
    def do_GET(self):
        self._h(); self.wfile.write(DATA if 'products' in self.path else b'{"ok":true}')
    def do_POST(self):
        self.rfile.read(int(self.headers.get('Content-Length',0))); self._h(); self.wfile.write(b'{"ok":true,"lead_id":1,"profile_token":"AKAN-TEST-0001"}')
    def log_message(self,*a): pass
http.server.HTTPServer(('127.0.0.1',8090),H).serve_forever()
