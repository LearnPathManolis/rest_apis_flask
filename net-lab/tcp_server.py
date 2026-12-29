import socket
with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:   # SOCK_STREAM = TCP
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(("127.0.0.1", 9000))
    s.listen()
    print("listening on 9000")
    while True:
        conn, addr = s.accept()            # the handshake happened here
        with conn:
            print("connection from", addr)  # addr = client IP + a random port
            while data := conn.recv(1024):
                conn.sendall(b"echo: " + data)