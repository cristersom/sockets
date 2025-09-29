# server.py
import socket
import time
import os
import threading

# --- Configurações ---
HOST = '0.0.0.0'  # Escuta em todas as interfaces de rede
TCP_PORT = 65432
UDP_PORT = 65433
FILENAME = 'file_example_MP4_1920_18MG.mp4'
BUFFER_SIZE = 4096 # Tamanho do buffer justificado no README

def handle_tcp_client(conn, addr):
    """Lida com uma conexão de cliente TCP."""
    print(f"[TCP] Conexão recebida de {addr}")
    try:
        filesize = os.path.getsize(FILENAME)
        # Envia o tamanho do arquivo primeiro
        conn.send(str(filesize).encode())
        # Aguarda confirmação do cliente
        conn.recv(BUFFER_SIZE)

        print(f"[TCP] Iniciando transferência de {FILENAME} ({filesize} bytes)")
        
        # --- Início da Contabilização do Tempo ---
        start_time = time.time()

        with open(FILENAME, 'rb') as f:
            while True:
                bytes_read = f.read(BUFFER_SIZE)
                if not bytes_read:
                    break # Fim do arquivo
                conn.sendall(bytes_read)

        # --- Fim da Contabilização do Tempo ---
        end_time = time.time()
        
        duration = end_time - start_time
        print(f"[TCP] Arquivo enviado com sucesso em {duration:.4f} segundos.")

        # Envia o tempo de duração para o cliente
        conn.send(str(duration).encode())

    except Exception as e:
        print(f"[TCP] Erro durante a transferência para {addr}: {e}")
    finally:
        conn.close()
        print(f"[TCP] Conexão com {addr} fechada.")

def start_tcp_server():
    """Inicia o servidor TCP."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind((HOST, TCP_PORT))
        s.listen()
        print(f"Servidor TCP escutando em {HOST}:{TCP_PORT}")
        while True:
            conn, addr = s.accept()
            # Usamos uma thread para não bloquear o servidor principal
            thread = threading.Thread(target=handle_tcp_client, args=(conn, addr))
            thread.start()

def start_udp_server():
    """Inicia o servidor UDP."""
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.bind((HOST, UDP_PORT))
        print(f"Servidor UDP escutando em {HOST}:{UDP_PORT}")
        
        while True:
            # Aguarda a mensagem inicial do cliente
            message, addr = s.recvfrom(BUFFER_SIZE)
            if message.decode() == 'start':
                print(f"[UDP] Requisição recebida de {addr}")
                
                try:
                    filesize = os.path.getsize(FILENAME)
                    # Envia o tamanho do arquivo
                    s.sendto(str(filesize).encode(), addr)
                    
                    print(f"[UDP] Iniciando transferência de {FILENAME} ({filesize} bytes)")
                    
                    # --- Início da Contabilização do Tempo ---
                    start_time = time.time()
                    
                    with open(FILENAME, 'rb') as f:
                        while True:
                            bytes_read = f.read(BUFFER_SIZE)
                            if not bytes_read:
                                break # Fim do arquivo
                            s.sendto(bytes_read, addr)
                    
                    # --- Fim da Contabilização do Tempo ---
                    end_time = time.time()
                    duration = end_time - start_time
                    
                    # Envia um marcador de fim de arquivo para o cliente
                    s.sendto(b'EOF', addr)
                    
                    # Envia o tempo de duração
                    s.sendto(str(duration).encode(), addr)
                    
                    print(f"[UDP] Arquivo enviado para {addr} em {duration:.4f} segundos.")

                except Exception as e:
                    print(f"[UDP] Erro durante a transferência para {addr}: {e}")

if __name__ == "__main__":
    # Inicia os servidores TCP e UDP em threads separadas
    tcp_thread = threading.Thread(target=start_tcp_server)
    udp_thread = threading.Thread(target=start_udp_server)

    tcp_thread.start()
    udp_thread.start()

    tcp_thread.join()
    udp_thread.join()