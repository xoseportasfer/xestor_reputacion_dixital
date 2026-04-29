import pytest
from pydantic import ValidationError

from schemas import TicketRequest, TicketResponse


def test_ticket_request_accepts_valid_payload():
    payload = {
        "customer_name": "Ada Lovelace",
        "customer_email": "ada@example.com",
        "ticket_subject": "Incidencia de acceso",
        "ticket_message": "Non podo entrar na miña conta",
    }
    ticket = TicketRequest(**payload)
    assert ticket.model_dump() == payload


def test_ticket_request_requires_all_fields():
    with pytest.raises(ValidationError):
        TicketRequest(customer_name="Ada")


def test_ticket_response_accepts_valid_payload():
    payload = {
        "customer_name": "Ada Lovelace",
        "customer_email": "ada@example.com",
        "category": "acceso",
        "complexity": "media",
        "urgency": "alta",
        "path_taken": "analista_humano",
        "resolution_subject": "Estamos revisando a túa incidencia",
        "resolution_message": "O equipo técnico xa está traballando no caso.",
        "follow_up_needed": True,
    }
    response = TicketResponse(**payload)
    assert response.model_dump() == payload


def test_ticket_response_validates_boolean_follow_up():
    with pytest.raises(ValidationError):
        TicketResponse(
            customer_name="Ada",
            customer_email="ada@example.com",
            category="acceso",
            complexity="media",
            urgency="alta",
            path_taken="analista_humano",
            resolution_subject="Suxeito",
            resolution_message="Mensaxe",
            follow_up_needed="not-a-bool",
        )
