import socket
from datetime import datetime
from PySide6.QtCore import QThread, Signal
from .base_connection import BaseConnection

class Hl7TcpServerConnection(BaseConnection):
    """
    TCP Server implementation tailored for HL7 MLLP framing.
    Runs a background QThread to prevent GUI freezing.
    """
    def __init__(self, settings: dict, parent=None):
        super().__init__(settings, parent)
        self.ip = settings.get("ip", "0.0.0.0")
        self.port = int(settings.get("port", 8080))
        self.server_thread = None

    def start(self):
        if self.is_running:
            return
        self.is_running = True
        self.server_thread = _Hl7ServerWorker(self.ip, self.port)
        
        # Connect worker signals to BaseConnection signals
        self.server_thread.data_received.connect(self.data_received.emit)
        self.server_thread.log_message.connect(self.log_message.emit)
        self.server_thread.status_changed.connect(self.status_changed.emit)
        self.server_thread.error_occurred.connect(self.error_occurred.emit)
        
        self.server_thread.start()
        self.log_message.emit(f"TCP Server initialized on {self.ip}:{self.port}")

    def stop(self):
        self.is_running = False
        if self.server_thread:
            self.server_thread.stop()
            self.server_thread.wait()
            self.server_thread = None
        self.log_message.emit("TCP Server stopped.")

    def send(self, data: str):
        # Implementation for outbound sending if requested by Manager
        pass


class _Hl7ServerWorker(QThread):
    """Background worker handling the blocking socket operations and framing."""
    data_received = Signal(str)
    log_message = Signal(str)
    status_changed = Signal(bool)
    error_occurred = Signal(str)

    def __init__(self, ip, port):
        super().__init__()
        self.ip = ip
        self.port = port
        self.running = True

    def stop(self):
        self.running = False

    def generate_ack(self, msg_control_id="1"):
        now = datetime.now().strftime("%Y%m%d%H%M%S")
        ack_hl7 = (
            f"MSH|^~\\&|LIS|NOVA|||{now}||ACK|{now}|P|2.3.1\r"
            f"MSA|AA|{msg_control_id}\r"
        )
        return b'\x0b' + ack_hl7.encode('utf-8') + b'\x1c\r'

    def run(self):
        server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.settimeout(1.0)

        try:
            server.bind((self.ip, self.port))
            server.listen(5)
            self.log_message.emit(f"Listening on {self.ip}:{self.port}")
        except OSError as e:
            self.error_occurred.emit(f"Could not start server: {e}")
            self.status_changed.emit(False)
            return

        while self.running:
            try:
                client, addr = server.accept()
                self.log_message.emit(f"Client connected: {addr}")
                self.status_changed.emit(True)
                client.settimeout(2.0)
                buffer = b""

                while self.running:
                    try:
                        data = client.recv(4096)
                        if not data:
                            break
                        buffer += data

                        # HL7 MLLP Framing Extraction
                        while b'\x0b' in buffer and b'\x1c' in buffer:
                            start_idx = buffer.find(b'\x0b')
                            end_idx = buffer.find(b'\x1c', start_idx)

                            if end_idx == -1:
                                break

                            raw_bytes = buffer[start_idx + 1 : end_idx]
                            advance_idx = end_idx + 1
                            while advance_idx < len(buffer) and buffer[advance_idx] in (13, 10):
                                advance_idx += 1
                            buffer = buffer[advance_idx:]

                            raw = raw_bytes.decode(errors="ignore").strip()
                            if not raw:
                                continue

                            self.log_message.emit("================ FOUND COMPLETE FRAME ================")
                            self.data_received.emit(raw)

                            # Auto-ACK logic
                            msg_id = "1"
                            for line in raw.splitlines():
                                if line.startswith("MSH"):
                                    fields = line.split("|")
                                    if len(fields) > 9 and fields[9]:
                                        msg_id = fields[9]
                                    break

                            try:
                                ack_packet = self.generate_ack(msg_id)
                                client.sendall(ack_packet)
                                self.log_message.emit(f"Sent HL7 ACK for Msg ID: {msg_id}")
                            except Exception as e:
                                self.error_occurred.emit(f"Failed to send ACK: {e}")

                    except socket.timeout:
                        continue
                client.close()
                self.status_changed.emit(False)
                self.log_message.emit(f"Client disconnected: {addr}")
            except socket.timeout:
                continue
        server.close()
        self.status_changed.emit(False)