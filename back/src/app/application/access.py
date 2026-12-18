from asyncio import to_thread
from secrets import token_urlsafe
from time import monotonic

from app.application.ports import Credentials
from app.domain.errors import Busy, Invalid, LoginRequired


class Access:
    def __init__(self, password: Credentials):
        self.password = password
        self.sessions: dict[str, tuple[float, str | None]] = {}
        self.attempts: list[float] = []

    async def login(self, password: str, setup: bool):
        await self.confirm(password, setup)
        return self.issue()

    async def confirm(self, password: str, setup: bool = False):
        if not password.strip():
            raise Invalid("La contraseña no puede estar vacía.")
        now = monotonic()
        self.attempts = [t for t in self.attempts if now - t < 60]
        if len(self.attempts) >= 6:
            raise Busy("Demasiados intentos de acceso. Espera un minuto.")
        self.attempts.append(now)
        await to_thread(self.password.verify, password, setup)
        if not setup and now in self.attempts:
            self.attempts.remove(now)

    def issue(self, subject: str | None = None):
        now = monotonic()
        token = token_urlsafe(32)
        self.sessions = {k: v for k, v in self.sessions.items() if v[0] > now}
        self.sessions[token] = (now + 3600, subject)
        return token

    def revoke(self, subject: str):
        self.sessions = {key: value for key, value in self.sessions.items() if value[1] != subject}

    def valid(self, token):
        return self.sessions.get(token, (0, None))[0] > monotonic()

    def require(self, token):
        if not self.valid(token):
            raise LoginRequired()
        return token

    def logout(self, token):
        self.sessions.pop(token, None)

    def state(self, token):
        return dict(authenticated=self.valid(token), configured=self.password.configured())
