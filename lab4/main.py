"""Создаёт одну учебную SMTP-сессию на 127.0.0.1:2525."""

from concurrent.futures import ThreadPoolExecutor
from smtplib import SMTP
from socket import create_server

HOST = "127.0.0.1"
PORT = 2525
TIMEOUT = 5
SENDER = "sender@example.test"
RECIPIENT = "recipient@example.test"
MESSAGE = (
    f"From: {SENDER}\r\n"
    f"To: {RECIPIENT}\r\n"
    "Subject: Lab 4 SMTP\r\n"
    "\r\n"
    "Local SMTP test message.\r\n"
)


def receive_message(listener):
    connection, _ = listener.accept()
    with connection, connection.makefile("rwb", buffering=0) as stream:
        connection.settimeout(TIMEOUT)
        stream.write(b"220 lab4.test SMTP ready\r\n")
        replies = {
            b"EHLO": b"250 lab4.test\r\n",
            b"MAIL": b"250 Sender OK\r\n",
            b"RCPT": b"250 Recipient OK\r\n",
        }
        message = None

        while line := stream.readline():
            command = line.partition(b" ")[0].strip().upper()
            if command == b"DATA":
                stream.write(b"354 End data with <CRLF>.<CRLF>\r\n")
                lines = []
                while data_line := stream.readline():
                    if data_line == b".\r\n":
                        break
                    lines.append(data_line)
                else:
                    raise RuntimeError("Соединение закрыто до конца DATA.")
                message = b"".join(lines)
                stream.write(b"250 Test message accepted\r\n")
            elif command == b"QUIT":
                stream.write(b"221 Closing connection\r\n")
                return message
            else:
                stream.write(replies.get(command, b"500 Unsupported command\r\n"))
    raise RuntimeError("SMTP-сессия завершилась без QUIT.")


def main():
    with create_server((HOST, PORT)) as listener, ThreadPoolExecutor(max_workers=1) as pool:
        listener.settimeout(TIMEOUT)
        received = pool.submit(receive_message, listener)
        with SMTP(HOST, PORT, local_hostname="client.lab4.test", timeout=TIMEOUT) as client:
            client.sendmail(SENDER, [RECIPIENT], MESSAGE)
        if received.result() != MESSAGE.encode("ascii"):
            raise RuntimeError("Тестовое письмо не совпало с полученными данными.")
    print(f"SMTP-сессия на {HOST}:{PORT} завершена. Тестовое письмо принято.")


if __name__ == "__main__":
    main()
