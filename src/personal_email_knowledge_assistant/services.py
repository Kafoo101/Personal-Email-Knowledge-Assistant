# ALL exposed / call-ready functions are here
from personal_email_knowledge_assistant.db import (
    get_connection, 
    get_stored_gmail_id, 
    thread_batch_insert,
    gmail_batch_insert,
)

from personal_email_knowledge_assistant.gmail import (
    get_gmail_service,
    get_user_account,
    get_gmail_messages_id,
    get_gmail_message_details_formatted,
)

def retrieve_new_emails(days = 7):
    service         = get_gmail_service()
    user_account    = get_user_account(service)
    gmail_ids       = get_gmail_messages_id(service, days)
    with get_connection() as conn:
        old_ids     = get_stored_gmail_id(conn, user_account)
        gmail_ids   = [gid for gid in gmail_ids if gid not in old_ids]
        gmail_data  = [get_gmail_message_details_formatted(service, user_account, gid) for gid in gmail_ids]
        
        if not gmail_data:
            print("No new emails received, aborting process...")
            return

        thread_data = list({(user_account, row[2]) for row in gmail_data})
        thread_batch_insert(conn, thread_data)
        gmail_batch_insert(conn, gmail_data)

        print(f"Successfully inserted {len(gmail_data)} emails for {user_account}, subjects:")
        for idx, d in enumerate(gmail_data):
            print(f"{idx+1}. {d[5]}")