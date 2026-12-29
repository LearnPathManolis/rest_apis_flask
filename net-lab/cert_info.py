import socket, ssl, sys
# to use it: python net-lab/cert_info.py [host] [port] [certificate to trust]
host = sys.argv[1] if len(sys.argv) > 1 else "vercel.com"
port = int(sys.argv[2]) if len(sys.argv) > 2 else 443
ctx = ssl.create_default_context()
if len(sys.argv) > 3:
    ctx.load_verify_locations(sys.argv[3])   # for my self-signed certificate
with socket.create_connection((host, port)) as raw, ctx.wrap_socket(raw, server_hostname=host) as s:
    cert = s.getpeercert()
    print("TLS:", s.version(), "| cipher:", s.cipher()[0])
    print("subject:", dict(x[0] for x in cert["subject"]))
    print("issuer:", dict(x[0] for x in cert["issuer"]))
    print("valid until:", cert["notAfter"])
    print("names:", [v for k, v in cert["subjectAltName"]][:5])