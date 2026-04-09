# Data Model: Supabase Database Integration

## Entities

### User Profile
Represents a user account in the system

**Fields**:
- `id`: UUID (Primary Key, Auto-generated, matches Supabase Auth user ID)
- `email`: String (Unique, required)
- `username`: String (Optional, unique)
- `full_name`: String (Optional)
- `avatar_url`: String (Optional, URL)
- `created_at`: Timestamp (Auto-generated)
- `updated_at`: Timestamp (Auto-generated, updated on change)

**Validation Rules**:
- Email must be a valid email address
- Username must be 3-30 characters, alphanumeric with underscores/hyphens
- Avatar URL must be a valid URL if provided

### Application Data
Core data entities specific to the application domain

**Fields**:
- `id`: UUID (Primary Key, Auto-generated)
- `user_id`: UUID (Foreign Key referencing users.id, required)
- `data_type`: String (Required, e.g., "transaction", "note", "setting")
- `content`: JSONB (Required, actual data payload)
- `created_at`: Timestamp (Auto-generated)
- `updated_at`: Timestamp (Auto-generated, updated on change)
- `version`: Integer (Default: 1, incremented on updates)

**Validation Rules**:
- user_id must reference an existing user
- data_type must be one of the predefined types
- content must be valid JSON

### Session Token
Authentication and authorization information

**Fields**:
- `id`: UUID (Primary Key, Auto-generated)
- `user_id`: UUID (Foreign Key referencing users.id, required)
- `token_type`: String (Enum: "access", "refresh", required)
- `token_hash`: String (Hashed token, required)
- `expires_at`: Timestamp (Required)
- `created_at`: Timestamp (Auto-generated)

**Validation Rules**:
- expires_at must be in the future
- token_hash must be properly hashed

### Sync Queue
Temporary storage for offline changes awaiting synchronization

**Fields**:
- `id`: UUID (Primary Key, Auto-generated)
- `user_id`: UUID (Foreign Key referencing users.id, required)
- `operation`: String (Enum: "INSERT", "UPDATE", "DELETE", required)
- `table_name`: String (Required, name of the affected table)
- `record_id`: UUID (Required, ID of the affected record)
- `payload`: JSONB (Content of the change for INSERT/UPDATE operations)
- `status`: String (Enum: "pending", "syncing", "completed", "failed", default: "pending")
- `created_at`: Timestamp (Auto-generated)
- `synced_at`: Timestamp (When synchronization completed, nullable)

**Validation Rules**:
- operation must be one of the allowed values
- status transitions must follow the sequence: pending → syncing → (completed OR failed)

## Relationships

### User Profile to Application Data
- One user can have multiple application data records
- Foreign key: `application_data.user_id` references `user_profiles.id`
- Cascade delete: When user is deleted, their application data is also deleted

### User Profile to Session Token
- One user can have multiple session tokens
- Foreign key: `session_tokens.user_id` references `user_profiles.id`
- No cascade delete (tokens should be managed separately)

### User Profile to Sync Queue
- One user can have multiple sync queue entries
- Foreign key: `sync_queue.user_id` references `user_profiles.id`
- Cascade delete: When user is deleted, their sync queue entries are also deleted

## Database Schema

```sql
-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- User profiles table (linked to auth.users)
CREATE TABLE public.profiles (
    id UUID REFERENCES auth.users NOT NULL PRIMARY KEY,
    email TEXT UNIQUE NOT NULL,
    username TEXT UNIQUE,
    full_name TEXT,
    avatar_url TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Application data table
CREATE TABLE public.application_data (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    user_id UUID NOT NULL REFERENCES public.profiles(id) ON DELETE CASCADE,
    data_type TEXT NOT NULL,
    content JSONB NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    version INTEGER DEFAULT 1
);

-- Session tokens table
CREATE TABLE public.session_tokens (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    user_id UUID NOT NULL REFERENCES public.profiles(id),
    token_type TEXT NOT NULL CHECK (token_type IN ('access', 'refresh')),
    token_hash TEXT NOT NULL,
    expires_at TIMESTAMP WITH TIME ZONE NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Sync queue table
CREATE TABLE public.sync_queue (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    user_id UUID NOT NULL REFERENCES public.profiles(id) ON DELETE CASCADE,
    operation TEXT NOT NULL CHECK (operation IN ('INSERT', 'UPDATE', 'DELETE')),
    table_name TEXT NOT NULL,
    record_id UUID NOT NULL,
    payload JSONB,
    status TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'syncing', 'completed', 'failed')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    synced_at TIMESTAMP WITH TIME ZONE
);

-- Row Level Security policies
ALTER TABLE public.profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.application_data ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.session_tokens ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.sync_queue ENABLE ROW LEVEL SECURITY;

-- Policies for profiles table
CREATE POLICY "Users can view own profile" ON public.profiles
    FOR SELECT TO authenticated
    USING (auth.uid() = id);

CREATE POLICY "Users can update own profile" ON public.profiles
    FOR UPDATE TO authenticated
    USING (auth.uid() = id)
    WITH CHECK (auth.uid() = id);

-- Policies for application_data table
CREATE POLICY "Users can view own data" ON public.application_data
    FOR SELECT TO authenticated
    USING (user_id = auth.uid());

CREATE POLICY "Users can insert own data" ON public.application_data
    FOR INSERT TO authenticated
    WITH CHECK (user_id = auth.uid());

CREATE POLICY "Users can update own data" ON public.application_data
    FOR UPDATE TO authenticated
    USING (user_id = auth.uid())
    WITH CHECK (user_id = auth.uid());

CREATE POLICY "Users can delete own data" ON public.application_data
    FOR DELETE TO authenticated
    USING (user_id = auth.uid());

-- Policies for session_tokens table
CREATE POLICY "Users can view own tokens" ON public.session_tokens
    FOR SELECT TO authenticated
    USING (user_id = auth.uid());

CREATE POLICY "Users can insert own tokens" ON public.session_tokens
    FOR INSERT TO authenticated
    WITH CHECK (user_id = auth.uid());

CREATE POLICY "Users can delete own tokens" ON public.session_tokens
    FOR DELETE TO authenticated
    USING (user_id = auth.uid());

-- Policies for sync_queue table
CREATE POLICY "Users can view own sync queue" ON public.sync_queue
    FOR SELECT TO authenticated
    USING (user_id = auth.uid());

CREATE POLICY "Users can insert own sync queue items" ON public.sync_queue
    FOR INSERT TO authenticated
    WITH CHECK (user_id = auth.uid());

CREATE POLICY "Users can update own sync queue items" ON public.sync_queue
    FOR UPDATE TO authenticated
    USING (user_id = auth.uid());

CREATE POLICY "Users can delete own sync queue items" ON public.sync_queue
    FOR DELETE TO authenticated
    USING (user_id = auth.uid());

-- Indexes for performance
CREATE INDEX idx_application_data_user_id ON public.application_data(user_id);
CREATE INDEX idx_application_data_type ON public.application_data(data_type);
CREATE INDEX idx_session_tokens_user_id ON public.session_tokens(user_id);
CREATE INDEX idx_session_tokens_expires_at ON public.session_tokens(expires_at);
CREATE INDEX idx_sync_queue_user_id ON public.sync_queue(user_id);
CREATE INDEX idx_sync_queue_status ON public.sync_queue(status);
CREATE INDEX idx_sync_queue_created_at ON public.sync_queue(created_at);
```

## Validation Rules

### User Profile Validation
1. Email uniqueness validation across the system
2. Username format validation (alphanumeric with underscores/hyphens only)
3. Avatar URL format validation when provided

### Application Data Validation
1. User ownership validation through RLS
2. Data type enumeration validation
3. JSON content validation
4. Version increment validation on updates

### Session Token Validation
1. Token expiration validation
2. Hash validation for security
3. User ownership validation through RLS

### Sync Queue Validation
1. Operation type validation (INSERT, UPDATE, DELETE)
2. Status transition validation
3. User ownership validation through RLS
4. Payload validation based on operation type