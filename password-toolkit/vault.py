"""Secure password generation and encrypted storage."""
import base64
import json
import os
import secrets
import string
import tempfile
from pathlib import Path

from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt

VAULT_PATH = Path.home() / ".password_vault.json"
SYMBOLS = "!@#$%^&*()-_=+[]{};:,.?"


def generate_password(length=20, upper=True, digits=True, symbols=True):
    """Random password with at least one character from each chosen group."""
    groups = [string.ascii_lowercase]
    if upper:
        groups.append(string.ascii_uppercase)
    if digits:
        groups.append(string.digits)
    if symbols:
        groups.append(SYMBOLS)
    if length < len(groups):
        raise ValueError("Length is too short.")
    chars = [secrets.choice(g) for g in groups]
    pool = "".join(groups)
    chars += [secrets.choice(pool) for _ in range(length - len(chars))]
    secrets.SystemRandom().shuffle(chars)
    return "".join(chars)


def _derive_key(master, salt):
    kdf = Scrypt(salt=salt, length=32, n=2**17, r=8, p=1)
    return base64.urlsafe_b64encode(kdf.derive(master.encode("utf-8")))


class Vault:
    """Entries are kept in memory while unlocked and encrypted on disk."""

    def __init__(self, path=VAULT_PATH):
        self.path = Path(path)
        self.lock()

    def exists(self):
        return self.path.exists()

    def lock(self):
        self._fernet = None
        self._salt = None
        self.entries = []

    def create(self, master):
        if self.exists():
            raise ValueError("A vault already exists.")
        self._salt = os.urandom(16)
        self._fernet = Fernet(_derive_key(master, self._salt))
        self._save([])

    def unlock(self, master):
        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
            salt = base64.b64decode(raw["salt"])
            fernet = Fernet(_derive_key(master, salt))
            entries = json.loads(fernet.decrypt(raw["data"].encode("ascii")))
        except InvalidToken:
            raise ValueError("Wrong master password, or the vault was altered.")
        except (KeyError, TypeError, ValueError):
            raise ValueError("The vault file is damaged.")
        self._salt, self._fernet, self.entries = salt, fernet, entries

    def put(self, site, username, password):
        """Add an entry, or update the one with the same site and username."""
        others = [e for e in self.entries
                  if (e["site"], e["username"]) != (site, username)]
        new = {"site": site, "username": username, "password": password}
        self._save(sorted(others + [new], key=lambda e: e["site"].lower()))

    def delete(self, index):
        self._save(self.entries[:index] + self.entries[index + 1:])

    def _save(self, entries):
        if self._fernet is None:
            raise ValueError("The vault is locked.")
        token = self._fernet.encrypt(json.dumps(entries).encode("utf-8"))
        payload = {"salt": base64.b64encode(self._salt).decode("ascii"),
                   "data": token.decode("ascii")}
        # Write to a temp file first so a crash cannot corrupt the vault.
        fd, tmp = tempfile.mkstemp(dir=self.path.parent, suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                json.dump(payload, f)
            os.replace(tmp, self.path)
        finally:
            if os.path.exists(tmp):
                os.remove(tmp)
        self.entries = entries
