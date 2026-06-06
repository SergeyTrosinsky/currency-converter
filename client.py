import socket

XOR_KEY = 0x55

def xor_crypt(data: bytes) -> bytes:
    return bytes(b ^ XOR_KEY for b in data)

def main():
    HOST = 'localhost'
    PORT = 7777
    TIMEOUT = 10

    client = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    client.settimeout(TIMEOUT)

    print("Клиент запущен. Введите команду (TIME, USD, EXIT):")
    while True:
        msg = input("> ").strip()
        if not msg:
            continue
        if msg.upper() == 'EXIT':
            print("Завершение работы.")
            break

        encrypted = xor_crypt(msg.encode('utf-8'))
        client.sendto(encrypted, (HOST, PORT))

        try:
            data, _ = client.recvfrom(1024)
            decrypted = xor_crypt(data)
            response = decrypted.decode('utf-8')
            print(f"Ответ: {response}")
        except socket.timeout:
            print("Таймаут: сервер не ответил.")
        except Exception as e:
            print(f"Ошибка: {e}")

    client.close()

if __name__ == '__main__':
    main()