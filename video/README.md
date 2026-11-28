# video

Demo video for LearnLoop, Team 343, 10Alytics Global Hackathon 2026.

- `LearnLoop-Demo.mp4`: the finished demo, 66.10 seconds, 1280x720, H.264, 4,285,176 bytes (under 10 MB). A real screen recording of the fixed dashboard, page-only capture (no browser chrome, no address bar) of the same files served at https://dunoil.github.io/learnloop/, recorded with Playwright video driving a scripted tour: Nigeria KPIs and risk, switch to Ghana, charts, recommendations, switch back to Nigeria for the impact panel, and a closing view. The live URL is shown on screen for the first 6 seconds; the sandboxed recorder cannot reach external HTTPS (ERR_TUNNEL_CONNECTION_FAILED), so the identical local files were recorded instead. Captions sit in the lower third in small type (18pt, semi-transparent box) so the KPI numbers the voiceover cites stay visible.
- `script.md`: the voiceover script, 8 per-sentence clips. Line 1 frames the user as an education planner.
- `captions.srt`: burned-in captions, timed to the voiceover clips (captions.ass is the styled copy used for burning, PlayRes 1280x720).
- `tts/`: the 8 per-sentence TTS clips (free built-in TTS, voice Mara, Steady Blanket, avocado_v2:vdc_13453). Clip 1 was re-recorded for the planner framing.
- `narration.wav`: the assembled narration (clips joined with 0.6s gaps, 1.08x tempo, within the 1.15x limit), 62.26 seconds.
- `music.wav`: a soft ambient pad synthesized with ffmpeg (sine tones, low volume), used as the music bed. Voice mean volume -25.6 dB, music mean volume -42.0 dB.
- `final-audio.wav`: the mixed narration plus music bed, 66.03 seconds.
- `raw-screen.mp4`: the unedited screen recording (66.03s), kept for reference. The tour script is `hidden_files/record-tour.py` in the goal workspace.

Measured on the finished file: loudness -15.32 LUFS integrated, true peak -0.76 dB (two-pass loudnorm to -14 LUFS; the TTS crest factor limits the result to -15.32, still about -14 and better than the v1 -15.94). Every number spoken or captioned comes from `app/data/model_outputs.json` and `data/DATA-SUMMARY.md` only. No em dash or en dash characters anywhere.
