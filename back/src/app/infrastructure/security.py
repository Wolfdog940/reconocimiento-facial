from pathlib import Path
from secrets import token_bytes
from threading import Lock

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from app.domain.errors import Conflict, Forbidden, KeyFailure


class Vault:
    def __init__(self, path: Path, existing=False):
        self.path = path
        path.mkdir(mode=0o700, parents=True, exist_ok=True)
        self.keys = {int(p.stem): AESGCM(p.read_bytes()) for p in path.glob("*.key")}
        if not self.keys:
            if existing:
                raise KeyFailure()
            self.rotate()

    def rotate(self):
        version = max(self.keys, default=0) + 1
        key = AESGCM.generate_key(256)
        with (self.path / f"{version}.key").open("xb") as file:
            file.write(key)
        self.keys[version] = AESGCM(key)

    def seal(self, value: bytes, label: str) -> bytes:
        nonce = token_bytes(12)
        v = max(self.keys)
        return v.to_bytes(4) + nonce + self.keys[v].encrypt(nonce, value, label.encode())

    def open(self, value: bytes, label: str) -> bytes:
        try:
            return self.keys[int.from_bytes(value[:4])].decrypt(
                value[4:16], value[16:], label.encode()
            )
        except (InvalidTag, KeyError, ValueError) as e:
            raise KeyFailure() from e


class Password:
    def __init__(self, path):
        self.path = path / "admin.hash"
        self.ph = PasswordHasher()
        self.lock = Lock()

    def configured(self) -> bool:
        return self.path.is_file()

    def verify(self, password: str, setup: bool) -> None:
        with self.lock:
            if setup:
                if self.configured():
                    raise Conflict("Ya existe una contraseña de administración.")
                with self.path.open("x") as file:
                    file.write(self.ph.hash(password))
                (self.path.parent / "initialized").touch()
                return
            if not self.configured():
                raise Forbidden("Configura antes el acceso local.")
            try:
                self.ph.verify(self.path.read_text(), password)
            except VerifyMismatchError as e:
                raise Forbidden("Contraseña incorrecta.") from e
