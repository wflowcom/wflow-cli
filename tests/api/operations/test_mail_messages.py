import inspect

import pytest

from tests.helpers import mock_download, mock_response, mock_wflow
from wflow_api.errors import WflowApiError, WflowError
from wflow_api.models.common import FileContent
from wflow_api.models.mail_messages import MailMessageDetail, MailMessageListItem
from wflow_api.operations import mail_messages

pytestmark = pytest.mark.unit

ROW = {
    "id": "m-1",
    "from": "billing@example.com",
    "fromName": "Dodavatel s.r.o.",
    "to": "faktury-acme@wflowmail.com",
    "subject": "Faktura 2026001",
    "receivedAt": "2026-12-01T10:00:00Z",
    "archivedAt": None,
    "preview": "Dobrý den, v příloze",
    "totalCount": 2,
    "processedAs": ["IncomingInvoice", "StorageFile"],
    "processingState": "Processed",
}
DETAIL = {
    "id": "m-1",
    "from": "billing@example.com",
    "fromName": None,
    "to": "faktury-acme@wflowmail.com",
    "subject": "Faktura 2026001",
    "receivedAt": "2026-12-01T10:00:00Z",
    "archivedAt": None,
    "attachments": [{"fileName": "faktura.pdf", "contentType": "application/pdf", "size": 1024, "index": 0}],
    "documents": [
        {
            "id": "d-1",
            "type": {"id": "t-1", "name": "Faktura", "kind": "IncomingInvoice"},
            "files": [{"name": "faktura.pdf", "main": True}],
            "hasAccess": False,
            "number": None,
            "partnerName": None,
        }
    ],
    "storageFiles": [{"id": "s-1", "name": "faktura.pdf", "folderId": "f-1", "location": "2026", "hasAccess": True}],
    "processingState": "Processed",
}
MAIL = "/api/acme/mailmessages/m-1"


def undeclared(item) -> set[str]:
    found = set(item.model_extra or {})
    for name in type(item).model_fields:
        value = getattr(item, name)
        for nested in value if isinstance(value, list) else [value]:
            if hasattr(nested, "model_extra"):
                found |= undeclared(nested)
    return found


async def test_the_list_comes_back_typed_and_forwards_its_paging():
    client, requests = mock_wflow(
        {"/api/acme/mailmessages": {"items": [ROW], "totalItems": 41, "pageSize": 1, "page": 2}}
    )

    result = await mail_messages.list_mail_messages(
        client, "acme", search="faktura", sort="receivedat desc", query="archivedat = null", pageSize=1, page=2
    )

    assert result.totalItems == 41
    assert (result.items[0].from_, result.items[0].totalCount) == ("billing@example.com", 2)
    assert result.items[0].receivedAt.year == 2026
    assert undeclared(result.items[0]) == set()
    assert dict(requests[0].url.params) == {
        "search": "faktura",
        "sort": "receivedat desc",
        "query": "archivedat = null",
        "pageSize": "1",
        "page": "2",
    }


async def test_the_detail_declares_every_field_the_swagger_has():
    client, requests = mock_wflow({MAIL: DETAIL})

    result = await mail_messages.get_mail_message(client, "acme", mailId="m-1")

    assert result.attachments[0].index == 0
    assert result.documents[0].hasAccess is False and result.documents[0].type.kind == "IncomingInvoice"
    assert result.documents[0].files[0].main is True
    assert result.storageFiles[0].folderId == "f-1"
    assert undeclared(result) == set()
    assert requests[0].method == "GET"


@pytest.mark.parametrize("model", [MailMessageListItem, MailMessageDetail])
def test_the_sender_keeps_the_name_wflow_gives_it(model):
    item = model.model_validate({"from": "billing@example.com"})

    assert item.from_ == "billing@example.com"
    assert item.model_dump()["from"] == "billing@example.com" and "from_" not in item.model_dump()
    assert "from" in model.model_json_schema()["properties"]


def test_the_models_name_every_field_of_the_swagger(wflow_spec):
    for model in (MailMessageListItem, MailMessageDetail):
        declared = {field.alias or name for name, field in model.model_fields.items()}
        assert declared == set(wflow_spec["components"]["schemas"][model.__name__]["properties"])


async def test_an_email_with_nothing_in_it_still_validates():
    sparse = {"id": "m-1", "attachments": None, "documents": None, "storageFiles": None, "processingState": "New"}
    client, _ = mock_wflow({MAIL: sparse})

    result = await mail_messages.get_mail_message(client, "acme", mailId="m-1")

    assert (result.subject, result.attachments, result.processingState) == (None, None, "New")
    assert MailMessageListItem.model_validate({"id": "m-1", "processedAs": None}).processedAs is None


DOWNLOADS = [
    ("download_mail_message_body", {}, "/body"),
    ("download_mail_message_attachment", {"index": 0}, "/attachments/0"),
    ("download_mail_message_eml", {}, "/eml"),
]


@pytest.mark.parametrize("name,arguments,suffix", DOWNLOADS)
async def test_a_download_comes_back_as_its_own_bytes(name, arguments, suffix):
    client, requests = mock_download(b"bytes", content_type="text/html; charset=utf-8", filename="email.html")

    result = await getattr(mail_messages, name)(client, "acme", mailId="m-1", **arguments)

    assert result == FileContent(filename="email.html", content_type="text/html; charset=utf-8", content=b"bytes")
    assert (requests[0].method, requests[0].url.path) == ("GET", MAIL + suffix)


@pytest.mark.parametrize("name,arguments,suffix", DOWNLOADS)
async def test_a_download_over_the_limit_is_refused(name, arguments, suffix):
    client, _ = mock_download(b"x" * 33)

    with pytest.raises(WflowError, match="is 33 bytes, over the 32-byte limit"):
        await getattr(mail_messages, name)(client, "acme", mailId="m-1", **arguments, max_bytes=32)


async def test_an_empty_id_is_refused_before_it_reaches_the_list():
    client, requests = mock_wflow({"/api/acme/mailmessages/": {"items": [ROW]}})

    with pytest.raises(WflowError, match="empty value"):
        await mail_messages.get_mail_message(client, "acme", mailId="")

    assert requests == []


async def test_an_email_without_a_body_is_said_so():
    client, _ = mock_response(204)

    with pytest.raises(WflowError, match="wflow holds no content for that file"):
        await mail_messages.download_mail_message_body(client, "acme", mailId="m-1")


@pytest.mark.parametrize("name,arguments,suffix", DOWNLOADS[1:])
async def test_a_missing_original_reaches_the_caller_with_its_reason(name, arguments, suffix):
    client, requests = mock_response(409, json={"title": "Conflict", "detail": "The original is not available."})

    with pytest.raises(WflowApiError, match="The original is not available") as failed:
        await getattr(mail_messages, name)(client, "acme", mailId="m-1", **arguments)

    assert failed.value.status == 409
    assert len(requests) == 1


def test_the_descriptions_carry_what_a_caller_must_know():
    docs = {name: " ".join(inspect.getdoc(getattr(mail_messages, name)).split()) for name, _, _ in DOWNLOADS}
    listing = " ".join(inspect.getdoc(mail_messages.list_mail_messages).split())
    detail = " ".join(inspect.getdoc(mail_messages.get_mail_message).split())

    for key in [
        "receivedat",
        "from",
        "fromname",
        "subject",
        "to",
        "archivedat",
        "totalcount",
        "plain",
        "processingstate",
        "processedas",
        "id",
    ]:
        assert f"`{key}`" in listing, key
    for example in ("`archivedat = null`", "`archivedat != null`", "`processingstate = Unprocessed`"):
        assert example in listing, example
    assert "archived ones included: `processingstate = Unprocessed`" in listing
    assert "`archivedat = null and processingstate = Unprocessed`" in listing
    assert "only the `=` operator" in listing and "`totalcount = 0`" in listing
    assert "`search` matches the sender" in listing and "`sort` only orders emails of equal relevance" in listing
    assert "at most 100" in listing and "Pending" in listing
    for text in (listing, detail, *docs.values()):
        assert "Needs inbox access" in text
        assert "outside sender" in text
    assert "cannot access" in listing and "cannot access" in detail
    assert "`number`" in detail and "`partnerName`" in detail
    assert "not byte-identical" in docs["download_mail_message_eml"]
    assert "plain text" in docs["download_mail_message_body"]
