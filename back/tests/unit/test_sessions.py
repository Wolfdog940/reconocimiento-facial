import asyncio

import pytest

from app.application.service import Service
from app.domain.errors import Busy, Invalid, Missing


def test_age_and_capacity():
    async def run():
        s = Service(None, None, 0.4)
        for _ in range(16):
            state = await s.start("a", True, None)
        with pytest.raises(Busy):
            await s.start("b", True, None)
        key = state["id"]
        with pytest.raises(Missing):
            s.session(key, "b")
        session = s.session(key, "a")
        session.locked = True
        with pytest.raises(Busy):
            s.session(key, "a")
        session.locked = False
        session.last -= 301
        with pytest.raises(Missing):
            s.session(key, "a")
        s.expire("a")
        assert not s.sessions
        with pytest.raises(Invalid):
            await s.edit(None, "token", "id", "  ", None, None)

    asyncio.run(run())
