import socket, ssl, sys
host = sys.argv[1] if len(sys.argv) > 1 else "vercel.com"
ctx = ssl.create_default_context()
with socket.create_connection((host, 443)) as raw, ctx.wrap_socket(raw, server_hostname=host) as s:
    cert = s.getpeercert()
    print("TLS:", s.version(), "| cipher:", s.cipher()[0])
    print("subject:", dict(x[0] for x in cert["subject"]))
    print("issuer:", dict(x[0] for x in cert["issuer"]))
    print("valid until:", cert["notAfter"])
    print("names:", [v for k, v in cert["subjectAltName"]][:5])