import socket
import struct


def recv_exact(conn, n):
    # Keep reading until exactly n bytes have been received.
    data = bytearray()

    while len(data) < n:
        # Request only the missing bytes to avoid reading the next frame.
        chunk = conn.recv(n - len(data))

        # An empty result means the connection has been closed.
        if not chunk:
            return None

        data.extend(chunk)

    return bytes(data)


# Header: Type (1 byte) + Length (4 bytes, network byte order).
HEADER_FORMAT = "!BI"
HEADER_SIZE = struct.calcsize(HEADER_FORMAT)

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_socket:
    # Allow the server to be restarted quickly during testing.
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_socket.bind(("127.0.0.1", 9001))
    print(server_socket.getsockname())
    server_socket.listen()

    conn, addr = server_socket.accept()

    with conn:
        print("Client connected:", addr)

        while True:
            # Read the complete 5-byte header first.
            header = recv_exact(conn, HEADER_SIZE)
            if header is None:
                break

            message_type, length = struct.unpack(HEADER_FORMAT, header)

            # Read exactly the payload length given by the header.
            data = recv_exact(conn, length)
            if data is None:
                break

            # Decode only after the complete payload has arrived.
            message = data.decode("utf-8")
            print(message)

print("Connection closed.")
