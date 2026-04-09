# User Guidance: Supabase Database Integration Project

This document provides step-by-step instructions on how to set up, configure, and use the Supabase Database Integration project.

## Prerequisites

Before starting, ensure you have the following installed:
- Python 3.8 or higher
- pip (Python package installer)
- Git (for cloning the repository)
- A Supabase account (free tier available at https://supabase.com)

## Step 1: Clone the Repository

```bash
git clone <your-repository-url>
cd <repository-directory>
```

## Step 2: Set Up the Virtual Environment

It's recommended to use a virtual environment to manage dependencies:

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

## Step 3: Install Dependencies

Install all required dependencies using pip:

```bash
pip install -r requirements.txt
```

If you don't have a requirements.txt file yet, install the key dependencies:

```bash
pip install supabase psycopg2-binary python-dotenv pytest cryptography
```

## Step 4: Configure Environment Variables

1. Copy the `.env.example` file to create a `.env` file:
```bash
cp .env.example .env
```

2. Obtain your Supabase credentials:
   - Go to your Supabase dashboard
   - Select your project
   - Navigate to Project Settings → API
   - Copy the "Project URL" and "anon key"

3. Update the `.env` file with your credentials:
```bash
SUPABASE_URL=your_project_url_here
SUPABASE_ANON_KEY=your_anon_key_here
```

## Step 5: Initialize the Database Connection

Run the initialization command to test the connection:

```bash
python -m src.cli init
```

This will verify that your Supabase credentials are correct and that the connection works.

## Step 6: Authentication Setup

To use the application, you need to authenticate:

```bash
# Register a new account
python -m src.cli auth signup --email your_email@example.com --password your_password

# After signup, check your email for a confirmation message
# Click the confirmation link in the email before attempting to log in

# Then log in to your account (after confirming email)
python -m src.cli auth login --email your_email@example.com --password your_password
```

## Step 7: Using the Application

### Managing Data

#### List all data:
```bash
python -m src.cli data list --type transaction
```

#### Create new data:
```bash
python -m src.cli data add --type transaction --content "{\"amount\": 100, \"category\": \"food\", \"date\": \"2023-01-01\"}"
```

#### Update existing data:
```bash
python -m src.cli data update --id your_record_id --content "{\"amount\": 150, \"category\": \"food\", \"date\": \"2023-01-01\"}"
```

#### Delete data:
```bash
python -m src.cli data remove --id your_record_id
```

#### Important Notes:
- Each CLI command runs as a separate process, so you may need to log in again for each data operation
- Use escaped quotes (\") when passing JSON content to avoid shell interpretation issues
- The correct command for deletion is "remove", not "delete"

### Sync Operations

#### Check sync status:
```bash
python -m src.cli sync status
```

#### Force sync (synchronize offline changes):
```bash
python -m src.cli sync run
```

### Logout

To log out of the current session:
```bash
python -m src.cli auth logout
```

## Step 8: Running Tests

To ensure everything is working correctly, run the tests:

```bash
# Run all tests
pytest

# Run unit tests
pytest tests/unit/

# Run integration tests
pytest tests/integration/
```

## Step 9: Working Offline

The application supports offline functionality:

1. When online, the application will sync data automatically
2. When offline, changes are stored locally and queued for sync
3. Once connectivity is restored, run `python -m src.cli sync run` to synchronize changes

## Troubleshooting

### Connection Issues
- Verify your Supabase credentials in the `.env` file
- Ensure your internet connection is working
- Check that your Supabase project is active

### Authentication Issues
- Make sure you've registered an account first
- Verify your email and password are correct
- Check that your account is verified (for email confirmation)

### Database Operations Fail
- Ensure Row Level Security (RLS) policies are properly configured in Supabase
- Verify you have the necessary permissions for the operations
- Check that your authentication token is still valid

### Offline Mode Not Working
- The application automatically detects online/offline status
- Changes made offline will be queued for sync
- Run `python -m src.cli sync status` to check pending operations

## Understanding the Architecture

### Directory Structure
```
src/
├── models/           # Data models (UserProfile, ApplicationData, etc.)
├── services/         # Business logic (DatabaseService, AuthService, etc.)
├── storage/          # Database connectivity (SupabaseClient, LocalCache)
├── cli/              # Command-line interface
└── lib/              # Utilities (encryption, validation)
```

### Key Features
- **Offline-First**: Works without internet connectivity
- **Real-Time**: Updates across devices using Supabase Realtime
- **Secure**: Authentication and authorization with JWT
- **Scalable**: Built on Supabase PostgreSQL with RLS

## Next Steps

1. Customize the data models in `src/models/` to fit your specific use case
2. Extend the CLI commands in `src/cli/main.py` with additional functionality
3. Add your own business logic to the services in `src/services/`
4. Configure additional Supabase features like Storage or Functions as needed

## Support

If you encounter any issues:
1. Check the troubleshooting section above
2. Review the error messages in the console
3. Examine the log files for more details
4. Consult the Supabase documentation for database-specific issues