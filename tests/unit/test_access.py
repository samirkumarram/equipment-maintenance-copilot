import pytest
from pydantic import ValidationError

from rag.access import UserAccess


def test_technician_cannot_access_restricted_documents():
    user = UserAccess(
        user_id="tech-pune-01",
        plant="PUNE",
        role="TECHNICIAN",
    )

    assert user.can_access_restricted() is False


def test_certified_engineer_can_access_restricted_documents():
    user = UserAccess(
        user_id="engineer-pune-01",
        plant="PUNE",
        role="CERTIFIED_ENGINEER",
        is_certified=True,
    )

    assert user.can_access_restricted() is True


def test_engineer_without_certification_cannot_access_restricted_documents():
    user = UserAccess(
        user_id="engineer-pune-02",
        plant="PUNE",
        role="CERTIFIED_ENGINEER",
        is_certified=False,
    )

    assert user.can_access_restricted() is False


def test_supervisor_can_access_restricted_documents():
    user = UserAccess(
        user_id="supervisor-pune-01",
        plant="PUNE",
        role="SUPERVISOR",
    )

    assert user.can_access_restricted() is True


def test_invalid_plant_is_rejected():
    with pytest.raises(ValidationError):
        UserAccess(
            user_id="tech-mumbai-01",
            plant="MUMBAI",
            role="TECHNICIAN",
        )
