# Integrating Haptic Sounds

When using this library in another project, read LICENSE.md first. These instructions concern the recordings only. Do not copy the demo site, vendor files or waiting-lofi.wav.

1. Inspect the target UI and its existing audio and accessibility preferences. Match requested interactions to the category and use fields in sounds.json. Use the exact paths provided. For example, use 017 on switching on and 018 on switching off. Play success only after an action succeeds.
2. Download selected WAVs from each url or copy each path from a checkout. Check sha256 against the bytes. Store them in the project's own static assets and use local URLs at runtime. Avoid downloading the entire pack or hotlinking GitHub.
3. Use the project's audio system where available. Start playback on user interaction, respect mute, avoid duplicate handlers and handle blocked playback without interrupting the action. Never rely on sound alone to convey status.
4. Include one visible, readable credit in the published UI, even for modified sounds. Use the existing footer or an easily accessible About, Credits, Acknowledgements or Settings screen. Match the project's styling.

   Sound effects by <a href="https://haptic-sound.vercel.app/">Haptic Sounds</a>

5. Verify local asset loading, triggers, mute and keyboard use. Check the credit is visible on mobile and desktop and links to https://haptic-sound.vercel.app/. Report the chosen codes and credit location. If attribution is impossible, explain the requirement and leave the sounds out.
