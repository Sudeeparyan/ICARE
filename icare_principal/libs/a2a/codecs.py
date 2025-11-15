"""A2A message encoding/decoding with compression."""

from __future__ import annotations

import struct
from typing import Any

import numpy as np
import numpy.typing as npt

from ..schemas import QosMeta
from .schemas import Intent


class QuantizationError(Exception):
    """Raised when quantization/dequantization fails."""

    pass


def qsgd8_encode(vector: npt.NDArray[np.float32]) -> bytes:
    """Quantize float32 vector to 8-bit signed integers (QSGD-8).

    Args:
        vector: Float32 array to quantize

    Returns:
        Quantized bytes (1 byte per value + 4-byte scale factor)
    """
    if vector.size == 0:
        raise QuantizationError("Cannot quantize empty vector")

    # Compute scale factor
    max_abs = np.abs(vector).max()
    if max_abs == 0:
        scale = 1.0
    else:
        scale = 127.0 / max_abs

    # Quantize to int8
    quantized = np.clip(np.round(vector * scale), -127, 127).astype(np.int8)

    # Pack: scale (float32) + quantized values (int8[])
    packed = struct.pack("f", max_abs) + quantized.tobytes()
    return packed


def qsgd8_decode(data: bytes, dim: int) -> npt.NDArray[np.float32]:
    """Dequantize 8-bit signed integers back to float32.

    Args:
        data: Quantized bytes (4-byte scale + dim int8 values)
        dim: Expected dimension of vector

    Returns:
        Dequantized float32 array
    """
    if len(data) != 4 + dim:
        raise QuantizationError(f"Invalid data length: {len(data)}, expected {4 + dim}")

    # Unpack scale and quantized values
    max_abs = struct.unpack("f", data[:4])[0]
    quantized = np.frombuffer(data[4:], dtype=np.int8)

    # Dequantize
    if max_abs == 0:
        return np.zeros(dim, dtype=np.float32)

    scale = 127.0 / max_abs
    dequantized = quantized.astype(np.float32) / scale
    return dequantized


def encode_intent(intent: Intent, include_sig: bool = True) -> bytes:
    """Encode Intent message to compact binary format.

    Format (without signature):
    - agent_id: 4 bytes (uint32)
    - role: 1 byte (uint8)
    - seq: 4 bytes (uint32)
    - ts_unix_ms: 8 bytes (uint64)
    - qos.rtt_ms: 2 bytes (uint16)
    - qos.loss_pct: 1 byte (uint8)
    - qos.jitter_ms: 2 bytes (uint16)
    - latent_q: variable bytes
    - sig: 64 bytes (if include_sig)

    Args:
        intent: Intent message to encode
        include_sig: Whether to include signature in encoding

    Returns:
        Encoded binary message
    """
    # Pack header and metadata
    header = struct.pack(
        "!IBI Q HBH",
        intent.agent_id,
        intent.role,
        intent.seq,
        intent.ts_unix_ms,
        min(intent.qos.rtt_ms, 65535),
        min(intent.qos.loss_pct, 255),
        min(intent.qos.jitter_ms, 65535),
    )

    # Append quantized latent
    payload = header + intent.latent_q

    # Append signature if requested
    if include_sig and intent.sig:
        payload += intent.sig

    return payload


def decode_intent(data: bytes, latent_dim: int = 32, has_sig: bool = True) -> Intent:
    """Decode binary data to Intent message.

    Args:
        data: Binary message data
        latent_dim: Expected dimension of latent vector (for quantized size)
        has_sig: Whether signature is included in data

    Returns:
        Decoded Intent message
    """
    # Calculate expected sizes
    header_size = 22  # 4+1+4+8+2+1+2
    latent_size = 4 + latent_dim  # scale (4 bytes) + quantized values
    sig_size = 64 if has_sig else 0
    expected_size = header_size + latent_size + sig_size

    if len(data) != expected_size:
        raise ValueError(f"Invalid message size: {len(data)}, expected {expected_size}")

    # Unpack header
    header_data = data[:header_size]
    agent_id, role, seq, ts_unix_ms, rtt_ms, loss_pct, jitter_ms = struct.unpack(
        "!IBI Q HBH", header_data
    )

    # Extract latent
    latent_start = header_size
    latent_end = latent_start + latent_size
    latent_q = data[latent_start:latent_end]

    # Extract signature if present
    sig = b""
    if has_sig:
        sig = data[latent_end : latent_end + sig_size]

    # Construct QoS metadata
    qos = QosMeta(rtt_ms=rtt_ms, loss_pct=loss_pct, jitter_ms=jitter_ms)

    # Create Intent
    intent = Intent(
        agent_id=agent_id,
        role=role,
        latent_q=latent_q,
        seq=seq,
        ts_unix_ms=ts_unix_ms,
        qos=qos,
        sig=sig,
    )

    return intent


def encode_latent_vector(
    latent: npt.NDArray[np.float32], method: str = "qsgd8"
) -> bytes:
    """Encode latent vector with specified compression method.

    Args:
        latent: Float32 latent vector
        method: Compression method ("none", "qsgd8", "qsgd4")

    Returns:
        Encoded bytes
    """
    if method == "none":
        return latent.tobytes()
    elif method == "qsgd8":
        return qsgd8_encode(latent)
    elif method == "qsgd4":
        # Placeholder for 4-bit quantization (not implemented)
        raise NotImplementedError("QSGD-4 not yet implemented")
    else:
        raise ValueError(f"Unknown compression method: {method}")


def decode_latent_vector(
    data: bytes, dim: int, method: str = "qsgd8"
) -> npt.NDArray[np.float32]:
    """Decode latent vector from bytes.

    Args:
        data: Encoded bytes
        dim: Expected vector dimension
        method: Compression method used

    Returns:
        Decoded float32 array
    """
    if method == "none":
        return np.frombuffer(data, dtype=np.float32)
    elif method == "qsgd8":
        return qsgd8_decode(data, dim)
    elif method == "qsgd4":
        raise NotImplementedError("QSGD-4 not yet implemented")
    else:
        raise ValueError(f"Unknown compression method: {method}")
