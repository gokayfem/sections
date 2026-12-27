"""Create a smaller H.264 version of the scope film."""
import sys,subprocess
def encode(master,mp4):
 subprocess.run(['ffmpeg','-v','error','-y','-i',master,'-map','0:v:0','-map','0:a:0',
  '-vf','scale=1920:804:flags=lanczos+accurate_rnd,setsar=1',
  '-c:v','libx264','-crf','16','-maxrate','8200k','-bufsize','9000k',
  '-pix_fmt','yuv420p','-preset','slow','-threads','6','-g','48',
  '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',
  '-c:a','aac','-b:a','320k','-ar','48000','-movflags','+faststart',mp4],check=True)
if __name__=='__main__':encode(*sys.argv[1:])
