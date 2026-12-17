# usage: SKIT_WORK=<skit dir> PERI_DIR=<peri dir> bash finish.sh <cover-seconds>
set -e
cd "$SKIT_WORK"
python3 src/audio_numbers.py . mix.wav
python3 src/comp_numbers.py video.mp4
J=$(ffmpeg -hide_banner -i mix.wav -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
g(){ echo "$J" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
ffmpeg -y -hide_banner -loglevel error -i video.mp4 -i mix.wav -map 0:v -map 1:a -c:v copy \
 -af "loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true,alimiter=limit=0.82:level=false,aresample=48000" \
 -c:a aac -b:a 192k -ar 48000 -movflags +faststart -shortest final.mp4
ffmpeg -y -hide_banner -loglevel error -ss "$1" -i final.mp4 -frames:v 1 -q:v 2 cover.jpg
ffprobe -v error -show_entries format=duration:stream=codec_name,width,height,r_frame_rate -of compact final.mp4
ffmpeg -hide_banner -i final.mp4 -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2
mkdir -p qa; ffmpeg -y -hide_banner -loglevel error -i final.mp4 -vf "fps=1/1.7,scale=216:384,tile=8x3" -frames:v 1 qa/contact.png
echo FINISHED
