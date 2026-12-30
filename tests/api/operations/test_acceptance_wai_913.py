import inspect
import json
import re

import pytest

from tests.helpers import mock_download
from wflow_api.errors import WflowError
from wflow_api.operations import documents


@pytest.mark.unit
async def test_wai_913_v1_search_is_refused():
    """in `wflow-cli`, an export with `search` "2026" fails with an error that names `search` and `filters`, and no request is sent."""
    client, requests = mock_download(b"x")

    with pytest.raises(WflowError) as refused:
        await documents.export_documents(
            client, organization="acme", format="excel", filter={"sort": "number asc", "search": "2026"}
        )

    assert re.search(r"\bsearch\b", str(refused.value))
    assert re.search(r"\bfilters\b", str(refused.value))
    assert requests == []


@pytest.mark.unit
async def test_wai_913_v2_search_is_refused_when_marking():
    """in `wflow-cli`, the same call with `markAsExported` true fails the same way, and no request is sent."""
    client, requests = mock_download(b"x")

    with pytest.raises(WflowError) as refused:
        await documents.export_documents(
            client,
            organization="acme",
            format="excel",
            filter={"sort": "number asc", "search": "2026"},
            markAsExported=True,
        )

    assert re.search(r"\bsearch\b", str(refused.value))
    assert re.search(r"\bfilters\b", str(refused.value))
    assert requests == []


@pytest.mark.unit
@pytest.mark.parametrize("search", [{}, {"search": None}, {"search": ""}], ids=["left_out", "null", "empty"])
async def test_wai_913_v3_no_search_is_sent_empty(search):
    """in `wflow-cli`, an export with `search` left out, null or "" sends the request, with `search` as "" in the body."""
    client, requests = mock_download(b"x")

    await documents.export_documents(
        client, organization="acme", format="excel", filter={"sort": "number asc", **search}
    )

    assert len(requests) == 1
    assert json.loads(requests[0].content)["search"] == ""


@pytest.mark.unit
async def test_wai_913_v4_search_of_spaces_is_refused():
    """in `wflow-cli`, an export with `search` of only spaces fails and sends no request."""
    client, requests = mock_download(b"x")

    with pytest.raises(WflowError):
        await documents.export_documents(
            client, organization="acme", format="excel", filter={"sort": "number asc", "search": "   "}
        )

    assert requests == []


@pytest.mark.unit
def test_wai_913_v6_description_says_search_is_refused():
    """in both repos, the description of `export_documents` says a non-empty `search` is refused and no longer contains "`search` as free text"."""
    doc = " ".join(inspect.getdoc(documents.export_documents).split())

    assert re.search(r"non-empty `search`[^.]*\brefused\b", doc)
    assert "`search` as free text" not in doc
