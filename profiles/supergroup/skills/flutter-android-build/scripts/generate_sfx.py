#!/usr/bin/env python3
"""Generate power-on and power-off WAV sound effects for Flutter voice companion app.

Usage:
    python3 generate_sfx.py [output_dir]

Default output_dir: assets/sounds/ relative to current dir.
Creates power_on.wav (rising tone) and power_off.wav (falling tone).
"""

import struct
import math
import os
import sys

SAMPLE_RATE = 44100


def generate_wav(freq_start, freq_end, duration_sec, volume=0.5):
    """Generate a WAV with linear frequency sweep from freq_start to freq_end."""
    num_samples = int(SAMPLE_RATE * duration_sec)
    samples = []
    for i in range(num_samples):
        t = i / SAMPLE_RATE
        freq = freq_start + (freq_end - freq_start) * (t / duration_sec)
        envelope = min(1.0, t * 20, (duration_sec - t) * 20)
        value = int(volume * envelope * 32767 * math.sin(2 * math.pi * freq * t))
        samples.append(value)

    data_size = num_samples * 2  # 16-bit mono
    buf = bytearray()
    buf += b'RIFF'
    buf += struct.pack('<I', 36 + data_size)
    buf += b'WAVE'
    buf += b'fmt '
    buf += struct.pack('<I', 16)   # chunk size
    buf += struct.pack('<H', 1)    # PCM
    buf += struct.pack('<H', 1)    # mono
    buf += struct.pack('<I', SAMPLE_RATE)
    buf += struct.pack('<I', SAMPLE_RATE * 2)  # byte rate
    buf += struct.pack('<H', 2)    # block align
    buf += struct.pack('<H', 16)   # bits per sample
    buf += b'data'
    buf += struct.pack('<I', data_size)
    for s in samples:
        buf += struct.pack('<h', s)
    return buf


def main():
    output_dir = sys.argv[1] if len(sys.argv) > 1 else 'assets/sounds'
    os.makedirs(output_dir, exist_ok=True)

    # Power ON: rising sweep 400→800 Hz, 0.3s
    on_wav = generate_wav(400, 800, 0.3, 0.6)
    with open(os.path.join(output_dir, 'power_on.wav'), 'wb') as f:
        f.write(on_wav)

    # Power OFF: falling sweep 600→200 Hz, 0.35s
    off_wav = generate_wav(600, 200, 0.35, 0.5)
    with open(os.path.join(output_dir, 'power_off.wav'), 'wb') as f:
        f.write(off_wav)

    print(f"Created power_on.wav ({len(on_wav)} bytes)")
    print(f"Created power_off.wav ({len(off_wav)} bytes)")
    print(f"in {output_dir}/")


if __name__ == '__main__':
    main()
