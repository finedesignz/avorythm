import base64

import numpy as np
import pytest
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

from avorythm import local_dub

EXTENSION = {"origin": "chrome-extension://abc"}


def tone(seconds: float) -> bytes:
    t = np.arange(int(seconds * local_dub.INPUT_RATE)) / local_dub.INPUT_RATE
    return (np.sin(2 * np.pi * 220 * t) * 8000).astype("<i2").tobytes()


def quiet(seconds: float) -> bytes:
    return bytes(int(seconds * local_dub.INPUT_RATE) * 2)


def test_segmenter_cuts_at_a_pause_and_ignores_silence() -> None:
    segmenter = local_dub.Segmenter()
    assert segmenter.push(quiet(20)) == []
    assert segmenter.flush() is None
    assert segmenter.push(tone(6)) == []
    (segment,) = segmenter.push(quiet(1))
    assert 6.0 <= len(segment) / local_dub.INPUT_RATE <= 7.0


def test_segmenter_limits_length_without_pauses() -> None:
    segments = local_dub.Segmenter().push(tone(25))
    assert [len(s) / local_dub.INPUT_RATE for s in segments] == [10.0, 10.0]


@pytest.mark.parametrize("origin", ["https://example.com", "null", ""])
def test_web_pages_cannot_connect(origin: str) -> None:
    client = TestClient(local_dub.create_app(lambda _: "", lambda _: np.zeros(1)))
    with (
        pytest.raises(WebSocketDisconnect),
        client.websocket_connect(local_dub.PATH, headers={"origin": origin}),
    ):
        pass


def test_session_returns_caption_and_audio() -> None:
    app = local_dub.create_app(lambda _: "Good morning.", lambda _: np.full(240, 0.5))
    with TestClient(app).websocket_connect(local_dub.PATH, headers=EXTENSION) as socket:
        socket.send_json({"setup": {}})
        assert socket.receive_json() == {"setupComplete": {}}
        data = base64.b64encode(tone(4)).decode()
        socket.send_json({"realtimeInput": {"audio": {"data": data}}})
        socket.send_json({"realtimeInput": {"audioStreamEnd": True}})
        content = socket.receive_json()["serverContent"]
        assert content["outputTranscription"] == {"text": "Good morning.", "finished": True}
        assert content["turnComplete"] is True
        audio = base64.b64decode(content["modelTurn"]["parts"][0]["inlineData"]["data"])
        assert len(audio) == 480


def test_engine_failure_is_reported() -> None:
    def broken(_: np.ndarray) -> str:
        raise RuntimeError("boom")

    app = local_dub.create_app(broken, lambda _: np.zeros(1))
    with TestClient(app).websocket_connect(local_dub.PATH, headers=EXTENSION) as socket:
        data = base64.b64encode(tone(15)).decode()
        socket.send_json({"realtimeInput": {"audio": {"data": data}}})
        assert socket.receive_json()["error"]["message"] == "local_engine_failed: boom"


def test_citations_are_spelled_out_for_the_voice() -> None:
    assert local_dub.read_aloud("Psalm 130:3, 4") == "Psalm 130, verse 3, 4"
    assert local_dub.read_aloud("At 8:30 we met.") == "At 8:30 we met."


def test_english_wording_and_sentences() -> None:
    assert local_dub.polish("the translation of the new world") == "the New World Translation"
    assert local_dub.polish("Matthew 6, 30 and 3") == "Matthew 6:33"
    assert local_dub.sentences("Hola. ¿Qué tal? Bien") == ["Hola.", "¿Qué tal?", "Bien"]


def test_invented_phrases_are_dropped() -> None:
    assert not local_dub.heard(" Thanks for watching!", 0.1, -0.2)
    assert not local_dub.heard("Hm.", 0.9, -1.0)
    assert local_dub.heard("Good morning.", 0.1, -0.2)
