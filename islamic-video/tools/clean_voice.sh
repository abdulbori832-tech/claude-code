#!/usr/bin/env bash
# Очистка озвучки: срез гула, спектральное шумоподавление (обучение на паузе),
# EQ, компрессия, гейт после компрессора, де-эссер, громкость −14 LUFS + лимитер.
# Использование: tools/clean_voice.sh вход.(mp3|mp4|wav) выход.wav [начало_паузы конец_паузы]
set -euo pipefail
IN="$1"; OUT="$2"; NS="${3:-}"; NE="${4:-}"
TMP=$(mktemp -d)
ffmpeg -loglevel error -y -i "$IN" -vn -ac 1 -ar 48000 -c:a pcm_s16le "$TMP/raw.wav"
CMDS=""
if [ -n "$NS" ]; then printf '%s afftdn sample_noise start;\n%s afftdn sample_noise stop;\n' "$NS" "$NE" > "$TMP/cmds.txt"; CMDS="asendcmd=f=$TMP/cmds.txt,"; fi
cat > "$TMP/chain.txt" <<C
highpass=f=90:poles=2,highpass=f=90:poles=2,${CMDS}afftdn@afftdn=nr=24:nf=-52:tn=1,equalizer=f=180:t=q:w=1.0:g=-3,equalizer=f=400:t=q:w=1.2:g=-1.5,acompressor=threshold=0.08:ratio=1.8:attack=15:release=220:makeup=1,agate=threshold=0.025:ratio=4:range=0.08:attack=5:release=280:knee=3,equalizer=f=3500:t=q:w=1.0:g=2.5,equalizer=f=10000:t=q:w=1.2:g=1.5,deesser=i=0.35
C
ffmpeg -loglevel error -y -i "$TMP/raw.wav" -filter_script:a "$TMP/chain.txt" -c:a pcm_s16le "$TMP/p.wav"
I=$(ffmpeg -hide_banner -i "$TMP/p.wav" -af ebur128 -f null - 2>&1 | grep -E "^\s+I:" | tail -1 | awk '{print $2}')
G=$(python3 -c "print(round(-14.0-($I),2))")
ffmpeg -loglevel error -y -i "$TMP/p.wav" -af "volume=${G}dB,alimiter=limit=0.84:attack=3:release=60:level=false" -c:a pcm_s16le "$OUT"
rm -rf "$TMP"
echo "готово: $OUT (усиление ${G} дБ)"
