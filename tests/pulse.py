"""Measure the rhythmic period of the delivered track. Needs NumPy and FFmpeg."""
import sys,subprocess,numpy as np
buf=subprocess.check_output(['ffmpeg','-v','error','-i',sys.argv[1],'-map','0:a','-ar','48000','-ac','1','-f','f32le','-'])
samples=np.frombuffer(buf,'<f4')
windows=np.lib.stride_tricks.sliding_window_view(samples,4096)[::240]
onsets=[];prev=np.zeros(2049)
for a in range(0,len(windows),400):
 spectrum=np.log1p(np.abs(np.fft.rfft(windows[a:a+400]*np.hanning(4096))))
 onsets.extend(np.maximum(0,np.diff(np.vstack([prev,spectrum]),axis=0)).sum(axis=1))
 prev=spectrum[-1]
power=np.abs(np.fft.rfft(onsets,2*len(onsets)))**2
corr=np.fft.irfft(power)
for seconds in (.625,1.25,2.5):
 lag=int(seconds*200)
 best=lag-5+np.argmax(corr[lag-5:lag+6])
 print(f'Strongest lag near {seconds} s is {best/200:.3f} s')
 assert abs(best-lag)<=1
