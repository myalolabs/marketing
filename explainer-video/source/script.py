SCENES = [
 ("hook",     "Every conversation you have with A.I. teaches it something about you. Your stories. Your preferences. Your life."),
 ("problem",  "But today, that memory is locked inside one company's servers. Switch assistants, and you start from zero. Your mind is rented, scattered, and owned by someone else."),
 ("reveal",   "Meet Myalo Labs. We are engineering a virtual brain that belongs to you. Personal, protected, and living securely in the cloud."),
 ("plugin",   "Your brain plugs into any A.I. Claude, ChatGPT, Copilot, or whatever comes next. Each one draws on just the context a conversation needs, and only with your permission."),
 ("years",    "In our first beta, your brain is organized into one hundred parts. One for each year of your life, from year one to year one hundred."),
 ("layers",   "Every year has three layers. Public, for what you share with the world. Private, for the people you trust. And secret, sealed for you alone."),
 ("fill",     "You fill your brain your way. Speak your memories aloud. Upload photos, documents, videos, and audio. Or connect your apps through our A.P.I."),
 ("learns",   "Memory by memory, your virtual brain learns your story, your voice, and your values. A reflection of you, giving every A.I. the context it has always been missing."),
 ("humanoid", "Next, your brain steps into the physical world, becoming the mind of your own personal humanoid. One brain, from your phone to your home."),
 ("legacy",   "And one day, it becomes your legacy. Your virtual brain lives on, so the people you love can still hear your stories, your advice, and your way of seeing the world."),
 ("close",    "Myalo Labs. Your mind. Your memory. Forever yours."),
]
# Caption text (display spelling)
def caption(t):
    return t.replace("A.I.","AI").replace("A.P.I.","API").replace("Myalo Labs","MyaloLabs")
