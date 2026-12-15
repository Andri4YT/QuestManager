PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS roles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS employees (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    phone TEXT,
    role_id INTEGER NOT NULL,
    is_active INTEGER NOT NULL DEFAULT 1
        CHECK (is_active IN (0, 1)),
    FOREIGN KEY (role_id) REFERENCES roles(id)
);

CREATE TABLE IF NOT EXISTS quests (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    description TEXT,
    duration_minutes INTEGER NOT NULL CHECK (duration_minutes > 0),
    base_price REAL NOT NULL DEFAULT 0 CHECK (base_price >= 0),
    is_active INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1))
);

CREATE TABLE IF NOT EXISTS schedule_templates (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    start_time TEXT NOT NULL,
    end_time TEXT NOT NULL,
    interval_minutes INTEGER NOT NULL CHECK (interval_minutes > 0)
);

CREATE TABLE IF NOT EXISTS quest_schedules (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    quest_id INTEGER NOT NULL,
    template_id INTEGER NOT NULL,
    weekday INTEGER NOT NULL CHECK (weekday BETWEEN 0 AND 6),
    start_time_override TEXT,
    end_time_override TEXT,
    interval_override INTEGER
        CHECK (interval_override IS NULL OR interval_override > 0),
    valid_from TEXT,
    valid_until TEXT,
    FOREIGN KEY (quest_id) REFERENCES quests(id),
    FOREIGN KEY (template_id) REFERENCES schedule_templates(id)
);

CREATE TABLE IF NOT EXISTS time_slots (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    quest_id INTEGER NOT NULL,
    start_at TEXT NOT NULL,
    end_at TEXT NOT NULL,
    is_active INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1)),
    UNIQUE (quest_id, start_at),
    FOREIGN KEY (quest_id) REFERENCES quests(id)
);

CREATE TABLE IF NOT EXISTS customers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    phone TEXT NOT NULL,
    email TEXT
);

CREATE TABLE IF NOT EXISTS bookings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    slot_id INTEGER NOT NULL,
    customer_id INTEGER NOT NULL,
    participants_count INTEGER NOT NULL CHECK (participants_count > 0),
    booking_source TEXT NOT NULL
        CHECK (booking_source IN ('website', 'phone', 'onsite')),
    base_price REAL NOT NULL CHECK (base_price >= 0),
    final_price REAL NOT NULL CHECK (final_price >= 0),
    discount_reason TEXT,
    booking_status TEXT NOT NULL DEFAULT 'confirmed'
        CHECK (booking_status IN (
            'pending', 'confirmed', 'cancelled', 'completed', 'no_show'
        )),
    payment_status TEXT NOT NULL DEFAULT 'unpaid'
        CHECK (payment_status IN (
            'unpaid', 'partial', 'paid', 'refunded'
        )),
    comment TEXT,
    started_at TEXT,
    actual_duration_minutes INTEGER,
    completed_at TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (slot_id) REFERENCES time_slots(id),
    FOREIGN KEY (customer_id) REFERENCES customers(id)
);

CREATE TABLE IF NOT EXISTS payments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    booking_id INTEGER NOT NULL,
    amount REAL NOT NULL CHECK (amount > 0),
    payment_method TEXT NOT NULL
        CHECK (payment_method IN ('cash', 'card', 'online')),
    paid_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (booking_id) REFERENCES bookings(id)
);

CREATE TABLE IF NOT EXISTS booking_operators (
    booking_id INTEGER NOT NULL,
    employee_id INTEGER NOT NULL,
    assigned_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (booking_id, employee_id),
    FOREIGN KEY (booking_id) REFERENCES bookings(id),
    FOREIGN KEY (employee_id) REFERENCES employees(id)
);

CREATE INDEX IF NOT EXISTS idx_slots_start
ON time_slots(start_at);

CREATE INDEX IF NOT EXISTS idx_bookings_status
ON bookings(booking_status);

CREATE INDEX IF NOT EXISTS idx_bookings_customer
ON bookings(customer_id);

 
CREATE UNIQUE INDEX IF NOT EXISTS idx_active_booking_slot
ON bookings(slot_id)
WHERE booking_status IN ('pending', 'confirmed');
