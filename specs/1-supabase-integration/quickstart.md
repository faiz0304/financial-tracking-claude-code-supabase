# Quickstart Guide: Supabase Database Integration

## Prerequisites

- Python 3.11 or higher
- pip (Python package installer)
- Internet connection for Supabase database access
- Supabase account and project

## Setup

1. Clone or download the repository
2. Navigate to the project directory
3. Create a Supabase project at https://app.supabase.com and get your API URL and anonymous key
4. Create a `.env` file in the project root with your Supabase credentials:

```bash
SUPABASE_URL=your_supabase_api_url
SUPABASE_ANON_KEY=your_supabase_anon_key
```

5. Install dependencies:

```bash
pip install -r requirements.txt
```

6. Initialize the database connection:

```bash
python -m src.cli init
```

This will establish the connection to your Supabase database.

## Running the Application

### Command Line Interface (CLI)
```bash
python -m src.cli
```

### With Authentication
```bash
# Login to your account
python -m src.cli auth login --email user@example.com --password your_password

# Perform operations that require authentication
python -m src.cli data list
python -m src.cli data add --type transaction --content '{"amount": 100, "category": "food"}'
```

## Basic Operations

### Initialize the database connection
```bash
python -m src.cli init
```

### Authentication
```bash
# Login
python -m src.cli auth login --email user@example.com --password your_password

# Logout
python -m src.cli auth logout

# Check current session
python -m src.cli auth status
```

### Data Operations
```bash
# List your data
python -m src.cli data list --type transaction

# Add new data
python -m src.cli data add --type transaction --content '{"amount": 100, "category": "food", "date": "2026-04-05"}'

# Update existing data
python -m src.cli data update --id <data-id> --content '{"amount": 150, "category": "food", "date": "2026-04-05"}'

# Remove data
python -m src.cli data remove --id <data-id>
```

### Sync Operations
```bash
# Check sync status
python -m src.cli sync status

# Force sync (synchronize offline changes)
python -m src.cli sync run

# Clear sync queue
python -m src.cli sync clear
```

## Configuration

### Environment Variables

The application requires the following environment variables to connect to Supabase:

- `SUPABASE_URL`: Your Supabase project URL
- `SUPABASE_ANON_KEY`: Your Supabase anonymous key
- `SUPABASE_SERVICE_ROLE_KEY`: Your Supabase service role key (optional, for admin operations)

### Authentication Methods

The application supports multiple authentication methods:

1. **Email and Password**: Standard username/password authentication
2. **Magic Link**: Authentication via email link (passwordless)
3. **Social Providers**: Google, GitHub, etc. (if configured in Supabase)

## API Reference

### `init`
Initialize the database connection and verify credentials.

```bash
python -m src.cli init
```

### `auth`
Manage authentication and user sessions.

```bash
# Login with email/password
python -m src.cli auth login --email EMAIL --password PASSWORD

# Login with magic link
python -m src.cli auth login --email EMAIL --magic-link

# Logout
python -m src.cli auth logout

# Check session status
python -m src.cli auth status
```

### `data`
Manage application data stored in the Supabase database.

```bash
# List data with optional filters
python -m src.cli data list [--type TYPE] [--limit LIMIT] [--offset OFFSET]

# Add new data
python -m src.cli data add --type TYPE --content CONTENT_JSON

# Update existing data
python -m src.cli data update --id ID --content CONTENT_JSON

# Remove data
python -m src.cli data remove --id ID
```

### `sync`
Manage offline data synchronization.

```bash
# Check sync queue status
python -m src.cli sync status

# Execute pending sync operations
python -m src.cli sync run

# Clear the sync queue
python -m src.cli sync clear

# Reset local cache
python -m src.cli sync reset-cache
```

## Troubleshooting

### Database Connection Issues
If you encounter database errors:
1. Ensure your Supabase project is active and accessible
2. Verify that your SUPABASE_URL and SUPABASE_ANON_KEY are correct
3. Check your internet connection
4. Confirm that Row Level Security policies are properly configured

### Authentication Problems
If authentication fails:
1. Check that your email and password are correct
2. Verify that your account is confirmed (if using email/password)
3. Check that your Supabase Auth settings allow the authentication method you're using
4. Ensure your account hasn't been banned or disabled

### Sync Issues
If synchronization fails:
1. Check your internet connection
2. Verify that you're logged in to your account
3. Check the sync queue status for failed operations
4. Manually retry failed sync operations if needed