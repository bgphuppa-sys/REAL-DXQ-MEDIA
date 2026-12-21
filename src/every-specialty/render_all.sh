cd /tmp/claude-0/s/393412763646/scratchpad/spec
for e in sodium bp fever ankles; do EP=$e SPP=16 PCT=100 ../bpyenv/bin/python src/build.py 2>&1 | grep -E "STILL|BUILD|Error|Traceback"; done
echo RENDER_ALL_DONE
