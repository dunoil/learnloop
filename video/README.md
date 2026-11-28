# video

Demo video for LearnLoop, Team 343, 10Alytics Global Hackathon 2026.

- `LearnLoop-Demo.mp4`: the finished demo, 65.87 seconds, 1280x720, H.264, 3,138,047 bytes (under 10 MB). A real screen recording of the live dashboard running on a local server in a real browser window (Xvfb plus ffmpeg x11grab, Playwright driving a scripted tour): Nigeria KPIs and risk, switch to Ghana, charts, recommendations, switch back to Nigeria for the impact panel, and a closing view.
- `script.md`: the voiceover script, 132 words in 8 per-sentence clips.
- `captions.srt`: burned-in captions, timed to the voiceover clips.
- `tts/`: the 8 per-sentence TTS clips (free built-in TTS, voice Mara, Steady Blanket, avocado_v2:vdc_13453).
- `narration.wav`: the assembled narration (clips joined with 0.6s gaps, 1.08x tempo, within the 1.15x limit). Raw speech pace 139.8 wpm.
- `music.wav`: a soft ambient pad synthesized with ffmpeg (sine tones, low volume), used as the music bed. Voice mean volume -25.6 dB, music mean volume -42.0 dB.
- `final-audio.wav`: the mixed narration plus music bed.
- `raw-screen.mp4`: the unedited screen recording (65.87s), kept for reference.

Measured on the finished file: loudness -14.41 LUFS integrated, true peak -1.73 dB. Every number spoken or captioned comes from `app/data/model_outputs.json` and `data/DATA-SUMMARY.md` only. No em dash or en dash characters anywhere.
