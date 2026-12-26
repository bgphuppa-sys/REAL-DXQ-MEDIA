import sys, json, soundfile as sf
from kokoro_onnx import Kokoro
from kokoro_onnx.tokenizer import Tokenizer
A, OUT, LJ = sys.argv[1], sys.argv[2], sys.argv[3]
only = sys.argv[4].split(",") if len(sys.argv) > 4 else None
k = Kokoro(f"{A}/kokoro-v1.0.onnx", f"{A}/voices-v1.0.bin"); tk = Tokenizer()
FIX = {"labetalol": "ləbˈɛtəlˌɔːl", "atelectasis": "ˌætəlˈɛktəsɪs", "myxoedema": "mˌɪksədˈiːmə", "meropenem": "mˌɛɹoʊpˈɛnəm",
       "amlodipine": "æmlˈoʊdɪpˌiːn", "bronchiectasis": "bɹˌɑːŋkɪˈɛktəsɪs",
       "takayasu": "tˌɑːkəjˈɑːsuː", "pauci": "pˈɔːsi", "uveitis": "jˌuːvɪˈaɪɾɪs", "cogan": "kˈoʊɡən", "genital": "dʒˈɛnɪtəl"}
d = {}
for key, ent in json.load(open(LJ)).items():
    who, voice, sp, text = ent[:4]
    if only and key not in only: continue
    ph = tk.phonemize(text, "en-us")
    for w, good in FIX.items():
        if w in text.lower(): ph = ph.replace(tk.phonemize(w, "en-us"), good)
    s, sr = k.create(ph, voice=voice, speed=sp, lang="en-us", is_phonemes=True)
    sf.write(f"{OUT}/{key}.wav", s, sr); d[key] = round(len(s) / sr, 2)
print(json.dumps(d))
