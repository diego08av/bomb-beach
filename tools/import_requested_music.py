"""Download the public audio explicitly requested by Diego and prepare game audio."""
from pathlib import Path
import hashlib,json,subprocess
import yt_dlp
import imageio_ffmpeg

ROOT=Path(__file__).resolve().parents[1]
cache=ROOT/'.media-cache';cache.mkdir(exist_ok=True)
url='https://www.youtube.com/watch?v=3YVrTDggKxM'
options={'format':'bestaudio/best','noplaylist':True,'outtmpl':str(cache/'requested-theme.%(ext)s'),
         'js_runtimes':{'node':{}},'quiet':True,'noprogress':True}
with yt_dlp.YoutubeDL(options) as downloader:
    info=downloader.extract_info(url,download=True)
    downloaded=Path(downloader.prepare_filename(info))
output=ROOT/'assets/music/theme.ogg'
subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-hide_banner','-loglevel','error','-y','-i',str(downloaded),
                '-vn','-map_metadata','-1','-af','loudnorm=I=-18:TP=-2:LRA=11','-ar','44100','-ac','2',
                '-c:a','libvorbis','-q:a','5',str(output)],check=True)
metadata={'title':info.get('title'),'channel':info.get('channel'),'duration_seconds':info.get('duration'),
          'source_url':url,'requested_by':'Diego','imported_on':'2026-11-15',
          'usage':'Trilha solicitada para a cópia local de Bomb Beach.',
          'redistribution_license':'Não verificada; a solicitação de uso local não é uma licença de redistribuição.',
          'sha256':hashlib.sha256(output.read_bytes()).hexdigest()}
(ROOT/'assets/music/theme-source.json').write_text(json.dumps(metadata,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:metadata[k] for k in ('title','channel','duration_seconds','sha256')},ensure_ascii=False))
print(f'Trilha pronta: {output} ({output.stat().st_size/1024/1024:.1f} MiB)')
