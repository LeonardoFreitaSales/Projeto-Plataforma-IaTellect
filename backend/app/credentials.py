"""Leitura de credenciais da conta que executa o servidor."""
import ctypes
import os
from ctypes import wintypes


TARGET = "IaTellect/Groq"


class _Credential(ctypes.Structure):
    _fields_ = [
        ("Flags", wintypes.DWORD),
        ("Type", wintypes.DWORD),
        ("TargetName", wintypes.LPWSTR),
        ("Comment", wintypes.LPWSTR),
        ("LastWritten", wintypes.FILETIME),
        ("CredentialBlobSize", wintypes.DWORD),
        ("CredentialBlob", ctypes.c_void_p),
        ("Persist", wintypes.DWORD),
        ("AttributeCount", wintypes.DWORD),
        ("Attributes", ctypes.c_void_p),
        ("TargetAlias", wintypes.LPWSTR),
        ("UserName", wintypes.LPWSTR),
    ]


def read_windows_credential(target):
    api = ctypes.WinDLL("Advapi32", use_last_error=True)
    pointer = ctypes.POINTER(_Credential)()
    api.CredReadW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD,
                               ctypes.POINTER(type(pointer))]
    api.CredReadW.restype = wintypes.BOOL
    api.CredFree.argtypes = [ctypes.c_void_p]
    api.CredFree.restype = None
    if not api.CredReadW(target, 1, 0, ctypes.byref(pointer)):  # CRED_TYPE_GENERIC
        return ""
    try:
        entry = pointer.contents
        blob = ctypes.string_at(entry.CredentialBlob, entry.CredentialBlobSize)
        key = blob.decode("utf-16-le").rstrip("\0")
        return key if key and all(33 <= ord(ch) <= 126 for ch in key) else ""
    except UnicodeDecodeError:
        return ""
    finally:
        api.CredFree(pointer)


def load_groq_key():
    if os.name == "nt":
        return read_windows_credential(TARGET)
    return os.environ.get("GROQ_API_KEY", "").strip()
