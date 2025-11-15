"""Generate Ed25519 key pair for A2A message signing."""

import nacl.signing
import nacl.encoding


def generate_keypair() -> tuple[str, str]:
    """
    Generate Ed25519 keypair for A2A signing.

    Returns:
        Tuple of (private_key_hex, public_key_hex)
    """
    # Generate signing key
    signing_key = nacl.signing.SigningKey.generate()

    # Get verify key (public key)
    verify_key = signing_key.verify_key

    # Encode as hex strings
    private_key_hex = signing_key.encode(encoder=nacl.encoding.HexEncoder).decode(
        "utf-8"
    )
    public_key_hex = verify_key.encode(encoder=nacl.encoding.HexEncoder).decode("utf-8")

    return private_key_hex, public_key_hex


def main():
    """Generate and print keypair."""
    print("Generating Ed25519 keypair for A2A message signing...")
    print()

    private_key, public_key = generate_keypair()

    print("Add these to your .env file:")
    print()
    print(f"A2A_PRIVKEY={private_key}")
    print(f"A2A_PUBKEY={public_key}")
    print()
    print("⚠️  Keep the private key secret! Never commit it to version control.")
    print()


if __name__ == "__main__":
    main()
