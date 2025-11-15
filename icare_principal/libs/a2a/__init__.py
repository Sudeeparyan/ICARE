"""Agent-to-Agent (A2A) messaging infrastructure.

This module provides:
- Intent message schemas (Role + Latent vector)
- Binary codecs with QSGD quantization
- Ed25519 signing and verification
- In-process pub/sub bus with QoS monitoring
"""

from .bus import A2ABusError, BackpressureError, InProcessA2ABus, Subscription
from .codecs import (
    QuantizationError,
    decode_intent,
    decode_latent_vector,
    encode_intent,
    encode_latent_vector,
    qsgd8_decode,
    qsgd8_encode,
)
from .qos import QosEvent, QosMetrics, QosMonitor
from .schemas import Intent, validate_intent
from .signing import (
    SigningError,
    generate_keypair,
    load_keypair_from_env,
    sign_intent,
    verify_intent,
)

__all__ = [
    # Bus
    "InProcessA2ABus",
    "Subscription",
    "A2ABusError",
    "BackpressureError",
    # Schemas
    "Intent",
    "validate_intent",
    # Codecs
    "encode_intent",
    "decode_intent",
    "encode_latent_vector",
    "decode_latent_vector",
    "qsgd8_encode",
    "qsgd8_decode",
    "QuantizationError",
    # Signing
    "generate_keypair",
    "load_keypair_from_env",
    "sign_intent",
    "verify_intent",
    "SigningError",
    # QoS
    "QosMonitor",
    "QosMetrics",
    "QosEvent",
]
