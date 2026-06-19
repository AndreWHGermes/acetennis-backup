#!/usr/bin/env python3
"""Silero TTS — updated API (June 2026).

torch.hub.load now returns a 5-tuple. apply_tts is the 5th element,
a callable that takes (texts, model, sample_rate, symbols, device).
"""

import torch
from scipy.io import wavfile
import numpy as np
import subprocess, os, sys

torch.set_num_threads(1)
device = torch.device('cpu')

def load_model():
    result = torch.hub.load(repo_or_dir='snakers4/silero-models',
        model='silero_tts', language='ru',
        trust_repo=True, force_reload=False)
    model, symbols, sample_rate, _, apply_tts = result
    return model, symbols, sample_rate, apply_tts

def tts(text, speaker='kseniya_v2', speed=0.85):
    """Generate Russian TTS audio. Returns path to .ogg file."""
    model, symbols, sample_rate, apply_tts = load_model()

    audio_list = apply_tts(
        texts=[text],
        model=model,
        sample_rate=sample_rate,
        symbols=symbols,
        device=device
    )
    audio = audio_list[0].numpy().flatten()

    # Speed adjustment
    if speed != 1.0:
        idx = np.round(np.arange(0, len(audio), speed)).astype(int)
        idx = idx[idx < len(audio)]
        audio = audio[idx]

    # Save
    os.makedirs('/opt/data/audio_cache', exist_ok=True)
    out_path = '/opt/data/audio_cache/voice.ogg'
    wav_path = out_path.replace('.ogg', '.wav')

    wavfile.write(wav_path, rate=int(sample_rate * speed),
                  data=(audio * 32767).astype(np.int16))

    subprocess.run(['ffmpeg', '-y', '-i', wav_path,
                    '-c:a', 'libopus', '-b:a', '24k', out_path],
                   capture_output=True)
    os.remove(wav_path)
    return out_path

if __name__ == '__main__':
    text = ' '.join(sys.argv[1:]) or 'Привет, это тест Силеро.'
    path = tts(text)
    print(f'Saved: {path}')
