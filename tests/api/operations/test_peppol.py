import base64
import json

import pytest

from tests.helpers import mock_wflow
from wflow_api.client import DOWNLOAD_TIMEOUT
from wflow_api.errors import WflowError
from wflow_api.models.common import FileContent
from wflow_api.models.peppol import DocumentParty, PeppolMessage, PeppolMessageDetail, UblDocument
from wflow_api.operations import peppol
from wflow_api.operations.peppol import get_peppol_message_detail, list_peppol_messages

pytestmark = pytest.mark.unit

MESSAGES_BODY = {
    "items": [{"id": "m-1", "status": "Delivered", "direction": "Incoming", "document": {"id": "d-1"}}],
    "totalItems": 41,
    "pageSize": 1,
    "page": 0,
}


async def test_peppol_messages_come_back_with_their_paging():
    client, _ = mock_wflow({"/api/acme/peppol/messages": MESSAGES_BODY})

    result = await peppol.list_peppol_messages(client, organization="acme")

    assert result.items[0].direction == "Incoming" and result.items[0].document.id == "d-1"
    assert result.totalItems == 41


async def test_list_peppol_messages_forwards_all_five_paging_arguments():
    client, requests = mock_wflow({"/api/acme/peppol/messages": MESSAGES_BODY})

    await peppol.list_peppol_messages(
        client,
        organization="acme",
        search="Acme",
        sort="createdAt desc",
        query='document.id = "d-1"',
        pageSize=100,
        page=2,
    )

    assert dict(requests[0].url.params) == {
        "search": "Acme",
        "sort": "createdAt desc",
        "query": 'document.id = "d-1"',
        "pageSize": "100",
        "page": "2",
    }


async def test_a_message_detail_carries_its_document_and_attachment_names():
    body = {
        "message": {"id": "m-1", "direction": "Incoming"},
        "document": {"number": "F1", "supplier": {"name": "Dodavatel s.r.o."}},
        "attachments": [{"name": "peppol-document.xml", "contentType": "application/xml"}],
        "metadata": {"documentFormat": "UBL"},
    }
    client, requests = mock_wflow({"/api/acme/peppol/messages/m-1/detail": body})

    result = await peppol.get_peppol_message_detail(client, organization="acme", id="m-1")

    assert result.document.number == "F1" and result.attachments[0].name == "peppol-document.xml"
    assert requests[0].method == "GET"


async def test_an_attachment_comes_back_as_its_decoded_bytes():
    body = {
        "name": "peppol-document.xml",
        "contentType": "application/xml",
        "content": base64.b64encode(b"<Invoice/>").decode(),
    }
    client, requests = mock_wflow({"/api/acme/peppol/messages/m-1/attachment": body})

    result = await peppol.download_peppol_message_attachment(
        client, organization="acme", id="m-1", name="peppol-document.xml"
    )

    assert result == FileContent(filename="peppol-document.xml", content_type="application/xml", content=b"<Invoice/>")
    assert requests[0].url.params["name"] == "peppol-document.xml"
    assert requests[0].extensions["timeout"]["read"] == DOWNLOAD_TIMEOUT


async def test_an_attachment_over_the_limit_is_refused():
    body = {"name": "a.pdf", "content": base64.b64encode(b"12345").decode()}
    client, _ = mock_wflow({"/api/acme/peppol/messages/m-1/attachment": body})

    with pytest.raises(WflowError, match="is 5 bytes, over the 4-byte limit set for this download"):
        await peppol.download_peppol_message_attachment(
            client, organization="acme", id="m-1", name="a.pdf", max_bytes=4
        )


async def test_an_attachment_exactly_at_the_limit_is_returned():
    body = {"name": "a.pdf", "content": base64.b64encode(b"1234").decode()}
    client, _ = mock_wflow({"/api/acme/peppol/messages/m-1/attachment": body})

    result = await peppol.download_peppol_message_attachment(
        client, organization="acme", id="m-1", name="a.pdf", max_bytes=4
    )

    assert result.content == b"1234"


@pytest.mark.parametrize("content,message", [(None, "no content"), ("not base64!", "base64"), ("žluť", "base64")])
async def test_an_unusable_attachment_body_is_an_error_not_an_empty_file(content, message):
    client, _ = mock_wflow({"/api/acme/peppol/messages/m-1/attachment": {"name": "a.pdf", "content": content}})

    with pytest.raises(WflowError, match=message) as raised:
        await peppol.download_peppol_message_attachment(client, organization="acme", id="m-1", name="a.pdf")

    assert "'a.pdf'" in str(raised.value)


@pytest.mark.parametrize(
    "name,segment,outcome",
    [
        ("accept_peppol_message", "accept", ("accepted", "peppol/messages")),
        ("accept_peppol_message_conditionally", "conditionallyaccept", ("conditionally accepted", "peppol/messages")),
        ("mark_peppol_message_under_query", "underquery", ("marked under query", "peppol/messages")),
        ("mark_peppol_message_paid", "paid", ("marked paid", "peppol/messages")),
    ],
)
async def test_each_response_puts_to_its_own_path_without_a_body(name, segment, outcome):
    path = f"/api/acme/peppol/messages/m-1/{segment}"
    client, requests = mock_wflow({path: None})

    result = await getattr(peppol, name)(client, organization="acme", id="m-1")

    assert (requests[0].method, requests[0].url.path) == ("PUT", path)
    assert not requests[0].content
    assert (result.action, result.resource) == outcome


async def test_an_empty_reject_still_sends_a_json_object():
    client, requests = mock_wflow({"/api/acme/peppol/messages/m-1/reject": None})

    result = await peppol.reject_peppol_message(client, organization="acme", id="m-1")

    assert requests[0].method == "PUT" and json.loads(requests[0].content) == {}
    assert (result.action, result.resource) == ("rejected", "peppol/messages")


async def test_a_reject_sends_only_what_was_given():
    client, requests = mock_wflow({"/api/acme/peppol/messages/m-1/reject": None})

    await peppol.reject_peppol_message(
        client,
        organization="acme",
        id="m-1",
        reason="PricesIncorrect",
        requiredAction="CreditFully",
        note="Unit price differs",
    )

    assert json.loads(requests[0].content) == {
        "reason": "PricesIncorrect",
        "requiredAction": "CreditFully",
        "note": "Unit price differs",
    }


async def test_sending_queues_the_document_with_its_attachments_as_file_ids():
    path = "/api/acme/documents/d-1/peppol/send"
    client, requests = mock_wflow({path: None})

    result = await peppol.send_document_via_peppol(
        client,
        organization="acme",
        documentId="d-1",
        recipientPeppolId="9915:cz12345678",
        note="Order 42",
        attachments=["f-1", "f-2"],
    )

    assert (requests[0].method, requests[0].url.path) == ("POST", path)
    assert json.loads(requests[0].content) == {
        "recipientPeppolId": "9915:cz12345678",
        "note": "Order 42",
        "attachments": [{"fileId": "f-1"}, {"fileId": "f-2"}],
    }
    assert (result.action, result.resource) == ("queued", "documents/peppol")


async def test_sending_without_attachments_names_only_the_recipient():
    client, requests = mock_wflow({"/api/acme/documents/d-1/peppol/send": None})

    await peppol.send_document_via_peppol(
        client, organization="acme", documentId="d-1", recipientPeppolId="9915:cz12345678"
    )

    assert json.loads(requests[0].content) == {"recipientPeppolId": "9915:cz12345678"}


async def test_sending_to_an_empty_recipient_sends_nothing():
    client, requests = mock_wflow({"/api/acme/documents/d-1/peppol/send": None})

    with pytest.raises(WflowError, match=r"^send_document_via_peppol: invalid arguments\. recipientPeppolId"):
        await peppol.send_document_via_peppol(client, organization="acme", documentId="d-1", recipientPeppolId="")

    assert requests == []


def test_a_message_carries_why_sending_failed():
    message = PeppolMessage.model_validate({"status": "Error", "errorCode": "RejectedVatIdNotRegistered"})
    assert message.errorCode == "RejectedVatIdNotRegistered"
    assert "errorCode" in PeppolMessage.model_fields


@pytest.mark.parametrize("code", [None, "SomethingWflowAddsLater"])
def test_a_missing_or_future_error_code_validates(code):
    assert PeppolMessage.model_validate({"status": "Error", "errorCode": code}).errorCode == code


def test_the_status_list_names_unsupported():
    assert "UQ, Unsupported" in PeppolMessage.model_fields["status"].description


def test_the_detail_document_is_the_invoice_the_message_carries():
    detail = PeppolMessageDetail.model_validate(
        {
            "document": {
                "number": "2026001",
                "supplier": {
                    "name": "Dodavatel s.r.o.",
                    "ic": "12345678",
                    "vat": "CZ12345678",
                    "address": {"streetAndNumber": "Dlouhá 1", "city": "Praha"},
                },
                "customer": {"name": "Odběratel a.s."},
                "paymentMeansCode": "CreditTransfer",
                "somethingNew": 1,
            }
        }
    )
    assert isinstance(detail.document, UblDocument)
    assert detail.document.supplier.ic == "12345678"
    assert detail.document.supplier.address.city == "Praha"
    assert detail.document.customer.name == "Odběratel a.s."
    assert detail.document.paymentMeansCode == "CreditTransfer"
    assert detail.document.model_extra == {"somethingNew": 1}
    assert set(DocumentParty.model_fields) == {"name", "ic", "vat", "localVAT", "address"}


def test_the_peppol_reads_describe_what_is_new():
    assert "`errorCode`" in list_peppol_messages.__doc__
    assert "Unsupported" in list_peppol_messages.__doc__
    detail = get_peppol_message_detail.__doc__
    assert "`supplier`" in detail and "`customer`" in detail and "`paymentMeansCode`" in detail
    assert "shape `get_document` returns" not in detail


@pytest.mark.parametrize("code", ["ResponseNotSupported", "ResponseFailed", "SupplierMismatch"])
def test_an_error_on_a_received_message_is_described(code):
    assert code in PeppolMessage.model_fields["errorCode"].description
    assert code in list_peppol_messages.__doc__
    message = PeppolMessage.model_validate({"direction": "Incoming", "status": "Delivered", "errorCode": code})
    assert (message.status, message.errorCode) == ("Delivered", code)


def test_the_error_code_is_not_tied_to_the_error_status():
    doc = " ".join(list_peppol_messages.__doc__.split())
    assert "why sending failed, on a message whose `status` is Error;" not in doc
    assert "a received message that keeps its status" in doc


def test_the_listing_says_that_search_orders_before_sort():
    listing = " ".join(list_peppol_messages.__doc__.split())

    assert "`sort` only orders messages of equal relevance" in listing
