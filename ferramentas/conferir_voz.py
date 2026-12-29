import sys,subprocess,numpy as np,sherpa_onnx,glob,os
d=os.environ.get("ASR_DIR") or glob.glob(os.path.dirname(os.path.abspath(__file__))+"/sherpa-onnx-whisper-small")[0]
r=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=d+"/small-encoder.int8.onnx",decoder=d+"/small-decoder.int8.onnx",tokens=d+"/small-tokens.txt",language="pt",num_threads=4)
a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",sys.argv[1],"-ar","16000","-ac","1","-f","f32le","-"],capture_output=True).stdout,np.float32)
i=0;n=len(a);S=16000
while i<n:
    j=min(i+25*S,n)
    if j<n:
        w=1600; k=range(i+15*S,j-w,w//2); j=min(k,key=lambda x:float((a[x:x+w]**2).mean()))+w//2
    s=r.create_stream();s.accept_waveform(S,a[i:j]);r.decode_stream(s)
    print(f"[{i//S//60}:{i//S%60:02d}] {s.result.text.strip()}",flush=True);i=j
