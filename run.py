# SPDX-FileCopyrightText: 2026 MotionLab Cloud contributors
# SPDX-License-Identifier: MIT
import argparse, json, os, subprocess, hashlib, re, time
from pathlib import Path
base=Path(__file__).resolve().parent
p=argparse.ArgumentParser()
p.add_argument('mode',choices=['smoke','preview','full','build'])
p.add_argument('name')
p.add_argument('brief',nargs='?',default='35层冰蓝瓷环，环绕推近')
a=p.parse_args()
if not re.fullmatch('[a-zA-Z0-9_-]{1,64}',a.name):p.error('Invalid name')
out=base/'renders'/a.name
out.mkdir(parents=True,exist_ok=True)
script=base/'orbit.py'
job=dict(mode=a.mode,brief=a.brief,sha256=hashlib.sha256(script.read_bytes()).hexdigest())
if a.mode=='preview' and os.environ.get('MOTIONLAB_PREVIEW_ALLOW_NO_OIDN')=='1':
    job['allow_preview_without_oidn']=True
spec=out/'job.json'
if spec.exists() and json.loads(spec.read_text(encoding='utf8'))!=job:
    p.error('Different job. Choose another name.')
spec.write_text(json.dumps(job,ensure_ascii=False),encoding='utf8')
blender=os.environ.get('BLENDER',str(Path.home()/'.local/opt/blender-4.5.9-linux-x64/blender'))
t=time.monotonic()
subprocess.run([blender,'-b','--factory-startup','--python-exit-code','1','-P',str(script),'--',str(out),a.mode,a.brief],check=True)
if a.mode=='build':print(out/'Orbit.blend');raise SystemExit
w,h,fps,n={'smoke':(144,256,3,3),'preview':(270,480,6,60),'full':(1080,1920,30,300)}[a.mode]
if len(list((out/'frames').glob('[0-9][0-9][0-9][0-9].png')))!=n:raise RuntimeError('Incomplete frames')
tmp=out/'partial.mp4'
subprocess.run(['ffmpeg','-v','error','-y','-framerate',str(fps),'-start_number','1','-i',str(out/'frames/%04d.png'),'-an','-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-preset','fast','-crf','15','-movflags','+faststart',str(tmp)],check=True)
data=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_streams','-of','json',str(tmp)]))
v=data['streams'][0]
if (len(data['streams']),v['codec_name'],v['width'],v['height'],int(v['nb_read_frames']),v['avg_frame_rate'])!=(1,'h264',w,h,n,f'{fps}/1') or abs(float(v['duration'])-n/fps)>.001:
    raise RuntimeError('Video verification failed')
tmp.replace(out/'Orbit.mp4')
data['elapsed_this_run']=time.monotonic()-t
(out/'probe.json').write_text(json.dumps(data,indent=2))
print(out/'Orbit.mp4',w,h,fps,n,data['elapsed_this_run'])
