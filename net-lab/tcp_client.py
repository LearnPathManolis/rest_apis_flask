import socket
with socket.create_connection(("127.0.0.1", 9000)) as c:
    for msg in [b"hello", b"world"]:
        c.sendall(msg)
        print(c.recv(1024))