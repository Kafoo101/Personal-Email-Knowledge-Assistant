BEGIN;

CREATE TABLE threads (
    gmail_account     TEXT NOT NULL,
    gmail_thread_id   TEXT NOT NULL,
    created_at        TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at        TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (gmail_account, gmail_thread_id)
);

CREATE TABLE emails (
    gmail_account     TEXT NOT NULL,
    gmail_message_id  TEXT NOT NULL,
    gmail_thread_id   TEXT NOT NULL,
    sender            TEXT,
    recipients        JSONB,
    original_subject  TEXT,
    english_subject   TEXT,
    original_language TEXT,
    received_at       TIMESTAMPTZ,
    direction         TEXT NOT NULL CHECK (direction IN ('received', 'sent')),
    gmail_labels      TEXT[] NOT NULL DEFAULT '{}',
    archive_status    TEXT NOT NULL DEFAULT 'regular'
                      CHECK (archive_status IN ('regular', 'archived')),
    processing_status TEXT NOT NULL DEFAULT 'pending'
                      CHECK (processing_status IN ('pending', 'processing', 'completed', 'failed')),
    body              TEXT,
    created_at        TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at        TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (gmail_account, gmail_message_id),
    FOREIGN KEY (gmail_account, gmail_thread_id) REFERENCES threads(gmail_account, gmail_thread_id)
);

CREATE INDEX idx_emails_thread ON emails (gmail_account, gmail_thread_id);
CREATE INDEX idx_emails_received ON emails (gmail_account, received_at);
CREATE INDEX idx_emails_todo ON emails (received_at) WHERE processing_status IN ('pending', 'failed');

CREATE TABLE attachments (
    id                UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    gmail_account     TEXT NOT NULL,
    gmail_message_id  TEXT NOT NULL,
    file_name         TEXT,
    mime_type         TEXT,
    extension         TEXT,
    created_at        TIMESTAMPTZ NOT NULL DEFAULT now(),
    FOREIGN KEY (gmail_account, gmail_message_id) REFERENCES emails (gmail_account, gmail_message_id) ON DELETE CASCADE
);

CREATE INDEX idx_attachments_email ON attachments (gmail_account, gmail_message_id);

CREATE TABLE email_summaries (
    gmail_account       TEXT NOT NULL,
    gmail_message_id    TEXT NOT NULL,
    summary             TEXT NOT NULL,
    topic               TEXT,
    summary_model       TEXT,
    generated_at        TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (gmail_account, gmail_message_id),
    FOREIGN KEY (gmail_account, gmail_message_id) REFERENCES emails(gmail_account, gmail_message_id) ON DELETE CASCADE
);

CREATE TABLE thread_summaries (
    gmail_account       TEXT NOT NULL,
    gmail_thread_id     TEXT NOT NULL,
    summary             TEXT NOT NULL,
    topic               TEXT,
    summary_model       TEXT,
    email_count         INT NOT NULL,
    generated_at        TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (gmail_account, gmail_thread_id),
    FOREIGN KEY (gmail_account, gmail_thread_id) REFERENCES threads (gmail_account, gmail_thread_id) ON DELETE CASCADE
);

COMMIT;