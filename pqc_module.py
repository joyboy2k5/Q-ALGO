
import hashlib
import time
import os
import base64

try:
    import oqs
except Exception as error:
    oqs = None
    _oqs_error = error

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives import hashes


# ============================================================
# 1. CHECK ML-KEM AVAILABILITY
# ============================================================

def check_algorithm(algorithm):

    if oqs is None:
        raise RuntimeError(
            "liboqs is unavailable: "
            f"{_oqs_error}"
        )

    enabled = oqs.get_enabled_kem_mechanisms()

    if algorithm not in enabled:
        raise RuntimeError(
            f"{algorithm} is not enabled in liboqs"
        )


# ============================================================
# 2. ORIGINAL ML-KEM IMPLEMENTATION
# ============================================================

def run_mlkem(algorithm="ML-KEM-512"):

    check_algorithm(algorithm)

    start = time.perf_counter()

    # Alice generates public/private key pair
    with oqs.KeyEncapsulation(algorithm) as client:

        public_key = client.generate_keypair()

        # Bob encapsulates a shared secret
        with oqs.KeyEncapsulation(algorithm) as server:

            ciphertext, server_secret = (
                server.encap_secret(public_key)
            )

            # Alice decapsulates the ciphertext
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


# ============================================================
# 3. DERIVE AES-256 KEY USING HKDF
# ============================================================

def derive_aes_key(shared_secret, salt):

    hkdf = HKDF(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        info=b"Q-GUARD-ML-KEM-AES-256-GCM"
    )

    return hkdf.derive(shared_secret)


# ============================================================
# 4. ML-KEM MESSAGE ENCRYPTION AND DECRYPTION
# ============================================================

def run_mlkem_encryption(
    message,
    algorithm="ML-KEM-512"
):

    check_algorithm(algorithm)

    if not isinstance(message, str) or not message:
        raise ValueError(
            "Please enter a non-empty message."
        )

    start = time.perf_counter()

    # --------------------------------------------------------
    # STEP 1: ALICE GENERATES KEY PAIR
    # --------------------------------------------------------

    with oqs.KeyEncapsulation(algorithm) as alice:

        public_key = alice.generate_keypair()

        # ----------------------------------------------------
        # STEP 2: BOB GENERATES SHARED SECRET
        # ----------------------------------------------------

        with oqs.KeyEncapsulation(algorithm) as bob:

            kem_ciphertext, bob_secret = (
                bob.encap_secret(public_key)
            )

        # ----------------------------------------------------
        # STEP 3: DERIVE AES KEY
        # ----------------------------------------------------

        salt = os.urandom(16)

        bob_aes_key = derive_aes_key(
            bob_secret,
            salt
        )

        # ----------------------------------------------------
        # STEP 4: ENCRYPT MESSAGE USING AES-256-GCM
        # ----------------------------------------------------

        nonce = os.urandom(12)

        aes = AESGCM(bob_aes_key)

        encrypted_message = aes.encrypt(
            nonce,
            message.encode("utf-8"),
            None
        )

        # ----------------------------------------------------
        # STEP 5: ALICE RECOVERS SHARED SECRET
        # ----------------------------------------------------

        alice_secret = alice.decap_secret(
            kem_ciphertext
        )

        alice_aes_key = derive_aes_key(
            alice_secret,
            salt
        )

        # ----------------------------------------------------
        # STEP 6: ALICE DECRYPTS MESSAGE
        # ----------------------------------------------------

        alice_aes = AESGCM(alice_aes_key)

        decrypted_message = alice_aes.decrypt(
            nonce,
            encrypted_message,
            None
        ).decode("utf-8")

    elapsed = time.perf_counter() - start

    # --------------------------------------------------------
    # STEP 7: VERIFY RESULTS
    # --------------------------------------------------------

    match = bob_secret == alice_secret

    message_match = (
        message == decrypted_message
    )

    return {

        "algorithm": algorithm,

        "original_message": message,

        "encrypted_message": base64.b64encode(
            encrypted_message
        ).decode("utf-8"),

        "decrypted_message": decrypted_message,

        "kem_ciphertext": base64.b64encode(
            kem_ciphertext
        ).decode("utf-8"),

        "public_key_size": len(public_key),

        "kem_ciphertext_size": len(kem_ciphertext),

        "encrypted_message_size": len(
            encrypted_message
        ),

        "shared_secret_size": len(alice_secret),

        "shared_secret_match": match,

        "message_match": message_match,

        "fingerprint": hashlib.sha256(
            alice_secret
        ).hexdigest(),

        "time": elapsed
    }
