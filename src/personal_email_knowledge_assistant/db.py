import psycopg
from psycopg.rows import dict_row
from personal_email_knowledge_assistant.config import DATABASE_URL

def get_connection():
    return psycopg.connect(DATABASE_URL, row_factory = dict_row)

def get_stored_gmail_id(conn, account):
    get_message_ids = "SELECT gmail_message_id FROM emails WHERE gmail_account = %s"
    with conn.cursor() as reader:
        reader.execute(get_message_ids, (account, ))
        return [row['gmail_message_id'] for row in reader.fetchall()]

def thread_batch_insert(conn, data):
    insert_thread = "INSERT INTO threads(gmail_account, gmail_thread_id) VALUES(%s, %s) ON CONFLICT DO NOTHING"
    with conn.cursor() as exe:
        exe.executemany(insert_thread, data)

def gmail_batch_insert(conn, data):
    insert_gmail = "INSERT INTO emails(gmail_account, gmail_message_id, gmail_thread_id, sender, recipients, original_subject, english_subject, original_language, received_at, direction, gmail_labels, archive_status, processing_status, body) VALUES(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)"
    with conn.cursor() as exe:
        exe.executemany(insert_gmail, data)