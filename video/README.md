# video

Demo video for LearnLoop, Team 343, 10Alytics Global Hackathon 2026.

- `LearnLoop-Demo.mp4`: the finished demo, 66.10 seconds, 1280x720, H.264, 4,285,176 bytes (under 10 MB). A real screen recording of the fixed dashboard, page-only capture (no browser chrome, no address bar) of the same files served at https://dunoil.github.io/learnloop/, recorded with Playwright video driving a scripted tour: Nigeria KPIs and risk, switch to Ghana, charts, recommendations, switch back to Nigeria for the impact panel, and a closing view. The live URL is shown on screen for the first 6 seconds; the sandboxed recorder cannot reach external HTTPS (ERR_TUNNEL_CONNECTION_FAILED), so the identical local files were recorded instead. Captions sit in the lower third in small type (18pt, semi-transparent box) so the KPI numbers the voiceover cites stay visible.
- `script.md`: the voiceover script, 8 per-sentence clips. Line 1 frames the user as an education planner.
- `captions.srt`: burned-in captions, timed to the voiceover clips (captions.ass is the styled copy used for burning, PlayRes 1280x720).

Build intermediates (assembled narration, music bed, mixed audio, raw screen capture, per-sentence TTS clips) were removed from the repo on 29 Nov 2026 to keep it lean; the finished mp4 above is the deliverable and is untouched. The intermediates are kept in the project workspace, not in the repo.

Measured on the finished file: loudness -15.32 LUFS integrated, true peak -0.76 dB (two-pass loudnorm to -14 LUFS; the TTS crest factor limits the result to -15.32, still about -14 and better than the v1 -15.94). Every number spoken or captioned comes from `app/data/model_outputs.json` and `data/DATA-SUMMARY.md` only. No em dash or en dash characters anywhere.
