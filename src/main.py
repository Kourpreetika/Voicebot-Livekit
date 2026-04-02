"""LiveKit multilingual voicebot — assignment entrypoint."""

from __future__ import annotations

import logging
import os
import sys
import time
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[1]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))
if str(_ROOT / "src") not in sys.path:
    sys.path.insert(0, str(_ROOT / "src"))

from dotenv import load_dotenv

load_dotenv(_ROOT / ".env.local")
load_dotenv(_ROOT / ".env")

from config.settings import AppSettings, get_scenario_config, load_system_prompt
from conversation_manager import ConversationManager
from language_detector import detect_language, language_instruction
from livekit_manager import build_session, load_vad
from scope_validator import ScopeValidator

from livekit import rtc
from livekit.agents import Agent, AgentServer, JobContext, cli, llm, room_io
from livekit.agents.types import FlushSentinel

try:
    # Optional plugin. If missing, the agent still runs (without enhanced noise cancellation).
    from livekit.plugins import noise_cancellation  # type: ignore
except ImportError:  # pragma: no cover
    noise_cancellation = None  # type: ignore

from livekit.plugins import silero

logger = logging.getLogger("voicebot")


def _configure_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
    )


def _extract_explicit_language_preference(text: str) -> str | None:
    """
    Detect explicit language preference requests independent of language detection.
    """
    t = (text or "").strip().lower()
    if not t:
        return None

    hindi_markers = (
        "hindi",
        "हिंदी",
        "हिन्दी",
        "hindi mein",
        "हिंदी में",
        "हिन्दी में",
    )
    english_markers = (
        "english",
        "अंग्रेज़ी",
        "अंग्रेजी",
        "english please",
    )

    if any(m in t for m in hindi_markers):
        return "hi"
    if any(m in t for m in english_markers):
        return "en"
    return None


class VoicebotAgent(Agent):
    """Scenario-bound agent with language hints, scope nudges, and audit logging."""

    def __init__(
        self,
        instructions: str,
        conv: ConversationManager,
        scope: ScopeValidator,
        third_language_code: str | None,
        voice_en_in: str,
        voice_hi: str,
    ) -> None:
        super().__init__(instructions=instructions)
        self._conv = conv
        self._scope = scope
        self._third = third_language_code
        self._voice_en_in = voice_en_in
        self._voice_hi = voice_hi
        self._pending_user_turn_started_at: float | None = None

    def _update_tts_for_language(self, lang: str) -> None:
        """
        Update TTS runtime options per detected language so voice output actually switches.
        """
        tts_engine = self.tts
        if not tts_engine or not hasattr(tts_engine, "update_options"):
            return

        # Prefer explicit Hindi voice for Hindi turns; otherwise default to English voice.
        if lang == "hi":
            target_voice = self._voice_hi or self._voice_en_in
            target_lang = "hi"
        else:
            target_voice = self._voice_en_in or self._voice_hi
            target_lang = "en"

        # Update only when we have a configured voice id.
        if not target_voice:
            return
        try:
            tts_engine.update_options(voice=target_voice, language=target_lang)
        except Exception:
            logger.exception("failed to update TTS options", extra={"lang": lang})

    async def on_enter(self) -> None:
        await self.session.generate_reply(
            instructions=(
                "Greet briefly in Indian English. Say you can help in English or Hindi, "
                "and ask what brings them in today."
            ),
        )

    async def on_exit(self) -> None:
        self._conv.write_session_end()

    async def on_user_turn_completed(
        self,
        turn_ctx: llm.ChatContext,
        new_message: llm.ChatMessage,
    ) -> None:
        text = new_message.text_content() or ""
        explicit_pref = _extract_explicit_language_preference(text)
        lang = explicit_pref or detect_language(text, self._third)
        if lang != "und":
            self._conv.set_language(lang)
            self._update_tts_for_language(lang)
        self._pending_user_turn_started_at = time.time()
        self._conv.append_turn(
            "user",
            text,
            language=lang if lang != "und" else self._conv.ctx.current_language,
        )
        self._conv.update_sentiment_from_user_text(text)

        hints: list[str] = []
        if lang == "hi":
            hints.append(
                "IMPORTANT: For this turn, respond only in Hindi using natural conversational style. "
                "Do not switch to English unless the user explicitly requests English."
            )
        elif lang == "en":
            hints.append(
                "IMPORTANT: For this turn, respond in English (Indian English style)."
            )
        else:
            hints.append(language_instruction("und"))

        esc = self._scope.user_hits_escalation_topic(text)
        out = self._scope.user_is_out_of_scope(text)
        if not esc.allowed or not out.allowed:
            hints.append(
                "The user touched a restricted topic. Do not provide pricing, legal, or binding commitments. "
                f"Use this redirect style: {self._scope.redirect_phrase}"
            )
            self._conv.record_topic("escalation_candidate")

        if hints:
            turn_ctx.add_message(role="system", content=" ".join(hints))

    async def llm_node(self, chat_ctx: llm.ChatContext, tools: list[llm.Tool], model_settings):
        buf: list[str] = []
        first_chunk_seen = False

        async def _collect():
            nonlocal first_chunk_seen
            async for chunk in Agent.default.llm_node(self, chat_ctx, tools, model_settings):
                if not first_chunk_seen and self._pending_user_turn_started_at is not None:
                    # Approximate end-to-end response latency for this turn.
                    elapsed_ms = (time.time() - self._pending_user_turn_started_at) * 1000.0
                    self._conv.add_turn_latency_ms(elapsed_ms)
                    self._pending_user_turn_started_at = None
                    first_chunk_seen = True
                if isinstance(chunk, FlushSentinel):
                    yield chunk
                    continue
                if isinstance(chunk, str):
                    buf.append(chunk)
                elif isinstance(chunk, llm.ChatChunk) and chunk.delta and chunk.delta.content:
                    buf.append(chunk.delta.content)
                yield chunk

        async for item in _collect():
            yield item

        combined = "".join(buf).strip()
        if combined:
            leak = self._scope.assistant_leaks_scope(combined)
            if not leak.allowed:
                logger.warning("assistant_scope_flag %s", leak.reason)
            self._conv.append_turn(
                "assistant",
                combined,
                language=self._conv.ctx.current_language,
            )


server = AgentServer()
server.setup_fnc = load_vad


def _build_instructions(settings: AppSettings) -> str:
    base = load_system_prompt(settings.scenario)
    extra = get_scenario_config(settings.scenario)
    third = settings.third_language_code
    lines = [base, f"\nScenario config: {extra.get('display_name', settings.scenario)}"]
    if third:
        lines.append(
            f"If the user speaks language code {third}, respond in that language when confident, "
            "otherwise offer English or Hindi."
        )
    return "\n".join(lines)


@server.rtc_session(agent_name=os.getenv("AGENT_NAME", "voicebot-screening"))
async def entrypoint(ctx: JobContext) -> None:
    _configure_logging()
    settings = AppSettings()
    if settings.openai_api_key:
        os.environ.setdefault("OPENAI_API_KEY", settings.openai_api_key)

    scenario_cfg = get_scenario_config(settings.scenario)
    conv = ConversationManager(scenario=settings.scenario, log_dir=_ROOT / "logs")
    scope = ScopeValidator(scenario_cfg)
    instructions = _build_instructions(settings)

    # Some LiveKit worker modes may not run `server.setup_fnc` reliably for every job.
    # Ensure VAD exists so session dispatch doesn't fail with KeyError.
    try:
        vad = ctx.proc.userdata.get("vad")  # type: ignore[union-attr]
    except AttributeError:
        vad = None
    if vad is None:
        vad = silero.VAD.load()
        try:
            ctx.proc.userdata["vad"] = vad  # type: ignore[index]
        except Exception:
            # If userdata isn't mutable, we still pass `vad` to the session below.
            pass

    ctx.log_context_fields = {"room": ctx.room.name, "conversation_id": conv.ctx.conversation_id}

    session = build_session(
        openai_model=settings.openai_model,
        voice_en_in=settings.elevenlabs_voice_en_in,
        voice_hi=settings.elevenlabs_voice_hi,
        vad=vad,
    )

    try:
        await session.start(
            room=ctx.room,
            agent=VoicebotAgent(
                instructions=instructions,
                conv=conv,
                scope=scope,
                third_language_code=settings.third_language_code,
                voice_en_in=settings.elevenlabs_voice_en_in,
                voice_hi=settings.elevenlabs_voice_hi,
            ),
            room_options=room_io.RoomOptions(
                audio_input=room_io.AudioInputOptions(
                    noise_cancellation=(
                        lambda params: (
                            noise_cancellation.BVCTelephony()
                            if params.participant.kind == rtc.ParticipantKind.PARTICIPANT_KIND_SIP
                            else noise_cancellation.BVC()
                        )
                    )
                    if noise_cancellation
                    else None
                ),
            ),
        )
    except Exception:
        logger.exception("session.start failed")
        raise
    try:
        await ctx.connect()
    except Exception:
        logger.exception("ctx.connect failed")
        raise


if __name__ == "__main__":
    _configure_logging()
    cli.run_app(server)
