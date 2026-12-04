# MyaloLabs explainer video: script and storyboard

Length: 1:49 · 1920x1080, 30 fps, H.264/AAC · Voice: British English female narrator (Kokoro TTS voice "bf_emma", offline), calm and friendly; "AI" and "API" are spoken as letters · Music: original ambient pad generated for this video, ducked under the voice.

| # | Time | Scene | Narration | Visuals |
|---|---|---|---|---|
| 1 | 0:00–0:08 | hook | Every conversation you have with AI teaches it something about you. Your stories. Your preferences. Your life. | Chat bubbles (a user planning a parent's birthday); memory dots float up from each message. 'Your stories. Your preferences. Your life.' |
| 2 | 0:08–0:19 | problem | But today, that memory is locked inside one company's servers. Switch assistants, and you start from zero. Your mind is rented, scattered, and owned by someone else. | 'You' sends memory into AI Company A's server, which locks (red padlock). Switching to Company B shows 'Starting from zero'. 'Rented. Scattered. Owned by someone else.' |
| 3 | 0:19–0:28 | reveal | Meet MyaloLabs. We are engineering a virtual brain that belongs to you. Personal, protected, and living securely in the cloud. | Scattered particles assemble into a glowing neural-network brain. MyaloLabs wordmark (cyan to violet). Chips: Personal / Protected / Lives in the cloud. |
| 4 | 0:28–0:41 | plugin | Your brain plugs into any AI. Claude, ChatGPT, Copilot, or whatever comes next. Each one draws on just the context a conversation needs, and only with your permission. | Brain at center, dashed links to chips: Claude, ChatGPT, Copilot, Your next AI. Context pulses outward. 'Context on demand' + green lock 'Only with your permission'. |
| 5 | 0:41–0:50 | years | In our first beta, your brain is organized into one hundred parts. One for each year of your life, from year one to year one hundred. | A 20x5 grid of 100 cells fills in sequence, numbered 1 to 100, with a Year 1 to Year 100 timeline. Chip: Beta brain model. |
| 6 | 0:50–0:59 | layers | Every year has three layers. Public, for what you share with the world. Private, for the people you trust. And secret, sealed for you alone. | A 'Year 27' card branches into three layers: Public (green globe), Private (amber people), Secret (red lock). |
| 7 | 0:59–1:10 | fill | You fill your brain your way. Speak your memories aloud. Upload photos, documents, videos, and audio. Or connect your apps through our API. | Input icons light up (Voice, Photos, Documents, Videos, Audio, API) and stream particles into the brain, which lights up node by node. |
| 8 | 1:10–1:21 | learns | Memory by memory, your virtual brain learns your story, your voice, and your values. A reflection of you, giving every AI the context it has always been missing. | Brain fully lit, surrounded by chips: memories, story, voice, values. 'A reflection of you', 'The context every AI has been missing'. |
| 9 | 1:21–1:30 | humanoid | Next, your brain steps into the physical world, becoming the mind of your own personal humanoid. One brain, from your phone to your home. | Roadmap bar (Phase 2 active). The brain flies into the head of a friendly humanoid robot. 'One brain, from your phone to your home'. |
| 10 | 1:30–1:41 | legacy | And one day, it becomes your legacy. Your virtual brain lives on, so the people you love can still hear your stories, your advice, and your way of seeing the world. | Roadmap bar (Phase 3 active). Brain glows violet/pink; loved ones below connected by soft threads. Chips: Your stories / Your advice / Your way of seeing the world. |
| 11 | 1:41–1:49 | close | MyaloLabs. Your mind. Your memory. Forever yours. | Brain + MyaloLabs wordmark. 'Your mind. Your memory. Forever yours.' 'Building the virtual brain · Beta coming soon'. |

## Files

- `myalolabs-explainer.mp4` — captions burned in (best for social clips).
- `myalolabs-explainer-github.mp4` — under 10 MB, opens on the thumbnail for 1.2 s; for GitHub READMEs.
- `myalolabs-explainer-clean.mp4` — no burned-in captions; upload with `myalolabs-explainer.srt` on YouTube.
- `thumbnail.png` — 1920x1080 YouTube thumbnail.
- `source/` — Python renderer (cairo), script, and audio mix so the video can be re-cut.

## Suggested YouTube title and description

**Title:** MyaloLabs: A Virtual Brain You Own, for Any AI

**Description:** Every conversation with AI teaches it something about you, but that memory is locked inside one company's servers. MyaloLabs is engineering a personal virtual brain that lives securely in the cloud, belongs to you, and plugs into any AI: Claude, ChatGPT, Copilot, and whatever comes next. In our beta, your brain is organized into 100 year-parts, each with public, private and secret layers, filled by voice, photos, documents, video, audio, or API. Next: the brain of your personal humanoid. One day: a legacy your loved ones can still talk to.

## To regenerate

`python3 tts.py bf_emma en-gb` records the narration; `python3 render.py part <i> 4 1` renders a quarter of the frames (needs cairocffi + ffmpeg); `audio_mix.py` builds the soundtrack from the narration WAVs. Edit `script.py` to change narration and `render.py` for visuals.
