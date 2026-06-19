#!/usr/bin/env python3
"""Generate MP3 audio from text file using edge-tts with SSML for natural expression.
Usage: python3 generate-audio.py <text_file> <output_mp3> [--voice ru-RU-SvetlanaNeural] [--rate -8%]
"""
import asyncio, edge_tts, re, sys, argparse


def text_to_ssml(text: str) -> str:
    """Convert plain text to SSML with expressive breaks."""
    text = text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    text = text.replace('"', '&quot;')

    # Breaks at punctuation
    text = re.sub(r'\. ', '. <break time="400ms"/> ', text)
    text = re.sub(r'\.$', '. <break time="500ms"/>', text)
    text = re.sub(r'! ', '! <break time="400ms"/> ', text)
    text = re.sub(r'!$', '! <break time="400ms"/>', text)
    text = re.sub(r'\? ', '? <break time="400ms"/> ', text)
    text = re.sub(r'\?$', '? <break time="400ms"/>', text)
    text = re.sub(r', ', ', <break time="150ms"/> ', text)
    text = re.sub(r': ', ': <break time="200ms"/> ', text)
    text = re.sub(r'; ', '; <break time="250ms"/> ', text)
    text = re.sub(r'— ', '— <break time="100ms"/> ', text)

    # Split into paragraphs
    paragraphs = [p.strip() for p in text.split('\n') if p.strip()]
    body = '\n<break time="500ms"/>\n'.join(f'<s>{p}</s>' for p in paragraphs)

    ssml = f'''<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="ru-RU">
<voice name="{VOICE}"><prosody rate="{RATE}" pitch="{PITCH}">{body}</prosody></voice></speak>'''
    return ssml


async def generate(text: str, output: str):
    ssml = text_to_ssml(text)
    print(f'SSML: {len(ssml)} chars', flush=True)
    communicate = edge_tts.Communicate(ssml, VOICE)
    await communicate.save(output)
    print(f'Saved: {output}', flush=True)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('text_file', help='Input text file')
    ap.add_argument('output', help='Output MP3 file')
    ap.add_argument('--voice', default='ru-RU-SvetlanaNeural')
    ap.add_argument('--rate', default='-8%')
    ap.add_argument('--pitch', default='+0Hz')
    args = ap.parse_args()

    VOICE = args.voice
    RATE = args.rate
    PITCH = args.pitch

    with open(args.text_file) as f:
        text = f.read()

    # Remove URLs and special chars for cleaner speech
    text = re.sub(r'https?://\S+', '', text)
    text = re.sub(r'\*+', '', text)
    text = re.sub(r'\s+', ' ', text).strip()

    asyncio.run(generate(text, args.output))
