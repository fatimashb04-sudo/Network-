# First Project for Computer Networks

TCP Stream Framing - Phase 1

This project is about socket programming in Python. The goal is to fix the problem of receiving two separate messages over a TCP connection.

## 1. The main problem with the initial code

The client uses `sendall()` twice, but the server uses `recv(1024)` only once. TCP is a byte-stream protocol, so it does not preserve message boundaries. The server cannot tell where each message starts or ends just by calling `recv()`.

There are two main problems:

- Sticky messages: two messages may stick together. For example, `hello1` and `hello2` may be received as `hello1hello2`.
- Fragmentation: a long message may be received in smaller parts. `recv(1024)` reads at most 1024 bytes, not necessarily a complete message.

This is normal TCP behavior, not a failure of the protocol.

## 2. Solution

The solution is to add a 5-byte header before each message. This method is called length-prefixed framing. Each frame contains a header and a payload:

| Field | Size | Description |
| --- | --- | --- |
| Type | 1 byte | The value is 1 for a text message. |
| Length | 4 bytes | The length of the payload in bytes. |
| Payload | Variable | The actual message encoded in UTF-8. |

The header uses the `!BI` format in the `struct` module. `!` means network byte order (big-endian), `B` is a 1-byte unsigned integer, and `I` is a 4-byte unsigned integer. `struct.calcsize("!BI")` returns 5.

### Client

First, the `send_message()` function converts the text to bytes using UTF-8. Then it calculates the length of these bytes and creates the header with `struct.pack()`. Finally, it sends the header and payload together using `sendall()`. The client still sends two messages, just like the initial code.

The length must be calculated after encoding because the number of characters is not always equal to the number of bytes. For example, the Persian word `سلام` has four characters but takes eight bytes in UTF-8.

### The recv_exact() function

A single `recv(n)` call may return fewer than `n` bytes. The `recv_exact()` function uses a while loop to receive the missing bytes until the requested amount is complete. For example, if the server needs five bytes and receives two, the next call requests only the remaining three bytes.

If `recv()` returns empty bytes (`b""`), the connection has closed. The function returns `None` so the server can stop reading instead of staying in the loop.

### Server

First, the server reads the complete 5-byte header with `recv_exact()`. Then it uses `struct.unpack()` to extract the message type and payload length. After that, it reads exactly that number of bytes with `recv_exact()`. Finally, it decodes the complete payload and prints the message.

The server repeats these steps for every message until the client closes the connection. Each message is printed separately.

## 3. How to run

Python 3 is required. The `socket` and `struct` modules are part of Python, so no extra libraries are needed.

Open the project folder in a terminal and start the server:

```bash
python server.py
```

Open a second terminal in the same folder and start the client:

```bash
python client.py
```

Enter `hello` when the client asks for a message. The server should print two separate message lines, followed by the closing notification:

```text
hello1
hello2
Connection closed.
```

Both programs run on the same computer using IP address `127.0.0.1` and port `9001`. If the `python` command does not work, try `python3`.

## 4. How to test

| Test | Expected result |
| --- | --- |
| Enter `hello`. | `hello1` and `hello2` appear on separate lines. |
| Temporarily add `time.sleep(1)` on the server after accepting the client (and `import time`). | Both messages are still printed separately. Remove the delay after testing. |
| Enter a string of 3000 characters. | Both complete messages are printed, including their final digits. |
| Enter a Persian word such as `سلام`. | `سلام1` and `سلام2` are printed correctly. |
| Let the client finish. | The server closes without an error. |

Restart the server before each test because this phase handles one client connection at a time.
