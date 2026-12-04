# MyaloLabs explainer: voice-over script for a premium voice or voice actor

**Brief:** Female, British English (London / RP, modern, not posh). Energetic, warm, confident, "smart friend who's excited to show you something", in the style of a premium tech-launch film. Pace about 160 words a minute, which comes to about 1:40 with the music. Smile in the voice. Never shout.

**How to read the marks**
- **Bold** = stress this word.
- `/` = a short breath pause, `//` = a longer beat (let the music hit).
- `[excited]`, `[warm]`, `[confident]`, `[softly]`, `[playful]` = delivery direction. Eleven v3 reads square-bracket audio tags like these as performance cues, so the lines can be pasted in as they are. A human actor reads them as stage directions.
- Say "AI" as **A-I** and "API" as **A-P-I**. MyaloLabs is said **MY-a-lo Labs**. Confirm the pronunciation you want and change this line if it's different.
- Each scene should be recorded as a separate take, so it can be timed to the cuts.

---

**1. Hook** (0:00, chat bubbles)
[warm] Every conversation you have with **A-I** / teaches it something about **you**. // [excited] Your **stories**. / Your **preferences**. / Your **life**.

**2. Problem** (0:07, locked server)
[confident] But **today**? / That memory is **locked** inside one company's servers. / Switch assistants, / and you start from **zero**. // [playful] Your mind is **rented**, / **scattered**, / and owned by **someone else**.

**3. Reveal** (0:17, brain forms, big hit)
[excited] Meet **MyaloLabs**! // We're engineering a **virtual brain** / that belongs to **you**. / **Personal**. / **Protected**. / And living securely in the **cloud**.

**4. Plug into any AI** (0:25)
[confident] Your brain plugs into **any** A-I. / Claude, / ChatGPT, / Copilot, / [excited] or **whatever comes next**! // Each one draws on **just** the context a conversation needs, / and **only** with **your** permission.

**5. 100 year-parts** (0:37, grid fills)
In our first **beta**, / your brain is organised into **one hundred** parts. / One for **every year** of your life, / [excited] from year **one**, / to year **one hundred**!

**6. Three layers** (0:46)
Every year has **three** layers. / **Public**, for what you share with the world. / **Private**, for the people you trust. / [softly] And **secret**, / sealed for **you** alone.

**7. Fill your brain** (0:54)
[excited] Fill your brain **your** way! / **Speak** your memories out loud. / **Upload** photos, documents, videos, and audio. / Or **connect** your apps through our **A-P-I**.

**8. It learns you** (1:03)
[warm] Memory by memory, / your virtual brain learns your **story**, / your **voice**, / and your **values**. // A **reflection** of you, / [confident] giving every A-I the context it has **always** been missing!

**9. Humanoids** (1:13, big hit)
[playful] Next? // [excited] Your brain steps into the **physical world**, / becoming the mind of your very own **personal humanoid**. / One brain, / from your **phone** / to your **home**!

**10. Legacy** (1:22, music pulls back)
[softly] And one day, / it becomes your **legacy**. // [warm] Your virtual brain **lives on**, / so the people you love / can still hear your **stories**, / your **advice**, / and your way of **seeing the world**.

**11. Close** (1:32, final hit)
[confident] **MyaloLabs**. // Your **mind**. / Your **memory**. // [warm] Forever **yours**.

---

**Plain version** (for tools that don't take tags): the same lines with the brackets, slashes and asterisks removed. The text is also in `source/script.py`.

**To use a new recording:** export one WAV per scene, named `hook.wav` … `close.wav`, into the `audio/` folder that `source/render.py` reads, update `durations.json` there with each take's length in seconds, then re-run `audio_mix_energetic.py` and the render. The scene lengths adjust to the recording automatically.
