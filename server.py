import socket
import time
import os
import threading

HOST = '0.0.0.0'
TCP_PORT = 65432
UDP_PORT = 65433
FILENAME = 'Sample-MP4-Video-File-Download.mp4'
BUFFER_SIZE = 4096

def handle_tcp_client(conn, addr):
    print(f"[TCP] Conexão recebida de {addr}")
    try:
        filesize = os.path.getsize(FILENAME)
        conn.send(str(filesize).encode())
        conn.recv(BUFFER_SIZE)

        print(f"[TCP] Iniciando transferência de {FILENAME} ({filesize} bytes)")
        
        start_time = time.time()

        with open(FILENAME, 'rb') as f:
            while True:
                bytes_read = f.read(BUFFER_SIZE)
                if not bytes_read:
                    break
                conn.sendall(bytes_read)

        end_time = time.time()
        duration = end_time - start_time
        print(f"[TCP] Arquivo enviado com sucesso em {duration:.4f} segundos.")
        
        conn.send(str(duration).encode())

    except Exception as e:
        print(f"[TCP] Erro durante a transferência para {addr}: {e}")
    finally:
        conn.close()
        print(f"[TCP] Conexão com {addr} fechada.")

def start_tcp_server():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind((HOST, TCP_PORT))
        s.listen()
        print(f"Servidor TCP escutando em {HOST}:{TCP_PORT}")
        while True:
            conn, addr = s.accept()
            thread = threading.Thread(target=handle_tcp_client, args=(conn, addr))
            thread.start()

def start_udp_server():
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.bind((HOST, UDP_PORT))
        print(f"Servidor UDP escutando em {HOST}:{UDP_PORT}")
        
        while True:
            message, addr = s.recvfrom(BUFFER_SIZE)
            if message.decode() == 'start':
                print(f"[UDP] Requisição recebida de {addr}")
                
                try:
                    filesize = os.path.getsize(FILENAME)
                    s.sendto(str(filesize).encode(), addr)
                    
                    print(f"[UDP] Iniciando transferência de {FILENAME} ({filesize} bytes)")
                    
                    start_time = time.time()
                    
                    with open(FILENAME, 'rb') as f:
                        while True:
                            bytes_read = f.read(BUFFER_SIZE)
                            if not bytes_read:
                                break
                            s.sendto(bytes_read, addr)
                           # time.sleep(0.0001)
                    
                    end_time = time.time()
                    duration = end_time - start_time
                    
                    s.sendto(b'EOF', addr)
                    s.sendto(str(duration).encode(), addr)
                    
                    print(f"[UDP] Arquivo enviado para {addr} em {duration:.4f} segundos.")

                except Exception as e:
                    print(f"[UDP] Erro durante a transferência para {addr}: {e}")

if __name__ == "__main__":
    tcp_thread = threading.Thread(target=start_tcp_server)
    udp_thread = threading.Thread(target=start_udp_server)

    tcp_thread.start()
    udp_thread.start()

    tcp_thread.join()
    udp_thread.join()