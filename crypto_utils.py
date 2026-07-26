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


def protect(plaintext: str) -> str:
    data = plaintext.encode("utf-8")
    buf = (ctypes.c_ubyte * len(data))(*data)
    in_b = _BLOB(len(data), buf)
    out_b = _BLOB()
    ok = _crypt32.CryptProtectData(
        ctypes.byref(in_b), None, None, None, None, 0, ctypes.byref(out_b)
    )
    if not ok:
        raise RuntimeError(f"CryptProtectData 실패 (error={_kernel32.GetLastError()})")
    enc = bytes(out_b.pbData[: out_b.cbData])
    _kernel32.LocalFree(out_b.pbData)
    return base64.b64encode(enc).decode()


def unprotect(enc_b64: str) -> str:
    data = base64.b64decode(enc_b64)
    buf = (ctypes.c_ubyte * len(data))(*data)
    in_b = _BLOB(len(data), buf)
    out_b = _BLOB()
    ok = _crypt32.CryptUnprotectData(
        ctypes.byref(in_b), None, None, None, None, 0, ctypes.byref(out_b)
    )
    if not ok:
        raise RuntimeError(f"CryptUnprotectData 실패 (error={_kernel32.GetLastError()})")
    plain = bytes(out_b.pbData[: out_b.cbData])
    _kernel32.LocalFree(out_b.pbData)
    return plain.decode("utf-8")
