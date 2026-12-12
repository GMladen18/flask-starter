-- The shape of the "Обмени умение" database.
-- Run it with `flask --app flask_template init-db` (this wipes all data).

DROP TABLE IF EXISTS blocks;
DROP TABLE IF EXISTS reports;
DROP TABLE IF EXISTS mentor_profiles;
DROP TABLE IF EXISTS initiative_requests;
DROP TABLE IF EXISTS event_registrations;
DROP TABLE IF EXISTS events;
DROP TABLE IF EXISTS group_members;
DROP TABLE IF EXISTS interest_groups;
DROP TABLE IF EXISTS messages;
DROP TABLE IF EXISTS thread_reads;
DROP TABLE IF EXISTS message_threads;
DROP TABLE IF EXISTS reviews;
DROP TABLE IF EXISTS credit_transactions;
DROP TABLE IF EXISTS lessons;
DROP TABLE IF EXISTS lesson_requests;
DROP TABLE IF EXISTS offers;
DROP TABLE IF EXISTS categories;
DROP TABLE IF EXISTS users;

CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE COLLATE NOCASE,
    password_hash TEXT NOT NULL,
    avatar_url TEXT NOT NULL DEFAULT '',
    city TEXT NOT NULL DEFAULT 'Добрич',
    bio TEXT NOT NULL DEFAULT '',
    interests TEXT NOT NULL DEFAULT '',
    preferred_format TEXT NOT NULL DEFAULT 'both'
        CHECK (preferred_format IN ('online', 'in_person', 'both')),
    availability TEXT NOT NULL DEFAULT '',
    availability_slot TEXT NOT NULL DEFAULT 'flexible'
        CHECK (availability_slot IN ('weekdays', 'weekends', 'evenings', 'flexible')),
    birth_year INTEGER,
    is_minor INTEGER NOT NULL DEFAULT 0 CHECK (is_minor IN (0, 1)),
    guardian_consent INTEGER NOT NULL DEFAULT 0 CHECK (guardian_consent IN (0, 1)),
    profile_public INTEGER NOT NULL DEFAULT 1 CHECK (profile_public IN (0, 1)),
    show_availability INTEGER NOT NULL DEFAULT 1 CHECK (show_availability IN (0, 1)),
    allow_messages INTEGER NOT NULL DEFAULT 1 CHECK (allow_messages IN (0, 1)),
    simple_mode INTEGER NOT NULL DEFAULT 0 CHECK (simple_mode IN (0, 1)),
    text_size TEXT NOT NULL DEFAULT 'normal'
        CHECK (text_size IN ('normal', 'large', 'xlarge')),
    is_admin INTEGER NOT NULL DEFAULT 0 CHECK (is_admin IN (0, 1)),
    is_blocked INTEGER NOT NULL DEFAULT 0 CHECK (is_blocked IN (0, 1)),
    verified_adult INTEGER NOT NULL DEFAULT 0 CHECK (verified_adult IN (0, 1)),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    slug TEXT NOT NULL UNIQUE,
    icon TEXT NOT NULL DEFAULT '✦',
    description TEXT NOT NULL DEFAULT '',
    image_url TEXT NOT NULL DEFAULT '',
    sort_order INTEGER NOT NULL DEFAULT 0,
    is_active INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1)),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE offers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    kind TEXT NOT NULL CHECK (kind IN ('teach', 'learn')),
    title TEXT NOT NULL,
    category_id INTEGER REFERENCES categories(id) ON DELETE SET NULL,
    description TEXT NOT NULL,
    level TEXT NOT NULL DEFAULT 'beginner'
        CHECK (level IN ('beginner', 'intermediate', 'advanced')),
    audience TEXT NOT NULL DEFAULT '',
    duration_minutes INTEGER NOT NULL DEFAULT 60 CHECK (duration_minutes BETWEEN 15 AND 480),
    format TEXT NOT NULL DEFAULT 'both'
        CHECK (format IN ('online', 'in_person', 'both')),
    city TEXT NOT NULL DEFAULT 'Добрич',
    availability TEXT NOT NULL DEFAULT '',
    availability_slot TEXT NOT NULL DEFAULT 'flexible'
        CHECK (availability_slot IN ('weekdays', 'weekends', 'evenings', 'flexible')),
    image_url TEXT NOT NULL DEFAULT '',
    initiative TEXT NOT NULL DEFAULT ''
        CHECK (initiative IN ('', 'connected', 'first', 'local')),
    credit_cost INTEGER NOT NULL DEFAULT 1 CHECK (credit_cost BETWEEN 0 AND 10),
    status TEXT NOT NULL DEFAULT 'active'
        CHECK (status IN ('active', 'pending', 'removed')),
    view_count INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE lesson_requests (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    offer_id INTEGER NOT NULL REFERENCES offers(id) ON DELETE CASCADE,
    requester_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    teacher_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    message TEXT NOT NULL DEFAULT '',
    proposed_date TEXT NOT NULL,
    proposed_time TEXT NOT NULL,
    duration_minutes INTEGER NOT NULL DEFAULT 60,
    format TEXT NOT NULL DEFAULT 'online'
        CHECK (format IN ('online', 'in_person')),
    place TEXT NOT NULL DEFAULT '',
    credit_cost INTEGER NOT NULL DEFAULT 0 CHECK (credit_cost BETWEEN 0 AND 10),
    status TEXT NOT NULL DEFAULT 'pending'
        CHECK (status IN ('pending', 'accepted', 'declined', 'cancelled')),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    responded_at TEXT
);

CREATE TABLE lessons (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    request_id INTEGER UNIQUE REFERENCES lesson_requests(id) ON DELETE CASCADE,
    offer_id INTEGER REFERENCES offers(id) ON DELETE SET NULL,
    teacher_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    student_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title TEXT NOT NULL,
    category_id INTEGER REFERENCES categories(id) ON DELETE SET NULL,
    lesson_date TEXT NOT NULL,
    start_time TEXT NOT NULL,
    duration_minutes INTEGER NOT NULL DEFAULT 60,
    format TEXT NOT NULL DEFAULT 'online'
        CHECK (format IN ('online', 'in_person')),
    place TEXT NOT NULL DEFAULT '',
    credit_cost INTEGER NOT NULL DEFAULT 0 CHECK (credit_cost BETWEEN 0 AND 10),
    is_free INTEGER NOT NULL DEFAULT 0 CHECK (is_free IN (0, 1)),
    status TEXT NOT NULL DEFAULT 'confirmed'
        CHECK (status IN ('confirmed', 'completed', 'cancelled')),
    completed_at TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE credit_transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    amount INTEGER NOT NULL CHECK (amount <> 0),
    kind TEXT NOT NULL CHECK (kind IN ('welcome', 'earned', 'spent', 'adjustment')),
    lesson_id INTEGER REFERENCES lessons(id) ON DELETE SET NULL,
    description TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE UNIQUE INDEX one_credit_row_per_user_per_lesson
    ON credit_transactions(lesson_id, user_id)
    WHERE lesson_id IS NOT NULL;

CREATE TABLE reviews (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    lesson_id INTEGER NOT NULL REFERENCES lessons(id) ON DELETE CASCADE,
    author_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    subject_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    rating INTEGER NOT NULL CHECK (rating BETWEEN 1 AND 5),
    comment TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (lesson_id, author_id)
);

CREATE TABLE message_threads (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_a_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    user_b_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (user_a_id, user_b_id),
    CHECK (user_a_id < user_b_id)
);

CREATE TABLE thread_reads (
    thread_id INTEGER NOT NULL REFERENCES message_threads(id) ON DELETE CASCADE,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    last_read_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (thread_id, user_id)
);

CREATE TABLE messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    thread_id INTEGER NOT NULL REFERENCES message_threads(id) ON DELETE CASCADE,
    sender_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    body TEXT NOT NULL,
    is_system INTEGER NOT NULL DEFAULT 0 CHECK (is_system IN (0, 1)),
    request_id INTEGER REFERENCES lesson_requests(id) ON DELETE SET NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE interest_groups (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    slug TEXT NOT NULL UNIQUE,
    description TEXT NOT NULL DEFAULT '',
    category_id INTEGER REFERENCES categories(id) ON DELETE SET NULL,
    owner_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    meeting_info TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE group_members (
    group_id INTEGER NOT NULL REFERENCES interest_groups(id) ON DELETE CASCADE,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    role TEXT NOT NULL DEFAULT 'member' CHECK (role IN ('member', 'moderator')),
    joined_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (group_id, user_id)
);

CREATE TABLE events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    category_id INTEGER REFERENCES categories(id) ON DELETE SET NULL,
    organizer_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    group_id INTEGER REFERENCES interest_groups(id) ON DELETE SET NULL,
    initiative TEXT NOT NULL DEFAULT ''
        CHECK (initiative IN ('', 'connected', 'first', 'local')),
    event_date TEXT NOT NULL,
    start_time TEXT NOT NULL,
    end_time TEXT NOT NULL,
    venue_type TEXT NOT NULL DEFAULT 'public'
        CHECK (venue_type IN ('library', 'chitalishte', 'school', 'university',
                              'youth_center', 'public_space', 'cultural_center', 'online')),
    venue_name TEXT NOT NULL,
    capacity INTEGER NOT NULL DEFAULT 20 CHECK (capacity BETWEEN 1 AND 500),
    is_free INTEGER NOT NULL DEFAULT 1 CHECK (is_free IN (0, 1)),
    status TEXT NOT NULL DEFAULT 'published'
        CHECK (status IN ('published', 'cancelled')),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE event_registrations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_id INTEGER NOT NULL REFERENCES events(id) ON DELETE CASCADE,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    status TEXT NOT NULL DEFAULT 'registered'
        CHECK (status IN ('registered', 'cancelled')),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (event_id, user_id)
);

CREATE TABLE initiative_requests (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    initiative TEXT NOT NULL CHECK (initiative IN ('connected', 'first', 'local')),
    request_type TEXT NOT NULL
        CHECK (request_type IN ('need_help', 'volunteer', 'mentor', 'organizer',
                                'mentee', 'feedback')),
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    on_behalf_name TEXT NOT NULL DEFAULT '',
    consent INTEGER NOT NULL DEFAULT 0 CHECK (consent IN (0, 1)),
    topic TEXT NOT NULL,
    details TEXT NOT NULL DEFAULT '',
    preferred_format TEXT NOT NULL DEFAULT 'in_person'
        CHECK (preferred_format IN ('online', 'in_person', 'both')),
    availability TEXT NOT NULL DEFAULT '',
    city TEXT NOT NULL DEFAULT 'Добрич',
    attachment_url TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL DEFAULT 'open'
        CHECK (status IN ('open', 'matched', 'closed')),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE mentor_profiles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL UNIQUE REFERENCES users(id) ON DELETE CASCADE,
    headline TEXT NOT NULL,
    experience TEXT NOT NULL,
    specialization TEXT NOT NULL,
    qualifications TEXT NOT NULL DEFAULT '',
    availability TEXT NOT NULL DEFAULT '',
    is_verified INTEGER NOT NULL DEFAULT 0 CHECK (is_verified IN (0, 1)),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE reports (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    reporter_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    reported_user_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
    reported_offer_id INTEGER REFERENCES offers(id) ON DELETE SET NULL,
    reported_event_id INTEGER REFERENCES events(id) ON DELETE SET NULL,
    reason TEXT NOT NULL,
    details TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL DEFAULT 'open'
        CHECK (status IN ('open', 'resolved', 'dismissed')),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    resolved_at TEXT
);

CREATE TABLE blocks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    blocker_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    blocked_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (blocker_id, blocked_id),
    CHECK (blocker_id <> blocked_id)
);

CREATE INDEX idx_offers_user ON offers(user_id);
CREATE INDEX idx_offers_search ON offers(status, kind, category_id, format, level);
CREATE INDEX idx_offers_created ON offers(created_at);
CREATE INDEX idx_requests_teacher ON lesson_requests(teacher_id, status);
CREATE INDEX idx_requests_requester ON lesson_requests(requester_id, status);
CREATE INDEX idx_lessons_teacher ON lessons(teacher_id, lesson_date);
CREATE INDEX idx_lessons_student ON lessons(student_id, lesson_date);
CREATE INDEX idx_messages_thread ON messages(thread_id, created_at);
CREATE INDEX idx_events_date ON events(event_date, status);
CREATE INDEX idx_reports_status ON reports(status, created_at);
CREATE INDEX idx_initiative_status ON initiative_requests(initiative, status);
