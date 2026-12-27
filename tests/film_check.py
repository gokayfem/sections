"""Decode all frames and compare the lossless master against the score.
Usage: python tests/film_check.py master.mov screen.mp4 score.flac > report.json
"""
import sys,json,subprocess,hashlib,re
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from cinema.sequence import shots
def decode(f,*args):
 return subprocess.check_output(['ffmpeg','-v','error','-xerror','-i',f,*args,'-'])
def pcm(file):
 return decode(file,'-map','0:a:0','-c:a','pcm_s16le','-f','s16le')
def sha(path):
 h=hashlib.sha256()
 with open(path,'rb') as f:
  for chunk in iter(lambda:f.read(2**20),b''):h.update(chunk)
 return h.hexdigest()
def inspect(file,w,h,codec,acodec):
 j=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',file]))
 v,a=j['streams'][:2]
 assert (v['width'],v['height'],v['codec_name'],v['avg_frame_rate'])==(w,h,codec,'24/1')
 assert (a['codec_name'],int(a['sample_rate']),a['channels'])==(acodec,48000,2)
 assert abs(float(j['format']['duration'])-80)<.05
 assert v['color_space']=='bt709'
 assert v['pix_fmt']==('yuv420p10le' if w==3840 else 'yuv420p')
 gray=decode(file,'-map','0:v:0','-vf','scale=240:100','-fps_mode','passthrough','-pix_fmt','gray','-f','rawvideo')
 frames=np.frombuffer(gray,'u1').reshape(1920,100,240)
 checks=[]
 for i,kind,b0,b1 in shots:
  block=frames[15*b0:15*b1].astype('f4')
  contrast=block.std(axis=(1,2))
  diff=np.abs(np.diff(block,axis=0)).mean(axis=(1,2))
  if kind!='end':assert contrast.min()>5 and diff.mean()>.09 and diff.max()<45
  checks.append(dict(model=i,kind=kind,start=15*b0,frames=len(block),
   min_contrast=round(float(contrast.min()),2),
   mean_change=round(float(diff.mean()),2),peak_change=round(float(diff.max()),2)))
 logs=subprocess.run(['ffmpeg','-hide_banner','-i',file,'-vn','-af','ebur128=peak=true','-f','null','-'],stderr=subprocess.PIPE,text=True,check=True).stderr
 lufs=float(re.findall(r'I:\s+([-0-9.]+) LUFS',logs)[-1]);peak=float(re.findall(r'Peak:\s+([-0-9.]+) dBFS',logs)[-1])
 assert peak<0 and -18<lufs<-12
 return dict(file=Path(file).name,sha256=sha(file),bytes=Path(file).stat().st_size,frames=1920,
  fps=24,width=w,height=h,pixels=v['pix_fmt'],video=codec,audio=acodec,
  sample_rate=48000,channels=2,integrated_lufs=lufs,true_peak_dbtp=peak,shot_checks=checks)
if __name__=='__main__':
 master,compact,music=sys.argv[1:]
 audio=pcm(music)
 assert len(audio)==80*48000*2*2 and pcm(master)==audio
 report={'music_pcm_sha256':hashlib.sha256(audio).hexdigest(),'score_matches_master':True,
         'master':inspect(master,3840,1608,'hevc','alac'),
         'compact':inspect(compact,1920,804,'h264','aac')}
 print(json.dumps(report,indent=2))
