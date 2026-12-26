"""Transport a single guest action batch. No score or DOM in the response."""

import http.client
import json
import sys

from rca.roster import PORT

slot, seat, rd, actions = sys.argv[1:]
req = dict(slot=slot, seat=seat, round=int(rd), batch=json.loads(actions))
conn = http.client.HTTPConnection("127.0.0.1", PORT + 1, timeout=50)
conn.request("POST", "/step", json.dumps(req), {"Content-Type": "application/json"})
r = conn.getresponse()
if r.status != 200:
    raise SystemExit("Guest bridge error " + str(r.status))
print(r.read().decode())
