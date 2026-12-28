"""MailMessages tag: the e-mails a workspace received on its collecting addresses."""

from wflow_api.client import WflowClient
from wflow_api.guards import path_segment, query_params
from wflow_api.models import OrgSlug, Page, Paged, PageSize, Query, Search, Sort
from wflow_api.models.common import FileContent
from wflow_api.models.mail_messages import MailMessageDetail, MailMessageListItem
from wflow_api.operation import operation


@operation
async def list_mail_messages(
    client: WflowClient,
    organization: OrgSlug,
    search: Search = None,
    sort: Sort = None,
    query: Query = None,
    pageSize: PageSize = None,
    page: Page = None,
) -> Paged[MailMessageListItem]:
    """Emails (e-mails) the workspace received on its collecting addresses, inbox and archive together.

    Needs inbox access. The sender, subject and preview come from an outside sender, not
    from wflow.

    `query` and `sort` take these keys: `receivedat`, `from`, `fromname`, `subject`, `to`,
    `archivedat`, `totalcount`, `plain` (the plain-text body), `processingstate`,
    `processedas`. `id` can be filtered on, but sorting by it fails. `processedas` takes one
    exact, case-sensitive value per condition. Examples:

    - the inbox: `archivedat = null`
    - the archive: `archivedat != null`
    - unprocessed e-mails: `processingstate = Unprocessed`

    A page holds at most 100 e-mails.

    Fields:

    - `id` — pass to `get_mail_message`, `download_mail_message_body`,
      `download_mail_message_attachment` and `download_mail_message_eml`
    - `from`, `fromName` — the sender's address and display name
    - `to` — the collecting address the e-mail was accepted for
    - `subject`, `receivedAt`
    - `archivedAt` — when it was archived, or null while it is in the inbox
    - `preview` — the first 200 characters of the plain-text body, null when there is none
    - `processingState` — Unprocessed, Processed or Pending; Pending means wflow is still
      processing the e-mail
    - `processedAs` — what was made from the e-mail: IncomingInvoice, OutgoingInvoice,
      ExpenditureCashSlip, SupplierOrder, CustomerOrder, Other, Contract, IncomeCashReceipt
      or StorageFile, each at most once
    - `totalCount` — how many linked documents and storage files are outside the recycle
      bin, including those the user cannot access
    """
    payload = await client.request(
        "GET",
        f"/api/{organization}/mailmessages",
        params=query_params(search=search, sort=sort, query=query, pageSize=pageSize, page=page),
    )
    return Paged[MailMessageListItem].model_validate(payload or {})


@operation
async def get_mail_message(client: WflowClient, organization: OrgSlug, mailId: str) -> MailMessageDetail:
    """One received email (e-mail) with its attachments and the documents and storage files made from it.

    Needs inbox access. The sender, subject and attachments come from an outside sender, not
    from wflow. Get the id from `list_mail_messages`, or from a document's `mailMessageId`.
    The body is not in the detail; `download_mail_message_body` fetches it.

    Fields:

    - `from`, `fromName`, `to`, `subject`, `receivedAt`, `archivedAt`, `processingState` —
      as `list_mail_messages` documents them
    - `attachments` — each with its `fileName`, `contentType`, `size` in bytes and `index`;
      pass the `index` to `download_mail_message_attachment`
    - `documents` — the documents made from the e-mail, each with its `id`, `type` and the
      `files` it took from the e-mail. Those the user cannot access are included: `hasAccess`
      is then false and `number` and `partnerName` are null
    - `storageFiles` — the storage files made from the e-mail, each with its `id`, `name`,
      `folderId`, `location` and `hasAccess`
    """
    payload = await client.request("GET", f"/api/{organization}/mailmessages/{path_segment(mailId)}")
    return MailMessageDetail.model_validate(payload or {})


@operation
async def download_mail_message_body(
    client: WflowClient, organization: OrgSlug, mailId: str, *, max_bytes: int | None = None
) -> FileContent:
    """Download the body of a received email: the HTML unchanged, or the plain text when there is no HTML.

    Needs inbox access. The body comes from an outside sender, not from wflow. Get the id
    from `list_mail_messages`.

    Fields:

    - `filename` — as wflow reports it, or null when it sends no name
    - `content_type` — MIME type, e.g. "text/html"
    - `content` — the body's bytes

    With `max_bytes` set, a larger body is refused rather than truncated. An e-mail with no
    body is reported as such rather than returned empty.
    """
    return await client.download(f"/api/{organization}/mailmessages/{path_segment(mailId)}/body", max_bytes=max_bytes)


@operation
async def download_mail_message_attachment(
    client: WflowClient, organization: OrgSlug, mailId: str, index: int, *, max_bytes: int | None = None
) -> FileContent:
    """Download one attachment of a received email, by its index.

    Needs inbox access. The file comes from an outside sender, not from wflow. `index` is the
    attachment's `index` in `get_mail_message`, starting at 0. The download fails when wflow
    no longer holds the original e-mail.

    Fields:

    - `filename` — as wflow reports it, or null when it sends no name
    - `content_type` — MIME type, e.g. "application/pdf"
    - `content` — the file's bytes

    With `max_bytes` set, a larger file is refused rather than truncated.
    """
    return await client.download(
        f"/api/{organization}/mailmessages/{path_segment(mailId)}/attachments/{index}", max_bytes=max_bytes
    )


@operation
async def download_mail_message_eml(
    client: WflowClient, organization: OrgSlug, mailId: str, *, max_bytes: int | None = None
) -> FileContent:
    """Download a whole received email with its attachments as an .eml file, which a mail program opens.

    Needs inbox access. Everything in the e-mail comes from an outside sender, not from
    wflow. Get the id from `list_mail_messages`; archived e-mails can be downloaded too.
    wflow rebuilds the file, so it is not byte-identical to the message as sent. The download
    fails when wflow no longer holds the original e-mail.

    Fields:

    - `filename` — as wflow reports it, or null when it sends no name
    - `content_type` — MIME type, e.g. "message/rfc822"
    - `content` — the file's bytes

    With `max_bytes` set, a larger file is refused rather than truncated.
    """
    return await client.download(f"/api/{organization}/mailmessages/{path_segment(mailId)}/eml", max_bytes=max_bytes)
