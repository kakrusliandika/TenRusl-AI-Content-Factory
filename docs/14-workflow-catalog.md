# 🧩 Katalog workflow v1.3.0 — aktual vs rencana
| # | Workflow | Status |
|---|---|---|
| 1 | Master orchestrator | Partial: manual and schedule draft JSON |
| 2 | Free token routing | Local-only policy endpoint; no external inference |
| 3 | Research | Planned |
| 4 | Script & storyboard | Backend template/Ollama; draft workflow |
| 5 | Visual production | Backend typography; AI visuals planned |
| 6 | Voiceover | Backend eSpeak optional |
| 7 | Subtitle | Backend SRT; transcription planned |
| 8 | Video rendering | Human approval then worker |
| 9 | QC | Backend ffprobe |
| 10 | Storage export | Manual local export |
| 11 | Approval & scheduling | Panel; no n8n approval bypass |
| 12 | YouTube | CLI private only |
| 13 | Facebook | Manual export |
| 14 | Instagram | Manual export |
| 15 | Threads | Manual export |
| 16 | TikTok | Manual export |
| 17 | SnackVideo | Manual export |
| 18 | Analytics | Planned |
| 19 | Error recovery | Backend lease/manual retry |
| 20 | Notification | Planned |
Additional importable workflow: 03-health-check.json. Existing three JSON files are retained. No claim of twenty executable workflows.

Control Center → Connections mendukung daftar workflow via n8n API key dan import starter inactive. Header Auth untuk Manual/Daily Draft memakai Factory AUTOMATION_TOKEN, bukan n8n key. Uji manual; schedule tidak aktif otomatis. Tidak ada approval/publish melalui automation token.
