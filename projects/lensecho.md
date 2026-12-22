# LensEcho

LensEcho is a development prototype for Ray-Ban Meta Gen 3, iPhone, and Apple Watch. Pressing the glasses’ capture button sends a photo and a configured prompt to a Codex conversation. The bridge turns the reply into speech, and iPhone plays it through the glasses over Bluetooth.

![LensEcho iPhone app in the simulator: home screen and audio settings](../assets/lensecho-screens.png)

## What I built

- An iPhone companion that handles photo capture, chat selection, answer history, and Bluetooth playback.
- Persian voice follow-ups with a spoken transcript review before the app sends the question into the same conversation.
- An Apple Watch companion that syncs answers for reading and controls playback through iPhone.
- A bridge for macOS or Linux that brings together Codex, speech recognition, and Piper speech synthesis.

**Stack** · Swift, watchOS, Meta Wearables Device Access Toolkit, Node.js, Codex, and Piper.

[Back to the project portfolio](../PROJECTS.md)
