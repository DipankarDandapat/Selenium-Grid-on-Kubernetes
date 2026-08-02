import logging
import sys
import threading


class _LockedFileHandler(logging.FileHandler):
    """FileHandler with a process-level lock to prevent interleaved lines from xdist workers."""
    _lock = threading.Lock()

    def emit(self, record):
        with self._lock:
            super().emit(record)


class Logger:
    _stream_initialized = False
    _file_initialized = False

    @classmethod
    def _setup_root_logger(cls, log_file: str = None):
        log_format = "%(asctime)s | %(levelname)-8s | %(name)-25s | Line %(lineno)-4d | %(message)s"
        date_format = "%Y-%m-%d %H:%M:%S"
        formatter = logging.Formatter(log_format, date_format)
        root_logger = logging.getLogger()
        root_logger.setLevel(logging.INFO)

        if not cls._stream_initialized:
            stream_handler = logging.StreamHandler(sys.stdout)
            stream_handler.setFormatter(formatter)
            root_logger.addHandler(stream_handler)
            cls._stream_initialized = True

        if log_file and not cls._file_initialized:
            import os
            os.makedirs(os.path.dirname(log_file), exist_ok=True)
            file_handler = _LockedFileHandler(log_file, mode="a", encoding="utf-8")
            file_handler.setFormatter(formatter)
            root_logger.addHandler(file_handler)
            cls._file_initialized = True

    @classmethod
    def get_logger(cls, name: str) -> logging.Logger:
        cls._setup_root_logger()
        return logging.getLogger(name)
