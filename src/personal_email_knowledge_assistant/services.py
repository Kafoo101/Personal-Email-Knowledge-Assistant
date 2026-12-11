# ALL exposed / call-ready functions are here
from personal_email_knowledge_assistant.db import (
    get_connection, 
    get_stored_gmail_id, 
    email_batch_insert,
)

from personal_email_knowledge_assistant.gmail import (
    get_gmail_service,
    get_gmail_messages_id,
    get_gmail_message_details_formatted,
)

def retrieve_new_emails(days = 7):
    service     = get_gmail_service()
    gmail_ids   = get_gmail_messages_id(service, days)
    with get_connection() as conn:
        old_ids     = get_stored_gmail_id(conn)
        gmail_ids   = [gid for gid in gmail_ids if gid not in old_ids]
        data        = [get_gmail_message_details_formatted(service, gid) for gid in gmail_ids]
        email_batch_insert(conn, data)

        print(f"successfully inserted {len(data)} emails, subjects:")
        for idx, d in enumerate(data):
            print(f"{idx+1}. {d[4]}")