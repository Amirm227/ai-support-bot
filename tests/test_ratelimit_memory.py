from support_bot.services.memory import ConversationMemory
from support_bot.services.ratelimit import RateLimiter


def test_rate_limiter_blocks_after_limit() -> None:
    now = [0.0]
    limiter = RateLimiter(max_messages=3, window_seconds=60, clock=lambda: now[0])
    assert [limiter.allow(1) for _ in range(3)] == [True, True, True]
    assert limiter.allow(1) is False
    assert limiter.allow(2) is True  # other users unaffected
    now[0] = 61.0
    assert limiter.allow(1) is True  # window expired


def test_memory_keeps_bounded_window() -> None:
    memory = ConversationMemory(max_turns=4)
    for i in range(6):
        memory.add(1, "user", f"m{i}")
    history = memory.history(1)
    assert [t.content for t in history] == ["m2", "m3", "m4", "m5"]
    memory.clear(1)
    assert memory.history(1) == []
