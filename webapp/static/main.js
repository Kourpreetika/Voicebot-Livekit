(function () {
  const connectBtn = document.getElementById("connectBtn");
  const disconnectBtn = document.getElementById("disconnectBtn");
  const participantInput = document.getElementById("participantName");
  const roomInput = document.getElementById("roomName");
  const scenarioEl = document.getElementById("scenario");
  const connectionEl = document.getElementById("connection");
  const speakingEl = document.getElementById("speaking");
  const eventsEl = document.getElementById("events");
  const remoteAudio = document.getElementById("remoteAudio");

  let room = null;
  let lkUrl = null;

  function addEvent(message) {
    const p = document.createElement("p");
    p.className = "event-line";
    const ts = new Date().toLocaleTimeString();
    p.textContent = `[${ts}] ${message}`;
    eventsEl.prepend(p);
  }

  async function loadConfig() {
    const res = await fetch("/api/config");
    const cfg = await res.json();
    lkUrl = cfg.livekit_url;
    scenarioEl.textContent = cfg.scenario || "sales";
    addEvent(`Loaded config. Scenario: ${cfg.scenario}`);
  }

  async function getToken(participantName, roomName) {
    const res = await fetch("/api/token", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        participant_name: participantName,
        room_name: roomName,
      }),
    });
    if (!res.ok) {
      const body = await res.text();
      throw new Error(`Token request failed: ${body}`);
    }
    return res.json();
  }

  async function connect() {
    if (!lkUrl) {
      await loadConfig();
    }

    const participantName = participantInput.value.trim() || "demo-user";
    const roomName = roomInput.value.trim() || "sales-voicebot-room";
    const tokenPayload = await getToken(participantName, roomName);

    room = new LivekitClient.Room({
      adaptiveStream: true,
      dynacast: true,
    });

    room.on(LivekitClient.RoomEvent.Connected, () => {
      connectionEl.textContent = "connected";
      connectBtn.disabled = true;
      disconnectBtn.disabled = false;
      addEvent(`Connected to ${roomName} as ${tokenPayload.participant_name}`);
    });

    room.on(LivekitClient.RoomEvent.Disconnected, () => {
      connectionEl.textContent = "disconnected";
      speakingEl.textContent = "idle";
      connectBtn.disabled = false;
      disconnectBtn.disabled = true;
      addEvent("Disconnected.");
    });

    room.on(LivekitClient.RoomEvent.TrackSubscribed, (track, publication, participant) => {
      addEvent(`Subscribed track ${publication.kind} from ${participant.identity}`);
      if (track.kind === "audio") {
        const ms = new MediaStream([track.mediaStreamTrack]);
        remoteAudio.srcObject = ms;
      }
    });

    room.on(LivekitClient.RoomEvent.ActiveSpeakersChanged, (speakers) => {
      speakingEl.textContent = speakers.length ? speakers.map((s) => s.identity).join(", ") : "idle";
    });

    room.on(LivekitClient.RoomEvent.DataReceived, (payload, participant) => {
      const text = new TextDecoder().decode(payload);
      addEvent(`Data from ${participant?.identity || "server"}: ${text}`);
    });

    await room.connect(lkUrl, tokenPayload.token);
    await room.localParticipant.setMicrophoneEnabled(true);
    addEvent("Microphone enabled.");
  }

  async function disconnect() {
    if (room) {
      await room.disconnect();
      room = null;
    }
  }

  connectBtn.addEventListener("click", async () => {
    try {
      await connect();
    } catch (err) {
      addEvent(`Connect failed: ${err.message}`);
      console.error(err);
    }
  });

  disconnectBtn.addEventListener("click", async () => {
    await disconnect();
  });

  loadConfig().catch((err) => {
    addEvent(`Failed loading config: ${err.message}`);
  });
})();

