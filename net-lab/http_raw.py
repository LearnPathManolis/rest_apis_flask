import socket
with socket.create_connection(("127.0.0.1", 5000)) as c:
    c.sendall(b"GET /api/v1/users HTTP/1.1\r\nHost: localhost\r\nConnection: close\r\n\r\n")
    print(c.recv(65536).decode())