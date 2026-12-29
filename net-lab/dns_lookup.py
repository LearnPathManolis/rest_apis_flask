import socket, sys
host = sys.argv[1] if len(sys.argv) > 1 else "myapi.test"
for family, _, _, _, addr in socket.getaddrinfo(host, 443, proto=socket.IPPROTO_TCP):
    print("IPv6" if family == socket.AF_INET6 else "IPv4", addr[0])