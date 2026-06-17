import socket
import threading
import time

def handle_client(conn, addr, client_id):
    print(f"[Server] Connected to client {client_id} from {addr}")
    data = conn.recv(1024).decode()
    print(f"[Server] Received from client {client_id}: {data}")
    response = f"Processed: {data} | Assigned to node {client_id}"
    conn.send(response.encode())
    conn.close()

def server():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(('localhost', 9999))
    s.listen(5)
    print("[Server] University distributed server started on port 9999")
    client_id = 1
    while client_id <= 3:
        conn, addr = s.accept()
        t = threading.Thread(target=handle_client, args=(conn, addr, client_id))
        t.start()
        client_id += 1
    s.close()

def client(student_id, task):
    time.sleep(0.5)
    c = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    c.connect(('localhost', 9999))
    message = f"Student {student_id} requesting: {task}"
    c.send(message.encode())
    response = c.recv(1024).decode()
    print(f"[Client {student_id}] Response: {response}")
    c.close()

if __name__ == '__main__':
    server_thread = threading.Thread(target=server)
    server_thread.daemon = True
    server_thread.start()

    time.sleep(0.2)

    clients = [
        threading.Thread(target=client, args=("BCPE223036", "Exam Registration")),
        threading.Thread(target=client, args=("BCPE223037", "Course Enrollment")),
        threading.Thread(target=client, args=("BCPE223038", "Grade Query")),
    ]

    for c in clients:
        c.start()
    for c in clients:
        c.join()

    print("[Done] All student requests processed.")