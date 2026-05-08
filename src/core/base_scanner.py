import threading

class BaseScanner:
    def __init__(self, target_path):
        self._target_path = target_path
        self._stop_event = threading.Event()

    def get_target_path(self):
        return self._target_path

    def stop(self):
        self._stop_event.set()

    def is_stopped(self):
        return self._stop_event.is_set()

    def scan(self):
        raise NotImplementedError("Bu metod alt sınıflar tarafından ezilmelidir.")