import soundfile as sf, json, sys
sys.path.insert(0,"/tmp/work")
from script import SCENES
from kokoro_onnx import Kokoro
k=Kokoro("/tmp/voices/kokoro.onnx","/tmp/voices/voices.bin")
d={}
for name,text in SCENES:
    s,sr=k.create(text,voice=sys.argv[1],speed=float(sys.argv[3]),lang=sys.argv[2])
    sf.write(f"/tmp/work/audio/{name}.wav",s,sr); d[name]=len(s)/sr; print(name,d[name],flush=True)
json.dump(d,open("/tmp/work/audio/durations.json","w"))
