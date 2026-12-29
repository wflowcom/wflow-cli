"""Generated from the wflow OpenAPI spec.

Regenerate with:

    uv run scripts/wflow_spec.py --models PeppolMessageDetail PeppolMessageRejectRequest SendDocumentViaPeppolRequest Attachment

then review the diff. Some of the classes that command emits are already modelled
elsewhere in this codebase with the same fields, so delete them from the regenerated
output and import them instead of duplicating them —

- from wflow_api.models.account: DocumentTypeBase
- from wflow_api.models.documents: DocumentVAT
- from wflow_api.models.registers: AddressType

Also replace every `datetime` with `WflowTimestamp`, and keep the note on
`PeppolMessage.status` that AB and IP are not used."""

from pydantic import Field

from wflow_api.models.account import DocumentTypeBase
from wflow_api.models.common import WflowModel, WflowTimestamp
from wflow_api.models.documents import DocumentVAT
from wflow_api.models.registers import AddressType


class DocumentLink(WflowModel):
    """Represents a lightweight reference to a linked document."""

    id: str | None = Field(default=None, description="Gets or sets the internal document ID.")
    type: DocumentTypeBase | None = None
    invoiceType: str | None = Field(
        default=None, description="One of: TaxInvoice, CreditNote, DebitNote, Proforma, TaxInvoicePayment"
    )


class PeppolMessage(WflowModel):
    """Represents a PEPPOL message with sender/receiver and document metadata."""

    id: str | None = Field(default=None, description="Gets or sets the internal message ID.")
    peppolMessageId: str | None = Field(default=None, description="Gets or sets the external PEPPOL message ID.")
    peppolDocumentId: str | None = Field(default=None, description="Gets or sets the PEPPOL document ID.")
    status: str | None = Field(
        default=None,
        description="One of: Queued, Sent, Delivered, Error, AB, IP, AP, PD, RE, CA, UQ, Unsupported. AB and IP are not used. Unsupported is a status or response this API version cannot map; the document did reach the receiver.",
    )
    statusChangedAt: WflowTimestamp | None = Field(
        default=None, description="Gets or sets the date and time when status was last changed."
    )
    rejectReason: str | None = Field(
        default=None,
        description="One of: NoIssue, ReferencesIncorrect, LegalInformationIncorrect, ReceiverUnknown, ItemQualityInsufficient, DeliveryIssues, PricesIncorrect, QuantityIncorrect, ItemsIncorrect, PaymentTermsIncorrect, NotRecognized, FinanceIncorrect, PartiallyPaid, Other",
    )
    requiredAction: str | None = Field(
        default=None,
        description="One of: NoActionRequired, ProvideInformation, IssueNewInvoice, CreditFully, CreditPartially, CreditTheAmount, Other",
    )
    createdAt: WflowTimestamp | None = Field(
        default=None, description="Gets or sets the date and time when the message was created."
    )
    documentType: str | None = Field(
        default=None,
        description="One of: ApplicationResponse, AttachedDocument, AwardedNotification, BillOfLading, CallForTenders, Catalogue, CatalogueDeletion, CatalogueItemSpecificationUpdate, CataloguePricingUpdate, CatalogueRequest, CertificateOfOrigin, ContractAwardNotice, ContractNotice, CreditNote, DebitNote, DespatchAdvice, DocumentStatus, DocumentStatusRequest, ExceptionCriteria, ExceptionNotification, Forecast, ForecastRevision, ForwardingInstructions, FreightInvoice, FulfilmentCancellation, GoodsItemItinerary, GuaranteeCertificate, InstructionForReturns, InventoryReport, Invoice, ItemInformationRequest, Order, OrderCancellation, OrderChange, OrderResponse, OrderResponseSimple, PackingList, PriorInformationNotice, ProductActivity, Quotation, ReceiptAdvice, Reminder, RemittanceAdvice, RequestForQuotation, RetailEvent, SelfBilledCreditNote, SelfBilledInvoice, Statement, StockAvailabilityReport, Tender, TenderReceipt, TendererQualification, TendererQualificationResponse, TradeItemLocationProfile, TransportExecutionPlan, TransportExecutionPlanRequest, TransportProgressStatus, TransportProgressStatusRequest, TransportServiceDescription, TransportServiceDescriptionRequest, TransportationStatus, TransportationStatusRequest, UnawardedNotification, UtilityStatement, Waybill",
    )
    senderId: str | None = Field(default=None, description="Gets or sets the sender PEPPOL participant ID.")
    senderName: str | None = Field(default=None, description="Gets or sets the sender display name.")
    receiverId: str | None = Field(default=None, description="Gets or sets the receiver PEPPOL participant ID.")
    receiverName: str | None = Field(default=None, description="Gets or sets the receiver display name.")
    message: str | None = Field(default=None, description="Gets or sets the human-readable message text.")
    errorCode: str | None = Field(
        default=None,
        description="Why sending a document, or automatically sending a status to a received message, over Peppol failed; null when the reason is not known, and message then describes the failure. It can also be set on a received message whose status is not Error. One of: ValidationFailed (the document did not pass the Peppol validation; message lists the rules it broke, so correct the document and send it again), ParticipantNotFound (the recipient was not found in the Peppol network; check the recipient's Peppol ID), RejectedByReceiver (the recipient refused to take over the document; message holds the reason when one was given), TransmissionFailed (the document could not be delivered to the recipient's access point, even after repeated attempts), DocumentNotAvailable (the document prepared for sending is no longer available; send it again), RejectedBankAccountNotPublished (a bank account on it is not published in the Czech or Slovak VAT payer register), RejectedVatIdNotRegistered (the sender's VAT ID is not an active VAT payer in EU VIES), RejectedBusinessRegistrationNotFound (the sender's registration number was not found in the Czech or Slovak business register), RejectedDocumentTypeNotAccepted (the recipient does not accept this type of document), RejectedValidationFailed (the recipient's access point found the document invalid), RejectedOther (the recipient's access point refused the document without a specific reason; message holds its reason when it gave one), ResponseNotSupported (the sender does not accept responses to its documents over Peppol, so the status could not be sent), ResponseFailed (the status sent automatically by a document action could not be sent; message holds the reason, send the status by hand), SupplierMismatch (the received self-billed invoice or credit note names a different supplier than the organization, so no document was created from it)",
    )
    document: DocumentLink | None = None
    archivedAt: WflowTimestamp | None = Field(
        default=None, description="Gets or sets the date and time when the message was archived."
    )
    direction: str | None = Field(default=None, description="One of: Incoming, Outgoing")


class DocumentParty(WflowModel):
    """Supplier or customer of a document as read from its source file."""

    name: str | None = Field(default=None, description="Party name")
    ic: str | None = Field(default=None, description="Company ID (legal registration identifier)")
    vat: str | None = Field(default=None, description="VAT ID")
    localVAT: str | None = Field(default=None, description="Local VAT ID")
    address: AddressType | None = None


class UblDocumentAccounting(WflowModel):
    """Accounting of a UBL document or its line, trimmed to the fields the UBL fills."""

    vatMode: str | None = Field(
        default=None, description="One of: Standard, ReverseChargeDomestic, ReverseCharge, Excluded, InForeignCurrency"
    )
    businessItemCode: str | None = Field(default=None, description="Buyer's item identification")


class UblDocumentLine(WflowModel):
    """Line of a UBL document, trimmed to the fields the UBL fills."""

    description: str | None = Field(default=None, description="Line description")
    quantity: float | None = Field(default=None, description="Quantity")
    unitPrice: float | None = Field(default=None, description="Unit price")
    totalAmount: float | None = Field(default=None, description="Total amount")
    vatType: str | None = Field(default=None, description="One of: Exempt, FirstReduced, SecondReduced, Basic")
    vatRate: float | None = Field(default=None, description="VAT rate")
    accounting: UblDocumentAccounting | None = None


class UblDocument(WflowModel):
    """A wflow document read from a UBL, trimmed to the fields the UBL fills."""

    number: str | None = Field(default=None, description="Document number")
    variableSymbol: str | None = Field(default=None, description="Variable symbol")
    constantSymbol: str | None = Field(default=None, description="Constant symbol")
    issueDate: WflowTimestamp | None = Field(default=None, description="Issue date (yyyy-mm-dd)")
    dueDate: WflowTimestamp | None = Field(default=None, description="Due date (yyyy-mm-dd)")
    vatDate: WflowTimestamp | None = Field(default=None, description="VAT date (yyyy-mm-dd)")
    totalAmount: float | None = Field(default=None, description="Total amount")
    roundingAmount: float | None = Field(default=None, description="Rounding amount")
    advanceAmount: float | None = Field(default=None, description="Advance amount")
    currency: str | None = Field(default=None, description="Currency code")
    supplier: DocumentParty | None = None
    customer: DocumentParty | None = None
    iban: str | None = Field(default=None, description="IBAN")
    bic: str | None = Field(default=None, description="BIC")
    paymentMeansCode: str | None = Field(
        default=None,
        description="One of: InstrumentNotDefined, AutomatedClearingHouseCredit, AutomatedClearingHouseDebit, AchDemandDebitReversal, AchDemandCreditReversal, AchDemandCredit, AchDemandDebit, Hold, NationalOrRegionalClearing, InCash, AchSavingsCreditReversal, AchSavingsDebitReversal, AchSavingsCredit, AchSavingsDebit, BookentryCredit, BookentryDebit, AchDemandCcdCredit, AchDemandCcdDebit, AchDemandCtpCredit, Cheque, BankersDraft, CertifiedBankersDraft, BankCheque, BillOfExchangeAwaitingAcceptance, CertifiedCheque, LocalCheque, AchDemandCtpDebit, AchDemandCtxCredit, AchDemandCtxDebit, CreditTransfer, DebitTransfer, AchDemandCcdPlusCredit, AchDemandCcdPlusDebit, AchPrearrangedPaymentAndDeposit, AchSavingsCcdCredit, AchSavingsCcdDebit, AchSavingsCtpCredit, AchSavingsCtpDebit, AchSavingsCtxCredit, AchSavingsCtxDebit, AchSavingsCcdPlusCredit, PaymentToBankAccount, AchSavingsCcdPlusDebit, AcceptedBillOfExchange, ReferencedHomeBankingCreditTransfer, InterbankDebitTransfer, HomeBankingDebitTransfer, BankCard, DirectDebit, PaymentByPostgiro, TelereglementCfonbOptionA, UrgentCommercialPayment, UrgentTreasuryPayment, CreditCard, DebitCard, Bankgiro, StandingAgreement, SepaCreditTransfer, SepaDirectDebit, PromissoryNote, PromissoryNoteSignedByDebtor, PromissoryNoteSignedByDebtorEndorsedByBank, PromissoryNoteSignedByDebtorEndorsedByThirdParty, PromissoryNoteSignedByBank, PromissoryNoteSignedByBankEndorsedByAnotherBank, PromissoryNoteSignedByThirdParty, PromissoryNoteSignedByThirdPartyEndorsedByBank, OnlinePaymentService, TransferAdvice, BillDrawnByCreditorOnDebtor, BillDrawnByCreditorOnBank, BillDrawnByCreditorEndorsedByAnotherBank, BillDrawnByCreditorOnBankEndorsedByThirdParty, BillDrawnByCreditorOnThirdParty, BillDrawnByCreditorOnThirdPartyAcceptedAndEndorsedByBank, NotTransferableBankersDraft, NotTransferableLocalCheque, ReferenceGiro, UrgentGiro, FreeFormatGiro, RequestedMethodForPaymentNotUsed, ClearingBetweenPartners, ElectronicallyRecordedMonetaryClaims, MutuallyDefined. These are the names of the UNCL4461 payment means codes: https://docs.peppol.eu/poacc/billing/3.0/codelist/UNCL4461/",
    )
    accounting: UblDocumentAccounting | None = None
    vaTs: list[DocumentVAT] | None = Field(default=None, description="VAT recapitulation")
    lines: list[UblDocumentLine] | None = Field(default=None, description="Document lines")


class Attachment(WflowModel):
    """Represents a PEPPOL message attachment."""

    content: str | None = Field(default=None, description="Gets or sets the attachment content.")
    contentType: str | None = Field(default=None, description="Gets or sets the MIME content type.")
    name: str | None = Field(default=None, description="Gets or sets the attachment file name.")


class AttachmentInfo(WflowModel):
    """A PEPPOL message attachment listed in the message detail, without its content."""

    contentType: str | None = Field(default=None, description="Gets or sets the MIME content type.")
    name: str | None = Field(default=None, description="Gets or sets the attachment file name.")


class MessageMetadata(WflowModel):
    documentIdentifier: str | None = None
    documentFormat: str | None = None
    sentAt: WflowTimestamp | None = None
    processIdentifier: str | None = None


class PeppolMessageDetail(WflowModel):
    """Represents detailed PEPPOL message data including document content and metadata."""

    message: PeppolMessage | None = None
    document: UblDocument | None = None
    attachments: list[AttachmentInfo] | None = Field(
        default=None, description="Gets or sets the list of document attachments. Download the content by name."
    )
    metadata: MessageMetadata | None = None


class PeppolMessageRejectRequest(WflowModel):
    """Represents a request to reject a PEPPOL message."""

    reason: str | None = Field(
        default=None,
        description="One of: NoIssue, ReferencesIncorrect, LegalInformationIncorrect, ReceiverUnknown, ItemQualityInsufficient, DeliveryIssues, PricesIncorrect, QuantityIncorrect, ItemsIncorrect, PaymentTermsIncorrect, NotRecognized, FinanceIncorrect, PartiallyPaid, Other",
    )
    requiredAction: str | None = Field(
        default=None,
        description="One of: NoActionRequired, ProvideInformation, IssueNewInvoice, CreditFully, CreditPartially, CreditTheAmount, Other",
    )
    note: str | None = Field(default=None, description="Gets or sets an optional note with additional details.")


class SendDocumentViaPeppolRequestAttachment(WflowModel):
    fileId: str | None = None


class SendDocumentViaPeppolRequest(WflowModel):
    recipientPeppolId: str | None = None
    note: str | None = None
    attachments: list[SendDocumentViaPeppolRequestAttachment] | None = None
