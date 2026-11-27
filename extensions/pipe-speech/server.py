"""Private-network offline Chinese speech service. No outgoing requests or persisted recordings."""
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import io,json,os,wave,threading,tempfile,subprocess
from vosk import Model,KaldiRecognizer,SetLogLevel
SetLogLevel(-1)
model=Model(os.environ.get('PIPE_SPEECH_MODEL','/model'));gate=threading.BoundedSemaphore(2)
class Handler(BaseHTTPRequestHandler):
 def log_message(self,*args):pass
 def result(self,status,body):
  value=json.dumps(body,ensure_ascii=False).encode();self.send_response(status);self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('Content-Length',str(len(value)));self.end_headers();self.wfile.write(value)
 def do_GET(self):self.result(200 if self.path=='/health' else 404,{'ready':True,'engine':'Vosk','model':'vosk-model-small-cn-0.22'})
 def do_POST(self):
  if self.path not in ('/transcribe','/transcribe-media'):return self.result(404,{'error':'unknown path'})
  length=int(self.headers.get('Content-Length','0'))
  if not 0<length<=8*1024*1024:return self.result(413,{'error':'1 byte to 8 MB required'})
  if not gate.acquire(blocking=False):return self.result(429,{'error':'busy'})
  try:
   self.connection.settimeout(40)
   content=self.rfile.read(length)
   if self.path=='/transcribe-media':
    with tempfile.TemporaryDirectory(prefix='wecom-voice-') as folder:
     source=os.path.join(folder,'voice.bin');target=os.path.join(folder,'voice.wav')
     with open(source,'wb') as stream:stream.write(content)
     subprocess.run(['ffmpeg','-nostdin','-v','error','-protocol_whitelist','file,pipe','-format_whitelist','wav,mp3,ogg,amr,aac,mov,matroska,webm','-i',source,'-t','61','-vn','-ac','1','-ar','16000','-c:a','pcm_s16le',target],check=True,timeout=25,capture_output=True)
     with open(target,'rb') as stream:content=stream.read(2*1024*1024)
   with wave.open(io.BytesIO(content),'rb') as wav:
    if wav.getnchannels()!=1 or wav.getsampwidth()!=2 or wav.getframerate()!=16000 or wav.getnframes()>16000*180:raise ValueError('Use mono 16kHz 16bit PCM WAV, at most 180 seconds')
    recognizer=KaldiRecognizer(model,16000);parts=[]
    while True:
     data=wav.readframes(4000)
     if not data:break
     if recognizer.AcceptWaveform(data):parts.append(json.loads(recognizer.Result()).get('text',''))
    parts.append(json.loads(recognizer.FinalResult()).get('text',''))
    self.result(200,{'text':''.join(parts).replace(' ',''),'engine':'vosk','reviewRequired':True})
  except Exception:self.result(400,{'error':'Invalid or unsupported audio'})
  finally:gate.release()
ThreadingHTTPServer(('0.0.0.0',8766),Handler).serve_forever()
