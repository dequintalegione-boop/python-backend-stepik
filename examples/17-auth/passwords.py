"""Small standard-library demo. Use your own synthetic password only."""

import getpass
import hashlib
import hmac
import secrets


def digest(password, salt):
    return hashlib.scrypt(
        password.encode(), salt=salt, n=2**17, r=8, p=1, dklen=32, maxmem=256 * 1024 * 1024
    )


if __name__ == "__main__":
    salt = secrets.token_bytes(16)
    expected = digest(getpass.getpass("Придумай учебный пароль: "), salt)
    provided = digest(getpass.getpass("Повтори учебный пароль: "), salt)
    print("MATCH" if hmac.compare_digest(expected, provided) else "MISMATCH")
