"""Transcription phonétique (IPA) d'un fichier audio, pour vérifier la diction sans écouter."""
import sys, warnings, subprocess, numpy as np, torch
warnings.filterwarnings("ignore")
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
M = "facebook/wav2vec2-xlsr-53-espeak-cv-ft"
_proc = _model = None
def load():
    global _proc, _model
    if _model is None:
        _proc = Wav2Vec2Processor.from_pretrained(M)
        _model = Wav2Vec2ForCTC.from_pretrained(M).eval()
    return _proc, _model
def audio16(path):
    raw = subprocess.check_output(['ffmpeg','-v','error','-i',path,'-ac','1','-ar','16000','-f','f32le','-'])
    return np.frombuffer(raw, dtype=np.float32)
def phon(path):
    p, m = load()
    x = audio16(path)
    inp = p(x, sampling_rate=16000, return_tensors="pt")
    with torch.no_grad():
        logits = m(inp.input_values).logits
    ids = torch.argmax(logits, dim=-1)
    return p.batch_decode(ids)[0]
if __name__ == "__main__":
    for f in sys.argv[1:]:
        print(f"{f.split('/')[-1]:28s} {phon(f)}")
