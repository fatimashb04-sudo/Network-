import socket
import struct


def send_message(sock, message):
    # Encode the text before calculating its length in bytes.
    data = message.encode("utf-8")
    length = len(data)

    # Header: Type (1 byte) + Length (4 bytes, network byte order).
    header = struct.pack("!BI", 1, length)

    # Send the header followed by the payload.
    sock.sendall(header + data)


with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client_socket:
    client_socket.connect(("127.0.0.1", 9001))
    message = input("Enter a message to send: ")

    send_message(client_socket, message + "1")
    send_message(client_socket, message + "2")
