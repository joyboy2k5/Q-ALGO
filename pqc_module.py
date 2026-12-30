
import hashlib
import time

try:
    import oqs
except Exception as error:
    oqs = None
    _oqs_error = error


def run_mlkem(algorithm="ML-KEM-512"):

    if oqs is None:
        raise RuntimeError(
            "liboqs is unavailable: native library loading is blocked "
            f"by the runtime ({_oqs_error})"
        )

    enabled = oqs.get_enabled_kem_mechanisms()

    if algorithm not in enabled:
        raise RuntimeError(
            f"{algorithm} is not enabled in liboqs"
        )

    start = time.perf_counter()

    # Client generates public/private key pair
    with oqs.KeyEncapsulation(algorithm) as client:

        public_key = client.generate_keypair()

        # Server encapsulates a shared secret
        with oqs.KeyEncapsulation(algorithm) as server:

            ciphertext, server_secret = (
                server.encap_secret(public_key)
            )

            # Client decapsulates the ciphertext
            client_secret = client.decap_secret(
                ciphertext
            )

    elapsed = time.perf_counter() - start

    match = client_secret == server_secret

    return {
        "algorithm": algorithm,
        "public_key_size": len(public_key),
        "ciphertext_size": len(ciphertext),
        "secret_size": len(client_secret),
        "match": match,
        "fingerprint": hashlib.sha256(
            client_secret
        ).hexdigest(),
        "time": elapsed
    }
