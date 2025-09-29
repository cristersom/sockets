import socket
from tqdm import tqdm

SERVER_HOST = '127.0.0.1'
TCP_PORT = 65432
UDP_PORT = 65433
FILENAME = 'recebido.mp4'
BUFFER_SIZE = 4096

def run_tcp_client():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        print(f"[TCP] Conectando a {SERVER_HOST}:{TCP_PORT}...")
        s.connect((SERVER_HOST, TCP_PORT))
        print("[TCP] Conectado.")

        filesize = int(s.recv(BUFFER_SIZE).decode())
        s.send(b'start')

        print(f"[TCP] Recebendo arquivo de {filesize} bytes...")
        progress = tqdm(range(filesize), f"Recebendo via TCP", unit="B", unit_scale=True, unit_divisor=1024)
        
        with open(FILENAME, 'wb') as f:
            bytes_received = 0
            while bytes_received < filesize:
                remaining = filesize - bytes_received
                chunk_size = min(BUFFER_SIZE, remaining)
                bytes_read = s.recv(chunk_size)
                
                if not bytes_read:
                    break
                
                f.write(bytes_read)
                bytes_received += len(bytes_read)
                progress.update(len(bytes_read))
        
        duration_data = s.recv(BUFFER_SIZE)
        duration = duration_data.decode()
        
        print(f"\n[TCP] Arquivo recebido com sucesso!")
        print(f"Tempo de transferência (medido pelo servidor): {float(duration):.4f} segundos.")

def run_udp_client():
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.sendto(b'start', (SERVER_HOST, UDP_PORT))
        
        filesize, _ = s.recvfrom(BUFFER_SIZE)
        filesize = int(filesize.decode())
        
        print(f"[UDP] Recebendo arquivo de {filesize} bytes...")
        
        progress = tqdm(range(filesize), f"Recebendo via UDP", unit="B", unit_scale=True, unit_divisor=1024)
        
        with open(FILENAME, 'wb') as f:
            bytes_received = 0
            while bytes_received < filesize:
                try:
                    s.settimeout(2) 
                    bytes_read, _ = s.recvfrom(BUFFER_SIZE)
                    if bytes_read == b'EOF':
                        break
                    f.write(bytes_read)
                    bytes_received += len(bytes_read)
                    progress.update(len(bytes_read))
                except socket.timeout:
                    print("\n[UDP] Erro: O servidor parou de responder. A transferência falhou.")
                    break
        
        s.settimeout(None) 
        duration, _ = s.recvfrom(BUFFER_SIZE)
        print(f"\n[UDP] Transferência finalizada!")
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