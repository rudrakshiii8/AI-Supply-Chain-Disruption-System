
import pandas as pd
from pathlib import Path
import base64
from email.message import EmailMessage

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build


# Permission to send emails from the manager's Gmail
SCOPES = ["https://www.googleapis.com/auth/gmail.send"]


def get_supplier_email(product_id, supplier_name):
    project_root = Path(__file__).resolve().parent.parent
    supplier_file = project_root / "data" / "suppliers.csv"

    suppliers_df = pd.read_csv(supplier_file)

    selected_supplier = suppliers_df[
        (suppliers_df["product_id"] == product_id)
        & (suppliers_df["supplier_name"] == supplier_name)
    ]

    if selected_supplier.empty:
        return None

    email = selected_supplier.iloc[0]["email"]

    if pd.isna(email) or not str(email).strip():
        return None

    return str(email).strip()


def get_gmail_service():
    project_root = Path(__file__).resolve().parent.parent
    credentials_file = project_root / "credentials.json"
    token_file = project_root / "token.json"

    if not credentials_file.exists():
        raise FileNotFoundError("credentials.json not found!")

    creds = None

    if token_file.exists():
        creds = Credentials.from_authorized_user_file(
            str(token_file), SCOPES
        )

    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())

    if not creds or not creds.valid:
        flow = InstalledAppFlow.from_client_secrets_file(
            str(credentials_file), SCOPES
        )
        creds = flow.run_local_server(port=0)

    token_file.write_text(creds.to_json())

    return build("gmail", "v1", credentials=creds)


def send_supplier_email(to_email, supplier_name, subject, body):
    service = get_gmail_service()

    message = EmailMessage()
    message["To"] = to_email
    message["Subject"] = subject
    message.set_content(body)

    encoded_message = base64.urlsafe_b64encode(
        message.as_bytes()
    ).decode()

    result = service.users().messages().send(
        userId="me",
        body={"raw": encoded_message}
    ).execute()

    return result.get("id")
