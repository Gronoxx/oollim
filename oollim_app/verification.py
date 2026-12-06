"""Verified digest reuse: metadata on macOS, read-locked inference assets on Windows."""
import atexit
from collections import OrderedDict
from contextlib import contextmanager
import hashlib
import os
from pathlib import Path
import threading

_cache = OrderedDict()
_windows_streams = {}
_lock = threading.RLock()
_windows_depth = 0
_MAX_LOCKED_FILES = 128


def fingerprint(stat, path=None):
    return (stat.st_dev, stat.st_ino, stat.st_size, stat.st_mtime_ns, stat.st_ctime_ns)


def _read_locked(path):
    """Open for reading while denying Windows writers and file replacement."""
    import ctypes
    from ctypes import wintypes
    import msvcrt
    api = ctypes.WinDLL('kernel32', use_last_error=True)
    api.CreateFileW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD,
                               ctypes.c_void_p, wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE]
    api.CreateFileW.restype = wintypes.HANDLE
    api.CloseHandle.argtypes = [wintypes.HANDLE]
    handle = api.CreateFileW(str(path), 0x80000000, 1, None, 3, 0, None)
    if handle == wintypes.HANDLE(-1).value:
        raise OSError(ctypes.get_last_error(),
                      f'Cannot protect model file during verification: {path}. '
                      'Close programs modifying that file and retry.')
    try:
        fd = msvcrt.open_osfhandle(handle, os.O_RDONLY | os.O_BINARY)
    except BaseException:
        api.CloseHandle(handle)
        raise
    try:
        return os.fdopen(fd, 'rb')
    except BaseException:
        os.close(fd)
        raise


def _discard(path):
    _cache.pop(path, None)
    stream = _windows_streams.pop(path, None)
    if stream is not None:
        stream.close()


def _release_windows():
    with _lock:
        for path in list(_windows_streams):
            _discard(path)


atexit.register(_release_windows)


@contextmanager
def inference_verification():
    """Windows digest reuse lasts only while verified files remain read-locked.

    Outside this scope, installers and other mutable-file operations always rehash.
    Nested/overlapping scopes retain locks until the last scope exits.
    """
    global _windows_depth
    if os.name != 'nt':
        yield
        return
    with _lock:
        _windows_depth += 1
    try:
        yield
    finally:
        with _lock:
            _windows_depth -= 1
            if _windows_depth == 0:
                _release_windows()


def sha256(path):
    path = Path(path).resolve(strict=True)
    with _lock:
        protected = os.name == 'nt' and _windows_depth > 0
        reuse = os.name != 'nt' or protected
        before = fingerprint(path.stat())
        cached = _cache.get(path)
        if reuse and cached is not None and cached[:2] == (os.getpid(), before):
            if not protected or (path in _windows_streams and not _windows_streams[path].closed):
                _cache.move_to_end(path)
                return cached[2]
        _discard(path)
        stream = _read_locked(path) if protected else path.open('rb')
        retained = False
        try:
            if fingerprint(os.fstat(stream.fileno())) != before:
                raise OSError('File changed before checksum verification')
            digest = hashlib.sha256()
            for block in iter(lambda: stream.read(1024 * 1024), b''):
                digest.update(block)
            if fingerprint(os.fstat(stream.fileno())) != before or fingerprint(path.stat()) != before:
                raise OSError('File changed during checksum verification')
            value = digest.hexdigest()
            if reuse and before[1] != 0:
                _cache[path] = (os.getpid(), before, value)
            if protected and before[1] != 0:
                _windows_streams[path] = stream
                retained = True
                while len(_windows_streams) > _MAX_LOCKED_FILES:
                    oldest = next(p for p in _cache if p in _windows_streams)
                    _discard(oldest)
            return value
        finally:
            if not retained:
                stream.close()


def install_encoder_cache():
    # Pinned source is unchanged; callers still compare every expected digest.
    from pronunciation import encoders
    encoders.sha256 = sha256
    import sys
    module = sys.modules.get('pronunciation.fusion')
    if module is not None:
        module.sha256 = sha256
