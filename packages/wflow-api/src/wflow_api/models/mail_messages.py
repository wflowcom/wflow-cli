"""Received e-mails, written by hand from the wflow OpenAPI spec: the generator cannot emit a field named `from`."""

from pydantic import ConfigDict, Field

from wflow_api.models.common import WflowModel, WflowTimestamp


class MailMessageListItem(WflowModel):
    """One received e-mail, as the list shows it."""

    model_config = ConfigDict(serialize_by_alias=True)

    id: str | None = Field(default=None, description="The e-mail's id")
    from_: str | None = Field(default=None, alias="from", description="The sender's address")
    fromName: str | None = Field(
        default=None, description="The display name from the From header; null when the header has none"
    )
    to: str | None = Field(default=None, description="The collecting address the e-mail was accepted for")
    subject: str | None = Field(default=None, description="The subject, as the sender wrote it")
    receivedAt: WflowTimestamp | None = Field(default=None, description="When the e-mail was received, in UTC")
    archivedAt: WflowTimestamp | None = Field(
        default=None, description="When the e-mail was archived; null while it is in the inbox"
    )
    preview: str | None = Field(
        default=None,
        description="The start of the plain-text body on one line; null when the e-mail has no plain-text body",
    )
    totalCount: int | None = Field(
        default=None,
        description=(
            "Linked documents and storage files that are not in the recycle bin, including those the user cannot access"
        ),
    )
    processedAs: list[str] | None = Field(
        default=None,
        description=(
            "The distinct kinds of record made from the e-mail. Any of: IncomingInvoice, OutgoingInvoice, "
            "ExpenditureCashSlip, SupplierOrder, CustomerOrder, Other, Contract, IncomeCashReceipt, StorageFile"
        ),
    )
    processingState: str | None = Field(default=None, description="One of: Unprocessed, Processed, Pending")


class MailMessageAttachment(WflowModel):
    """One attachment of a received e-mail."""

    fileName: str | None = Field(default=None, description="The file name, as the sender named it")
    contentType: str | None = Field(default=None, description="MIME type")
    size: int | None = Field(default=None, description="Size in bytes")
    index: int | None = Field(default=None, description="The attachment's position, which its download takes")


class MailMessageDocumentType(WflowModel):
    """The type of a document made from an e-mail."""

    id: str | None = Field(default=None, description="The document type's id")
    name: str | None = Field(default=None, description="The document type's name")
    kind: str | None = Field(
        default=None,
        description=(
            "One of: IncomingInvoice, OutgoingInvoice, ExpenditureCashSlip, SupplierOrder, CustomerOrder, Other, "
            "Contract, IncomeCashReceipt"
        ),
    )


class MailMessageDocumentFile(WflowModel):
    """One file a document took from an e-mail."""

    name: str | None = Field(default=None, description="The file name")
    main: bool | None = Field(default=None, description="Whether this is the document's main file")


class MailMessageDocument(WflowModel):
    """One document made from an e-mail."""

    id: str | None = Field(default=None, description="The document's id")
    type: MailMessageDocumentType | None = Field(default=None, description="The document's type")
    files: list[MailMessageDocumentFile] | None = Field(
        default=None,
        description=(
            "The files the document took from the e-mail and still has, in the order in which they were taken"
        ),
    )
    hasAccess: bool | None = Field(default=None, description="Whether the user can access the document")
    number: str | None = Field(
        default=None, description="The document's number; null when the user cannot access the document"
    )
    partnerName: str | None = Field(
        default=None, description="The document's partner; null when the user cannot access the document"
    )


class MailMessageStorageFile(WflowModel):
    """One storage file made from an e-mail."""

    id: str | None = Field(default=None, description="The storage file's id")
    name: str | None = Field(default=None, description="The file name")
    folderId: str | None = Field(default=None, description="The id of the storage folder holding the file")
    location: str | None = Field(default=None, description="The file's location in the storage")
    hasAccess: bool | None = Field(
        default=None, description="Whether the user can access the file; the other fields are filled either way"
    )


class MailMessageDetail(WflowModel):
    """One received e-mail with what it carried and what was made from it, without its body."""

    model_config = ConfigDict(serialize_by_alias=True)

    id: str | None = Field(default=None, description="The e-mail's id")
    from_: str | None = Field(default=None, alias="from", description="The sender's address")
    fromName: str | None = Field(
        default=None, description="The display name from the From header; null when the header has none"
    )
    to: str | None = Field(default=None, description="The collecting address the e-mail was accepted for")
    subject: str | None = Field(default=None, description="The subject, as the sender wrote it")
    receivedAt: WflowTimestamp | None = Field(default=None, description="When the e-mail was received, in UTC")
    archivedAt: WflowTimestamp | None = Field(
        default=None, description="When the e-mail was archived; null while it is in the inbox"
    )
    attachments: list[MailMessageAttachment] | None = Field(
        default=None, description="The files the e-mail carried, in their original order"
    )
    documents: list[MailMessageDocument] | None = Field(
        default=None,
        description=(
            "Documents made from the e-mail that are not in the recycle bin, including those the user cannot access"
        ),
    )
    storageFiles: list[MailMessageStorageFile] | None = Field(
        default=None,
        description=(
            "Storage files made from the e-mail that are not in the recycle bin, including those the user cannot access"
        ),
    )
    processingState: str | None = Field(default=None, description="One of: Unprocessed, Processed, Pending")
