import socket
import threading

HOST = '192.168.19.1'
PORT = 55555

clients = []
usernames = []

def broadcast(message):
    for client in clients:
        try:
            client.send(message)
        except:
            pass

def handle_client(client):
    while True:
        try:
            message = client.recv(4096)
            if not message:
                break
            broadcast(message)
        except:
            if client in clients:
                index = clients.index(client)
                username = usernames[index]
                broadcast(f"{username} left the chat.\n".encode('utf-8'))
                clients.remove(client)
                usernames.remove(username)
                client.close()
                break

def receive_connections():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((HOST, PORT))
    server.listen()
    print(f"Server running on {HOST}:{PORT}")

    while True:
        client, address = server.accept()
        print(f"Connected with {address}")

        client.send("USER".encode('utf-8'))
        username = client.recv(1024).decode('utf-8')
        usernames.append(username)
        clients.append(client)

        print(f"Username of the client is {username}")
        broadcast(f"{username} joined the chat!\n".encode('utf-8'))
        client.send("Connected to Mwix Chat!\n".encode('utf-8'))

        thread = threading.Thread(target=handle_client, args=(client,))
        thread.start()

if __name__ == "__main__":
    receive_connections()