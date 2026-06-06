import socket
import datetime
import urllib.request
import xml.etree.ElementTree as ET

XOR_KEY = 0x55

def xor_crypt(data: bytes) -> bytes:
    return bytes(b ^ XOR_KEY for b in data)

def get_currencies():
    url = 'https://www.cbr.ru/scripts/XML_daily.asp'
    try:
        with urllib.request.urlopen(url) as f:
            tree = ET.parse(f)
        root = tree.getroot()
    except Exception:
        return None

    currencies = {'RUB': {'name': 'Российский рубль', 'rate': 1.0}}
    for valute in root.findall('Valute'):
        code = valute.find('CharCode').text
        name = valute.find('Name').text
        nominal = int(valute.find('Nominal').text)
        value = float(valute.find('Value').text.replace(',', '.'))
        rate = value / nominal
        currencies[code] = {'name': name, 'rate': rate}
    return currencies

def get_usd_rate():
    currencies = get_currencies()
    if currencies and 'USD' in currencies:
        rate = currencies['USD']['rate']
        return f"1 USD = {rate:.2f} RUB"
    else:
        return "Не удалось получить курс доллара"

def handle_command(cmd: str) -> str:
    cmd = cmd.strip().upper()
    if cmd in ('/TIME', 'TIME'):
        return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    elif cmd in ('/USD', 'USD', 'ДОЛЛАР'):
        return get_usd_rate()
    elif cmd in ('/EXIT', 'EXIT'):
        return "До свидания!"
    else:
        return "Неизвестная команда. Доступные: TIME, USD, EXIT"

def main():
    HOST = 'localhost'
    PORT = 7777
    TIMEOUT = 60

    server = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    server.bind((HOST, PORT))
    server.settimeout(TIMEOUT)
    print(f"UDP-сервер запущен на {HOST}:{PORT}, таймаут {TIMEOUT} сек")

    while True:
        try:
            print("\nОжидание сообщения...")
            data, addr = server.recvfrom(1024)
            decrypted = xor_crypt(data)
            message = decrypted.decode('utf-8')
            print(f"Получено от {addr}: {message}")

            reply = handle_command(message)
            print(f"Ответ: {reply}")

            encrypted_reply = xor_crypt(reply.encode('utf-8'))
            server.sendto(encrypted_reply, addr)

        except socket.timeout:
            print(f"Таймаут {TIMEOUT} сек, продолжаю ожидание...")
            continue
        except KeyboardInterrupt:
            print("\nСервер остановлен.")
            break
        except Exception as e:
            print(f"Ошибка: {e}")
            continue

    server.close()

if __name__ == '__main__':
    main()