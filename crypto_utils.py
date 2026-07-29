"""Windows DPAPI 기반 API 키 암호화/복호화 (추가 의존성 없음)"""
import ctypes
import ctypes.wintypes
import base64


class _BLOB(ctypes.Structure):
    _fields_ = [
        ("cbData", ctypes.wintypes.DWORD),
        ("pbData", ctypes.POINTER(ctypes.c_ubyte)),
    ]


_crypt32 = ctypes.windll.crypt32
_kernel32 = ctypes.windll.kernel32

_ENTROPY = "LegalDocAI-DPAPI-v1".encode("utf-8")


def _entropy_blob():
    buf = (ctypes.c_ubyte * len(_ENTROPY))(*_ENTROPY)
    return _BLOB(len(_ENTROPY), buf)


def protect(plaintext: str) -> str:
    data = plaintext.encode("utf-8")
    buf = (ctypes.c_ubyte * len(data))(*data)
    in_b = _BLOB(len(data), buf)
    out_b = _BLOB()
    entropy = _entropy_blob()
    ok = _crypt32.CryptProtectData(
        ctypes.byref(in_b), None, ctypes.byref(entropy), None, None, 0, ctypes.byref(out_b)
    )
    if not ok:
        raise RuntimeError(f"CryptProtectData 실패 (error={_kernel32.GetLastError()})")
    enc = bytes(out_b.pbData[: out_b.cbData])
    _kernel32.LocalFree(out_b.pbData)
    return base64.b64encode(enc).decode()


def _unprotect_raw(data: bytes, use_entropy: bool) -> str:
    buf = (ctypes.c_ubyte * len(data))(*data)
    in_b = _BLOB(len(data), buf)
    out_b = _BLOB()
    entropy_arg = ctypes.byref(_entropy_blob()) if use_entropy else None
    ok = _crypt32.CryptUnprotectData(
        ctypes.byref(in_b), None, entropy_arg, None, None, 0, ctypes.byref(out_b)
    )
    if not ok:
        raise RuntimeError(f"CryptUnprotectData 실패 (error={_kernel32.GetLastError()})")
    plain = bytes(out_b.pbData[: out_b.cbData])
    _kernel32.LocalFree(out_b.pbData)
    return plain.decode("utf-8")


def unprotect(enc_b64: str) -> str:
    data = base64.b64decode(enc_b64)
    try:
        return _unprotect_raw(data, use_entropy=True)
    except RuntimeError:
        return _unprotect_raw(data, use_entropy=False)
