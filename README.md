# Supabase Database Integration

This project implements a Supabase database integration with authentication, real-time synchronization, and offline capabilities to provide persistent, secure data storage for applications.

## Features

- **Persistent Data Storage**: Store and retrieve application data in Supabase PostgreSQL database
- **Secure Data Access**: Authentication and authorization using Supabase Auth
- **Real-time Data Updates**: Synchronization across devices using Supabase Realtime
- **Offline Capability**: Local caching with synchronization when connectivity returns

## Prerequisites

- Python 3.11 or higher
- Pip package manager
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

## Configuration

### Environment Variables

The application requires the following environment variables to connect to Supabase:

- `SUPABASE_URL`: Your Supabase project URL
- `SUPABASE_ANON_KEY`: Your Supabase anonymous key
- `SUPABASE_SERVICE_ROLE_KEY`: Your Supabase service role key (optional, for admin operations)

## License

This project is licensed under the MIT License.