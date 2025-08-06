import socket
import threading
import tkinter as tk
from tkinter import filedialog, simpledialog, PhotoImage
from PIL import Image, ImageTk
import os
import datetime

# ----------- Connection Settings -----------
HOST = '192.168.19.1'  # Badilisha na IP ya server yako
PORT = 55555

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect((HOST, PORT))

username = simpledialog.askstring("Username", "Enter your username:")
client.send(username.encode('utf-8'))

# ----------- Tkinter Setup -----------
window = tk.Tk()
window.title(f"Mwix Chat - {username}")
window.geometry("480x650")
window.configure(bg="#1e1e1e")

# Header Frame
header = tk.Frame(window, bg="#2c2c2c", height=50)
header.pack(fill=tk.X)

# Load logo image
logo_img = None
try:
    logo_path = os.path.join("assets", "mwix_logo.png")
    img = Image.open(logo_path)
    img.thumbnail((40, 40))
    logo_img = ImageTk.PhotoImage(img)
except:
    pass

if logo_img:
    logo_label = tk.Label(header, image=logo_img, bg="#2c2c2c")
    logo_label.pack(side=tk.LEFT, padx=10, pady=5)
else:
    logo_label = tk.Label(header, text="Mwix", font=("Arial", 18, "bold"), fg="white", bg="#2c2c2c")
    logo_label.pack(side=tk.LEFT, padx=10, pady=5)

title_label = tk.Label(header, text="Mwix Chat", font=("Arial", 16), fg="white", bg="#2c2c2c")
title_label.pack(side=tk.LEFT, pady=15)

# Chat Canvas + Scrollbar
chat_canvas = tk.Canvas(window, bg="#1e1e1e", highlightthickness=0)
chat_frame = tk.Frame(chat_canvas, bg="#1e1e1e")
scrollbar = tk.Scrollbar(window, orient="vertical", command=chat_canvas.yview)
chat_canvas.configure(yscrollcommand=scrollbar.set)

scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
chat_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
chat_canvas.create_window((0, 0), window=chat_frame, anchor="nw")

def on_frame_configure(event):
    chat_canvas.configure(scrollregion=chat_canvas.bbox("all"))
chat_frame.bind("<Configure>", on_frame_configure)

# Input Frame
input_frame = tk.Frame(window, bg="#2a2a2a")
input_frame.pack(fill=tk.X, side=tk.BOTTOM, pady=3)

# Emoji Panel
emoji_panel = tk.Frame(window, bg="#1e1e1e")
emoji_panel.pack(fill=tk.X, side=tk.BOTTOM)

emoji_list = ["😊", "😂", "❤️", "👍", "😢", "🎉", "🔥", "🥳", "🙌", "💯"]

def insert_emoji_icon(emoji):
    input_area.insert(tk.END, emoji)

for em in emoji_list:
    btn = tk.Button(emoji_panel, text=em, font=("Arial", 14), bg="#3a3a3a", fg="white",
                    relief="flat", command=lambda e=em: insert_emoji_icon(e))
    btn.pack(side=tk.LEFT, padx=3, pady=3)

# Text input area
input_area = tk.Text(input_frame, height=3, font=("Arial", 12), bg="#1e1e1e",
                     fg="white", insertbackground="white", relief="flat")
input_area.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)

# Emoji Insert Button (extra)
def insert_smiley():
    insert_emoji_icon("😊")
emoji_button = tk.Button(input_frame, text="😊", command=insert_smiley,
                         bg="#3a3a3a", fg="white", font=("Arial", 14), width=3, relief="flat")
emoji_button.pack(side=tk.LEFT, padx=5, pady=5)

# Send media button
def resize_image(path, max_size=(300,300)):
    img = Image.open(path)
    img.thumbnail(max_size)
    return img

def send_media():
    file_path = filedialog.askopenfilename(filetypes=[("Image & Video Files", "*.png;*.jpg;*.jpeg;*.mp4;*.avi")])
    if file_path:
        filename = os.path.basename(file_path)
        # Send a special tag to indicate media sent (you need to handle this on server too)
        message = f"{username} sent a file: {filename}\n"
        client.send(message.encode('utf-8'))
        display_message(message, "right", media=file_path)

media_button = tk.Button(input_frame, text="📎", command=send_media,
                         bg="#3a3a3a", fg="white", font=("Arial", 14), width=3, relief="flat")
media_button.pack(side=tk.LEFT, padx=5, pady=5)

# Send message function
def write():
    message = input_area.get('1.0', tk.END).strip()
    if message != "":
        full_msg = f"{username}: {message}\n"
        client.send(full_msg.encode('utf-8'))
        display_message(full_msg, "right")
    input_area.delete('1.0', tk.END)

send_button = tk.Button(input_frame, text="Send", command=write,
                        bg="#4caf50", fg="white", font=("Arial", 12, "bold"),
                        relief="flat", width=8)
send_button.pack(side=tk.LEFT, padx=5, pady=5)

window.bind('<Return>', lambda event: write())

# Display message bubbles with optional media
def display_message(message, side="left", media=None):
    timestamp = datetime.datetime.now().strftime("%H:%M")

    bubble_bg = "#3a3a3a" if side == "left" else "#4a90e2"
    text_color = "white"

    bubble = tk.Frame(chat_frame, bg=bubble_bg, pady=8, padx=12)
    bubble.pack(anchor='w' if side == "left" else 'e', pady=5, padx=10)

    label = tk.Label(bubble, text=message, bg=bubble_bg, fg=text_color,
                     font=("Arial", 12), justify="left", wraplength=300)
    label.pack()

    if media:
        try:
            if media.lower().endswith(('.png', '.jpg', '.jpeg')):
                img = resize_image(media)
                img_tk = ImageTk.PhotoImage(img)
                img_label = tk.Label(bubble, image=img_tk, bg=bubble_bg)
                img_label.image = img_tk
                img_label.pack(pady=5)
            elif media.lower().endswith(('.mp4', '.avi')):
                video_label = tk.Label(bubble, text="[Video]", bg=bubble_bg, fg="yellow", font=("Arial", 12))
                video_label.pack(pady=5)
        except:
            pass

    time_label = tk.Label(bubble, text=timestamp, bg=bubble_bg, fg="#cccccc", font=("Arial", 8))
    time_label.pack(anchor='e', padx=5, pady=(2,0))

    chat_canvas.update_idletasks()
    chat_canvas.yview_moveto(1)

# Receive messages from server
def receive():
    while True:
        try:
            message = client.recv(4096).decode('utf-8')
            if message == "USER":
                client.send(username.encode('utf-8'))
            else:
                display_message(message, "left")
        except:
            print("An error occurred!")
            client.close()
            break

receive_thread = threading.Thread(target=receive)
receive_thread.daemon = True
receive_thread.start()

window.mainloop()