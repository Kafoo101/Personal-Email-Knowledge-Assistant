import psycopg
from psycopg.rows import dict_row
from personal_email_knowledge_assistant.config import DATABASE_URL

def get_connection():
    return psycopg.connect(DATABASE_URL, row_factory = dict_row)

def get_stored_gmail_id(conn):
    sql = "SELECT gmail_message_id FROM emails"
    with conn.cursor() as reader:
        reader.execute(sql)
        return [row['gmail_message_id'] for row in reader.fetchall()]

def email_batch_insert(conn, data):
    sql = "INSERT INTO emails(gmail_message_id, gmail_thread_id, sender, recipients, original_subject, english_subject, original_language, received_at, direction, gmail_labels, archive_status, processing_status, original_body, english_body) VALUES(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)"
    with conn.cursor() as inserter:
        inserter.executemany(sql, data)