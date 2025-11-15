"""Ed25519 signing and verification for A2A messages."""

from __future__ import annotations

import os
from typing import Tuple

import nacl.encoding
import nacl.signing

from .codecs import encode_intent
from .schemas import Intent


class SigningError(Exception):
    """Raised when signing or verification fails."""

    pass


def generate_keypair() -> Tuple[bytes, bytes]:
    """Generate Ed25519 keypair.

    Returns:
        Tuple of (private_key, public_key) as raw bytes
    """
    signing_key = nacl.signing.SigningKey.generate()
    verify_key = signing_key.verify_key

    private_key = bytes(signing_key)
    public_key = bytes(verify_key)

    return private_key, public_key


def load_keypair_from_env() -> Tuple[bytes, bytes]:
    """Load keypair from environment variables.

    Expects:
        A2A_PRIVKEY: Hex-encoded private key
        A2A_PUBKEY: Hex-encoded public key

    Returns:
        Tuple of (private_key, public_key)

    Raises:
        SigningError: If keys are not found or invalid
    """
    privkey_hex = os.getenv("A2A_PRIVKEY")
    pubkey_hex = os.getenv("A2A_PUBKEY")

    if not privkey_hex or not pubkey_hex:
        raise SigningError("A2A_PRIVKEY and A2A_PUBKEY must be set")

    try:
        privkey = bytes.fromhex(privkey_hex)
        pubkey = bytes.fromhex(pubkey_hex)
    except ValueError as e:
        raise SigningError(f"Invalid hex key format: {e}") from e

    if len(privkey) != 32:
        raise SigningError(f"Private key must be 32 bytes, got {len(privkey)}")
    if len(pubkey) != 32:
        raise SigningError(f"Public key must be 32 bytes, got {len(pubkey)}")

    return privkey, pubkey


def sign_intent(intent: Intent, privkey: bytes) -> Intent:
    """Sign intent message with Ed25519 private key.

    Args:
        intent: Intent message to sign (without signature)
        privkey: 32-byte Ed25519 private key

    Returns:
        New Intent with signature field populated
    """
    if len(privkey) != 32:
        raise SigningError(f"Private key must be 32 bytes, got {len(privkey)}")

    # Encode message without signature
    payload = encode_intent(intent, include_sig=False)

    # Sign with Ed25519
    signing_key = nacl.signing.SigningKey(privkey)
    signed = signing_key.sign(payload)

    # Extract signature (last 64 bytes)
    signature = signed.signature

    # Return new intent with signature
    return Intent(
        agent_id=intent.agent_id,
        role=intent.role,
        latent_q=intent.latent_q,
        seq=intent.seq,
        ts_unix_ms=intent.ts_unix_ms,
        qos=intent.qos,
        sig=signature,
    )


def verify_intent(intent: Intent, pubkey: bytes) -> bool:
    """Verify intent message signature.

    Args:
        intent: Signed intent message
        pubkey: 32-byte Ed25519 public key

    Returns:
        True if signature is valid, False otherwise
    """
    if not intent.sig or len(intent.sig) != 64:
        return False

    if len(pubkey) != 32:
        raise SigningError(f"Public key must be 32 bytes, got {len(pubkey)}")

    try:
        # Encode message without signature
        payload = encode_intent(intent, include_sig=False)

        # Verify signature
        verify_key = nacl.signing.VerifyKey(pubkey)
        verify_key.verify(payload, intent.sig)
        return True
    except nacl.exceptions.BadSignatureError:
        return False
    except Exception:
        return False


# Deterministic test vectors for validation
TEST_PRIVKEY = bytes.fromhex("0" * 64)[:32]  # 32-byte zero key for testing only

TEST_PUBKEY = bytes.fromhex(
    "3b6a27bcceb6a42d62a3a8d02a6f0d73653215771de243a63ac048a18b59da29"
)
