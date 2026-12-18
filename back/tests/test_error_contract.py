import pytest

from app.domain.errors import DomainError
from app.presentation.errors import payload


@pytest.mark.parametrize("kind", [DomainError, *DomainError.__subclasses__()])
def test_contract(kind):
    data = payload(kind())
    assert data["requestId"] and data["status"] == kind.status_code
    assert data["code"] == kind.code and data["detail"] == kind.message


def test_contract_documented():
    from pathlib import Path

    doc = Path("../docs/API_ENDPOINTS.md").read_text(encoding="utf-8")
    for error in [DomainError, *DomainError.__subclasses__()]:
        assert error.code in doc
