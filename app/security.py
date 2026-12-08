import asyncio
import hashlib
import secrets


def _hash_password(password):
    salt = secrets.token_bytes(16)
    iterations = 600_000
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations)
    return f"pbkdf2_sha256${iterations}${salt.hex()}${digest.hex()}"


async def hash_password(password):
    return await asyncio.to_thread(_hash_password, password)
