# Troubleshooting

## Noise cancellation support

The project uses an optional LiveKit noise-cancellation plugin.

If the plugin isn’t installed, the agent still runs, but without enhanced noise cancellation.

## TTS voice sounds wrong / missing Hindi

Set:

- `ELEVENLABS_VOICE_EN_IN` for Indian English
- `ELEVENLABS_VOICE_HI` for Hindi

If these are not set, the project falls back to a default Cartesia voice in `src/livekit_manager.py`.

## Scope boundaries seem too strict or too loose

Scope enforcement is currently implemented as:

- Scenario redirect phrase + keyword heuristic in `src/scope_validator.py`
- Prompt-bound scenario instructions in `config/prompts/*_system_prompt.txt`

To improve accuracy, add more keywords to `out_of_scope_topics` / `escalation_triggers` in the scenario YAML files.

