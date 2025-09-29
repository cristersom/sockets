# client.py
import socket
from tqdm import tqdm

# --- Configurações ---
SERVER_HOST = '127.0.0.1'  # Mude para o IP do servidor se estiver em outra máquina
TCP_PORT = 65432
UDP_PORT = 65433
FILENAME = 'recebido.mp4' # Nome do arquivo a ser salvo
BUFFER_SIZE = 4096

def run_tcp_client():
    """Executa o cliente TCP para receber o arquivo."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        print(f"[TCP] Conectando a {SERVER_HOST}:{TCP_PORT}...")
        s.connect((SERVER_HOST, TCP_PORT))
        print("[TCP] Conectado.")

        # Recebe o tamanho do arquivo
        filesize = int(s.recv(BUFFER_SIZE).decode())
        # Confirma para o servidor que pode começar a enviar
        s.send(b'start')

        print(f"[TCP] Recebendo arquivo de {filesize} bytes...")
        
        # Barra de progresso
        progress = tqdm(range(filesize), f"Recebendo via TCP", unit="B", unit_scale=True, unit_divisor=1024)
        
        with open(FILENAME, 'wb') as f:
            bytes_received = 0
            while bytes_received < filesize:
                bytes_read = s.recv(BUFFER_SIZE)
                if not bytes_read:
                    break
                f.write(bytes_read)
                bytes_received += len(bytes_read)
                progress.update(len(bytes_read))
        
        # Recebe o tempo de transferência medido pelo servidor
        duration = s.recv(BUFFER_SIZE).decode()
        print(f"\n[TCP] Arquivo recebido com sucesso!")
        print(f"Tempo de transferência (medido pelo servidor): {float(duration):.4f} segundos.")

def run_udp_client():
    """Executa o cliente UDP para receber o arquivo."""
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        # Envia uma mensagem inicial para o servidor saber nosso endereço
        s.sendto(b'start', (SERVER_HOST, UDP_PORT))
        
        # Recebe o tamanho do arquivo
        filesize, _ = s.recvfrom(BUFFER_SIZE)
        filesize = int(filesize.decode())
        
        print(f"[UDP] Recebendo arquivo de {filesize} bytes...")
        
        progress = tqdm(range(filesize), f"Recebendo via UDP", unit="B", unit_scale=True, unit_divisor=1024)
        
        with open(FILENAME, 'wb') as f:
            bytes_received = 0
            while bytes_received < filesize:
                bytes_read, _ = s.recvfrom(BUFFER_SIZE)
                if bytes_read == b'EOF':
                    break
                f.write(bytes_read)
                bytes_received += len(bytes_read)
                progress.update(len(bytes_read))

        # Recebe o tempo de transferência
        duration, _ = s.recvfrom(BUFFER_SIZE)
        print(f"\n[UDP] Arquivo recebido com sucesso!")
        print(f"Tempo de transferência (medido pelo servidor): {float(duration):.4f} segundos.")
        print("[UDP] Atenção: A integridade do arquivo não é garantida com UDP.")


if __name__ == "__main__":
    choice = input("Escolha o protocolo de transmissão:\n1. TCP\n2. UDP\nSua escolha: ")
    if choice == '1':
        run_tcp_client()
    elif choice == '2':
        run_udp_client()
    else:
        print("Escolha inválida.")