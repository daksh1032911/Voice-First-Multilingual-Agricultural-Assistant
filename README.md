# AgriVoice — demonstration MVP
Requires Python 3.9+ and Chrome or Edge. No pip packages. On Windows double-click START.bat or run `python app.py` and open http://localhost:8000. Allow microphone permission. Run `python test.py` for routing tests.

## Architecture
Browser ASR → reviewed transcript → HTTP POST /api/ask → keyword intent routing → approved demo referral records OR live tools → deterministic response / refusal → browser TTS. GET /api/stats returns session metrics; GET /api/knowledge returns source register. POST /api/approve accepts token and record. Set ADMIN_TOKEN before launch to enable approval. Records require id, keywords (array), en, hi, mr, publisher, url, intent. Only approve independently reviewed content. Logs are in memory and contain no raw question/audio.

## Demo sequence
Select Marathi, ask कापूस; show referral and source. Ask पीएम किसान. Ask हवामान with Nagpur as city (internet required). Ask pesticide dosage to show refusal. Show dashboard. Speak a question and review transcript; play answer.

## Live data
Open-Meteo geocoding/current weather (not IMD advisory). For optional mandi lookup set DATA_GOV_API_KEY environment variable; use English commodity name and district. API availability/schema not verified. No fake prices. Weather and speech require connectivity; installed voices vary. Market answer currently English only.

## Blueprint mapping and limitations
1 browser channel, not WhatsApp; 2 browser ASR, no confidence benchmark; 3 keyword intent; 4 curated multilingual templates, no translation model; 5 small JSON source register, no PDF ingestion; 6 no embeddings/vector DB; 7 keyword retrieval, no hybrid reranking; 8 live weather and optional mandi adapter; 9 deterministic templates, no LLM; 10 heuristic gate and chemical refusal; 11 browser TTS; 12 consent and minimal logs, no legal review; 13 routing tests and session dashboard; 14 local token-protected approval, no full RBAC. Source links are referral destinations, not independently verified evidence passages. Seed approval is demo-only. No production claims, no expert review or field pilot. WER, translation quality, Recall@5, faithfulness and field latency remain unmeasured. WhatsApp requires Meta credentials, public HTTPS webhook, audio processing and policy review. Production roadmap: verified licensed documents, multilingual embeddings and reranker, grounded LLM, ASR/TTS benchmarking, WhatsApp integration, privacy review and field pilot.
