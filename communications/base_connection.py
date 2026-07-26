from PySide6.QtCore import QObject, Signal

class BaseConnection(QObject):
    """
    Abstract base class for all communication protocols.
    Every new connection type (Serial, TCP, File, USB) must inherit from this
    and implement start(), stop(), and send().
    """
    connected = Signal()
    disconnected = Signal()
    data_received = Signal(str)      # Emits framed, raw string data
    log_message = Signal(str)        # Emits structured log messages for debugging
    error_occurred = Signal(str)
    status_changed = Signal(bool)    # True if active/connected, False otherwise

    def __init__(self, settings: dict, parent=None):
        super().__init__(parent)
        self.settings = settings
        self.is_running = False

    def start(self):
        """Initialize and start the communication (e.g., open COM port, start server)."""
        raise NotImplementedError("start() must be implemented by subclasses.")

    def stop(self):
        """Cleanly close the communication."""
        raise NotImplementedError("stop() must be implemented by subclasses.")

    def send(self, data: str):
        """Send data to the analyzer."""
        raise NotImplementedError("send() must be implemented by subclasses.")

    def is_connected(self) -> bool:
        return self.is_running