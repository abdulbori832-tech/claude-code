import sys, subprocess, numpy as np
for path in sys.argv[1:]:
    pcm = subprocess.run(["ffmpeg","-loglevel","error","-i",path,"-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout
    x = np.frombuffer(pcm, np.float32)
    n = 800  # 50 мс
    fr = x[:len(x)//n*n].reshape(-1, n)
    db = 20*np.log10(np.sqrt((fr**2).mean(1))+1e-9)
    p5, p10, p90 = np.percentile(db, [5, 10, 90])
    # спектр шума: кадры тише 10-го перцентиля
    quiet = fr[db <= p10].ravel()
    spec = np.abs(np.fft.rfft(quiet[:len(quiet)//2048*2048].reshape(-1,2048)*np.hanning(2048),axis=1)).mean(0)
    f = np.fft.rfftfreq(2048, 1/16000)
    bands = [(0,200),(200,1000),(1000,4000),(4000,8000)]
    bl = [20*np.log10(spec[(f>=a)&(f<b)].mean()+1e-9) for a,b in bands]
    print(f"{path.split('/')[-1]:18s} шум(p10)={p10:6.1f} дБ  p5={p5:6.1f}  речь(p90)={p90:6.1f} дБ  SNR={p90-p10:5.1f} дБ  шум по полосам: " + " ".join(f"{a}-{b}:{v:5.1f}" for (a,b),v in zip(bands,bl)))
