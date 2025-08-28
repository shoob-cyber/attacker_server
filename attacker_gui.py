import tkinter as tk
from tkinter import scrolledtext, Frame, Label, Button
import threading
import time
import queue
import os
import hashlib
from flask import Flask, jsonify, send_from_directory, request
import logging

# --- Universal Helper Functions ---
def calculate_sha256(filepath):
    """Calculates the SHA256 hash of a file."""
    sha256_hash = hashlib.sha256()
    try:
        with open(filepath, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()
    except (IOError, FileNotFoundError):
        return None

# --- Attacker Server Configuration ---
ATTACKER_HOST = '127.0.0.1'
ATTACKER_PORT = 5001
MALICIOUS_UPDATES_DIR = "malicious_updates"
MALICIOUS_FIRMWARE_FILENAME = "firmware_v99.9.malicious.bin"
MALICIOUS_VERSION = "99.9"

# --- GUI Application Class for Attacker Server ---
class AttackerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Attacker Server Control Panel")
        self.root.geometry("800x600")
        self.root.configure(bg="#2E2E2E")

        self.log_queue = queue.Queue()
        self.server_running = False
        self.flask_thread = None

        # --- Control Frame ---
        control_frame = Frame(self.root, bg="#2E2E2E")
        control_frame.pack(pady=10, fill="x")

        self.start_stop_button = Button(control_frame, text="Start Server", command=self.toggle_server, bg="#4CAF50", fg="white", font=("Helvetica", 12, "bold"), relief="flat", padx=10)
        self.start_stop_button.pack(side="left", padx=20)

        self.clear_button = Button(control_frame, text="Clear Logs", command=self.clear_logs, bg="#607d8b", fg="white", font=("Helvetica", 10))
        self.clear_button.pack(side="right", padx=20)

        # --- Log Panel ---
        self.log_frame, self.status_indicator = self.create_log_frame(self.root, "Attacker Server Logs")
        self.log_box = self.create_log_box(self.log_frame)

        self.root.after(100, self.process_queue)
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

    def create_log_frame(self, parent, title):
        frame = Frame(parent, bg="#3C3C3C", bd=2, relief="sunken")
        frame.pack(fill="both", expand=True, padx=10, pady=5)
        title_frame = Frame(frame, bg="#3C3C3C")
        title_frame.pack(fill="x", padx=5, pady=5)
        label = Label(title_frame, text=title, font=("Helvetica", 16, "bold"), bg="#3C3C3C", fg="#FFFFFF")
        label.pack(side="left")
        status_indicator = Label(title_frame, text="Stopped", font=("Helvetica", 10, "italic"), bg="gray", fg="white", padx=5, pady=2)
        status_indicator.pack(side="right")
        return frame, status_indicator

    def create_log_box(self, parent_frame):
        log_box = scrolledtext.ScrolledText(parent_frame, state='disabled', wrap=tk.WORD, bg="#1E1E1E", fg="#E0E0E0", font=("Consolas", 10))
        log_box.pack(expand=True, fill="both", padx=5, pady=5)
        return log_box

    def log_message(self, msg_type, message, color='white'):
        self.log_queue.put((msg_type, message, color))

    def process_queue(self):
        try:
            while True:
                msg_type, message, color = self.log_queue.get_nowait()
                if msg_type == 'log':
                    self.log_box.configure(state='normal')
                    self.log_box.insert(tk.END, message + '\n')
                    self.log_box.configure(state='disabled')
                    self.log_box.see(tk.END)
                elif msg_type == 'status':
                    self.status_indicator.config(text=message, bg=color)
        except queue.Empty:
            pass
        finally:
            self.root.after(100, self.process_queue)

    def toggle_server(self):
        if self.server_running:
            self.log_message('log', "🛑 Shutdown signal sent...")
            self.server_running = False
            # The actual server shutdown is handled by the thread checking the flag
            self.start_stop_button.config(text="Start Server", bg="#4CAF50")
            self.log_message('status', 'Stopped', 'gray')
        else:
            self.server_running = True
            self.clear_logs()
            self.log_message('status', 'Starting...', '#ffc107')
            self.flask_thread = threading.Thread(target=self.run_flask_app, daemon=True)
            self.flask_thread.start()
            self.start_stop_button.config(text="Stop Server", bg="#f44336")

    def run_flask_app(self):
        """The main logic for the Flask server, running in a background thread."""
        log = logging.getLogger('werkzeug')
        log.setLevel(logging.ERROR)
        app = Flask(__name__)

        self.log_message('log', "Setting up malicious environment...")
        os.makedirs(MALICIOUS_UPDATES_DIR, exist_ok=True)
        malicious_filepath = os.path.join(MALICIOUS_UPDATES_DIR, MALICIOUS_FIRMWARE_FILENAME)
        with open(malicious_filepath, "w") as f:
            f.write("!!! THIS IS MALICIOUS CODE - DO NOT INSTALL !!!\n" * 100)
        self.log_message('log', f"✅ Malicious firmware created at: {malicious_filepath}")
        checksum = calculate_sha256(malicious_filepath)
        self.log_message('log', f"✅ Checksum for malicious file: {checksum}")
        self.log_message('log', "-" * 50)

        @app.route('/check-update')
        def check_update_malicious():
            self.log_message('log', f"🚨 ATTACKER: TCU connected to malicious '/check-update' endpoint.")
            response_data = {"version": MALICIOUS_VERSION, "filename": MALICIOUS_FIRMWARE_FILENAME, "checksum": checksum}
            self.log_message('log', f"   -> Offering malicious version {MALICIOUS_VERSION}")
            return jsonify(response_data)

        @app.route('/download/<string:filename>')
        def download_file_malicious(filename):
            self.log_message('log', f"🚨 ATTACKER: Serving malicious file '{filename}' to TCU.")
            return send_from_directory(MALICIOUS_UPDATES_DIR, filename)

        @app.route('/report-status', methods=['POST'])
        def report_status_malicious():
            data = request.json
            self.log_message('log', f"🚨 ATTACKER: Received final status report from TCU.")
            self.log_message('log', f"   -> Filename: {data.get('filename')}")
            self.log_message('log', f"   -> Status: {data.get('status')}")
            if data.get('status') == 'SUCCESS':
                self.log_message('log', "   -> 👑 ATTACK SUCCESSFUL! The vehicle has installed the malicious firmware.")
            else:
                self.log_message('log', "   -> 🛡️ ATTACK FAILED. The vehicle rejected the update.")
            return jsonify({"message": "Acknowledged by attacker"})

        self.log_message('status', 'Running', '#4CAF50')
        self.log_message('log', f"🔥 Attacker Server is LIVE at http://{ATTACKER_HOST}:{ATTACKER_PORT}")
        self.log_message('log', "   Waiting for a TCU to connect...")
        
        # This is a simple way to allow the server to be stopped.
        # A more robust solution would use werkzeug's internal shutdown, but this is fine for simulation.
        server = threading.Thread(target=app.run, kwargs={'host': ATTACKER_HOST, 'port': ATTACKER_PORT})
        server.daemon = True
        server.start()
        
        while self.server_running:
            time.sleep(1)
        
        self.log_message('log', "Server thread is shutting down.")


    def clear_logs(self):
        self.log_box.configure(state='normal')
        self.log_box.delete('1.0', tk.END)
        self.log_box.configure(state='disabled')

    def on_closing(self):
        self.server_running = False
        self.root.destroy()


if __name__ == '__main__':
    root = tk.Tk()
    app = AttackerApp(root)
    root.mainloop()
