CREATE TABLE emails (
    id                UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    gmail_message_id  TEXT NOT NULL UNIQUE,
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
    original_body     TEXT,
    english_body      TEXT,
    created_at        TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at        TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_emails_thread ON emails (gmail_thread_id);
CREATE INDEX idx_emails_received ON emails (received_at);

CREATE TABLE attachments (
    id                UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email_id          UUID NOT NULL REFERENCES emails(id) ON DELETE CASCADE,
    original_filename TEXT,
    english_filename  TEXT,
    mime_type         TEXT,
    extension         TEXT,
    created_at        TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_attachments_email ON attachments (email_id);

CREATE TABLE summaries (
    id           UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email_id     UUID NOT NULL REFERENCES emails(id) ON DELETE CASCADE,
    summary      TEXT NOT NULL,
    topic        TEXT,
    generated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    expires_at   TIMESTAMPTZ
);

CREATE INDEX idx_summaries_email ON summaries (email_id);
