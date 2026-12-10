# Audio chain for the akhdan video

1. `arnndn` (RNNoise, richardpl/arnndn-models `std.rnnn`, mix 0.85) + light `afftdn` (nf -35, nr 8) after a 80 Hz high-pass.
2. Speech gate: audio is kept only inside Russian word spans from Whisper word timestamps
   (word −0.10 s … +0.18 s, spans closer than 0.25 s merged) plus the Arabic Quran quotes
   (62.9–66.8 s, 193.4–194.8 s); everything else — the original English lecture underneath the
   dub and the audience — is faded out with 40 ms ramps.
3. Mastering: EQ (+1.5 dB @180 Hz, +2 dB @3.2 kHz), de-esser, compressor 2.5:1, loudnorm −14 LUFS,
   0.5 s lead-in.

Result: English in pauses −20…−26 dB, Arabic quote and Russian speech unchanged (Whisper 97% match).
Under the Russian voice the English original is ~20 dB lower and masked; removing it there would need
two-speaker separation (ML) and costs quality.
