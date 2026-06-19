# Silero TTS — New API Reference (June 2026)

## Background

Silero TTS models on `torch.hub` changed the return type of `torch.hub.load()`.
Previously it returned `(model, speaker_examples)` — a 2-tuple.
Now it returns a **5-tuple**:

| Index | Type | Description |
|-------|------|-------------|
| 0 | `RecursiveScriptModule` | TorchScript compiled model |
| 1 | `str` | Symbols string (e.g. `_~абвгдеёжзийклмнопрстуфхцчшщъыьэюя +.,!?…:;–`) |
| 2 | `int` | Sample rate (16000) |
| 3 | `str` | Example stress-marked text |
| 4 | `callable` | `apply_tts()` function |

## `apply_tts` Signature

```python
apply_tts(
    texts: list[str],
    model: torch.nn.Module,
    sample_rate: int,
    symbols: str,
    device: torch.device
) -> list[torch.Tensor]
```

## Tested Working Code

```python
import torch
from scipy.io import wavfile
import numpy as np
import subprocess, os

torch.set_num_threads(1)
device = torch.device('cpu')

result = torch.hub.load(repo_or_dir='snakers4/silero-models',
    model='silero_tts', language='ru',
    trust_repo=True, force_reload=False)
model, symbols, sample_rate, _, apply_tts = result

audio_list = apply_tts(
    texts=['Привет, это тест Силеро.'],
    model=model, sample_rate=sample_rate,
    symbols=symbols, device=device
)

audio = audio_list[0].numpy().flatten()
wavfile.write('/tmp/test_silero.wav', rate=sample_rate, data=audio)

subprocess.run(['ffmpeg', '-y', '-i', '/tmp/test_silero.wav',
    '-c:a', 'libopus', '-b:a', '24k', '/tmp/test_silero.ogg'],
    capture_output=True)
```

## Valid Russian Speakers

Female: `kseniya_v2`, `baya_v2`, `irina_v2`, `natasha_v2`, `aigul_v2`
Male: `aidar_v2`, `ruslan_v2`
