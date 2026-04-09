"""
Main CLI Interface

This module provides the command-line interface for the Supabase database integration application.
"""

import sys
import argparse
import json
from typing import Dict, Any, List
from ..services.database_service import get_database_service
from ..services.auth_service import get_auth_service
from ..services.realtime_service import get_realtime_service
from ..services.offline_service import get_offline_service
from ..models.user_profile import UserProfile
from ..models.application_data import ApplicationData
from ..lib.validators import validate_email, validate_json


def create_parser() -> argparse.ArgumentParser:
    """
    Create the argument parser for the CLI.

    Returns:
        argparse.ArgumentParser: Configured argument parser
    """
    parser = argparse.ArgumentParser(
        description="Supabase Database Integration CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s init
  %(prog)s auth login --email user@example.com --password secret123
  %(prog)s data list --type transaction
  %(prog)s data add --type transaction --content '{"amount": 100, "category": "food"}'
  %(prog)s sync status
        """
    )

    subparsers = parser.add_subparsers(dest='command', help='Available commands')

    # Init command
    init_parser = subparsers.add_parser('init', help='Initialize database connection')
    init_parser.add_argument('--force', action='store_true', help='Force re-initialization')

    # Auth commands
    auth_parser = subparsers.add_parser('auth', help='Authentication commands')
    auth_subparsers = auth_parser.add_subparsers(dest='auth_command', help='Auth commands')

    login_parser = auth_subparsers.add_parser('login', help='Login to your account')
    login_parser.add_argument('--email', required=True, help='Your email address')
    login_parser.add_argument('--password', required=True, help='Your password')

    logout_parser = auth_subparsers.add_parser('logout', help='Logout from your account')

    signup_parser = auth_subparsers.add_parser('signup', help='Sign up for a new account (alias: register)')
    signup_parser.add_argument('--email', required=True, help='Your email address')
    signup_parser.add_argument('--password', required=True, help='Your password')
    signup_parser.add_argument('--full-name', help='Your full name')

    # Data commands
    data_parser = subparsers.add_parser('data', help='Data management commands')
    data_subparsers = data_parser.add_subparsers(dest='data_command', help='Data commands')

    list_parser = data_subparsers.add_parser('list', help='List your data')
    list_parser.add_argument('--type', help='Filter by data type (e.g., transaction, note)')
    list_parser.add_argument('--limit', type=int, default=10, help='Maximum number of results')
    list_parser.add_argument('--offset', type=int, default=0, help='Offset for pagination')

    add_parser = data_subparsers.add_parser('add', help='Add new data')
    add_parser.add_argument('--type', required=True, help='Type of data to add')
    add_parser.add_argument('--content', required=True, help='Content as JSON string')

    update_parser = data_subparsers.add_parser('update', help='Update existing data')
    update_parser.add_argument('--id', required=True, help='ID of the data item to update')
    update_parser.add_argument('--content', required=True, help='Updated content as JSON string')

    remove_parser = data_subparsers.add_parser('remove', help='Remove data')
    remove_parser.add_argument('--id', required=True, help='ID of the data item to remove')

    # Sync commands
    sync_parser = subparsers.add_parser('sync', help='Synchronization commands')
    sync_subparsers = sync_parser.add_subparsers(dest='sync_command', help='Sync commands')

    sync_status_parser = sync_subparsers.add_parser('status', help='Get sync status')
    sync_run_parser = sync_subparsers.add_parser('run', help='Execute pending sync operations')
    sync_clear_parser = sync_subparsers.add_parser('clear', help='Clear sync queue')

    return parser


def handle_init(args: argparse.Namespace) -> int:
    """
    Handle the init command.

    Args:
        args (argparse.Namespace): Parsed arguments

    Returns:
        int: Exit code
    """
    try:
        db_service = get_database_service()
        client = db_service.connect()

        print("✅ Successfully initialized database connection!")
        print(f"Connected to Supabase database")

        return 0
    except Exception as e:
        print(f"❌ Failed to initialize database connection: {str(e)}")
        return 1


def handle_auth_login(args: argparse.Namespace) -> int:
    """
    Handle the auth login command.

    Args:
        args (argparse.Namespace): Parsed arguments

    Returns:
        int: Exit code
    """
    try:
        auth_service = get_auth_service()

        # Validate email
        if not validate_email(args.email):
            print("❌ Invalid email format")
            return 1

        result = auth_service.login(args.email, args.password)

        if result["success"]:
            user = result["user"]
            session = result["session"]

            print("✅ Login successful!")
            print(f"Welcome, {user.email}!")
            print(f"Access token: {session['access_token'][:20]}...")

            return 0
        else:
            print(f"❌ Login failed: {result['error']}")
            return 1

    except Exception as e:
        print(f"❌ Error during login: {str(e)}")
        return 1


def handle_auth_logout(args: argparse.Namespace) -> int:
    """
    Handle the auth logout command.

    Args:
        args (argparse.Namespace): Parsed arguments

    Returns:
        int: Exit code
    """
    try:
        auth_service = get_auth_service()
        result = auth_service.logout()

        if result["success"]:
            print("✅ Successfully logged out!")
            return 0
        else:
            print(f"❌ Logout failed: {result['error']}")
            return 1

    except Exception as e:
        print(f"❌ Error during logout: {str(e)}")
        return 1


def handle_auth_signup(args: argparse.Namespace) -> int:
    """
    Handle the auth signup command.

    Args:
        args (argparse.Namespace): Parsed arguments

    Returns:
        int: Exit code
    """
    try:
        auth_service = get_auth_service()

        # Validate email
        if not validate_email(args.email):
            print("❌ Invalid email format")
            return 1

        result = auth_service.signup(args.email, args.password, args.full_name)

        if result["success"]:
            user = result["user"]
            print(f"✅ Account created successfully for {user.email}!")
            print("Please check your email to confirm your account.")
            return 0
        else:
            print(f"❌ Signup failed: {result['error']}")
            return 1

    except Exception as e:
        print(f"❌ Error during signup: {str(e)}")
        return 1


def handle_data_list(args: argparse.Namespace) -> int:
    """
    Handle the data list command.

    Args:
        args (argparse.Namespace): Parsed arguments

    Returns:
        int: Exit code
    """
    try:
        db_service = get_database_service()
        auth_service = get_auth_service()

        # Check if user is authenticated
        current_user = auth_service.get_current_user()
        if not current_user:
            print("❌ You must be logged in to access data")
            return 1

        # Fetch user data
        data = db_service.fetch_user_data(current_user.id, args.type)

        if data:
            print(f"📊 Found {len(data)} {'item' if len(data) == 1 else 'items'}:")
            for item in data[:args.limit]:
                print(f"- ID: {item.get('id', 'N/A')}")
                print(f"  Type: {item.get('data_type', 'N/A')}")
                print(f"  Content: {item.get('content', 'N/A')}")
                print(f"  Created: {item.get('created_at', 'N/A')}")
                print()
        else:
            print("📭 No data found.")

        return 0

    except Exception as e:
        print(f"❌ Error listing data: {str(e)}")
        return 1


def handle_data_add(args: argparse.Namespace) -> int:
    """
    Handle the data add command.

    Args:
        args (argparse.Namespace): Parsed arguments

    Returns:
        int: Exit code
    """
    try:
        db_service = get_database_service()
        auth_service = get_auth_service()

        # Check if user is authenticated
        current_user = auth_service.get_current_user()
        if not current_user:
            print("❌ You must be logged in to add data")
            return 1

        # Parse content JSON
        try:
            content = json.loads(args.content)
        except json.JSONDecodeError as e:
            print(f"❌ Invalid JSON content: {str(e)}")
            return 1

        # Save data
        result = db_service.save_data(current_user.id, args.type, content)

        if result["success"]:
            print("✅ Data added successfully!")
            print(f"ID: {result['data'].get('id', 'N/A')}")
            return 0
        else:
            print(f"❌ Failed to add data: {result['error']}")
            if result.get('queued_for_sync'):
                print(f"🔄 Operation queued for sync (ID: {result['queued_for_sync']})")
            return 1

    except Exception as e:
        print(f"❌ Error adding data: {str(e)}")
        return 1


def handle_data_update(args: argparse.Namespace) -> int:
    """
    Handle the data update command.

    Args:
        args (argparse.Namespace): Parsed arguments

    Returns:
        int: Exit code
    """
    try:
        db_service = get_database_service()
        auth_service = get_auth_service()

        # Check if user is authenticated
        current_user = auth_service.get_current_user()
        if not current_user:
            print("❌ You must be logged in to update data")
            return 1

        # Parse content JSON
        try:
            content = json.loads(args.content)
        except json.JSONDecodeError as e:
            print(f"❌ Invalid JSON content: {str(e)}")
            return 1

        # Update data
        result = db_service.update_data(args.id, current_user.id, content)

        if result["success"]:
            print("✅ Data updated successfully!")
            return 0
        else:
            print(f"❌ Failed to update data: {result['error']}")
            if result.get('queued_for_sync'):
                print(f"🔄 Operation queued for sync (ID: {result['queued_for_sync']})")
            return 1

    except Exception as e:
        print(f"❌ Error updating data: {str(e)}")
        return 1


def handle_data_remove(args: argparse.Namespace) -> int:
    """
    Handle the data remove command.

    Args:
        args (argparse.Namespace): Parsed arguments

    Returns:
        int: Exit code
    """
    try:
        db_service = get_database_service()
        auth_service = get_auth_service()

        # Check if user is authenticated
        current_user = auth_service.get_current_user()
        if not current_user:
            print("❌ You must be logged in to remove data")
            return 1

        # Remove data
        result = db_service.delete_data(args.id, current_user.id)

        if result["success"]:
            print("✅ Data removed successfully!")
            return 0
        else:
            print(f"❌ Failed to remove data: {result['error']}")
            if result.get('queued_for_sync'):
                print(f"🔄 Operation queued for sync (ID: {result['queued_for_sync']})")
            return 1

    except Exception as e:
        print(f"❌ Error removing data: {str(e)}")
        return 1


def handle_sync_status(args: argparse.Namespace) -> int:
    """
    Handle the sync status command.

    Args:
        args (argparse.Namespace): Parsed arguments

    Returns:
        int: Exit code
    """
    try:
        offline_service = get_offline_service()
        auth_service = get_auth_service()

        # Check if user is authenticated
        current_user = auth_service.get_current_user()
        if not current_user:
            print("❌ You must be logged in to check sync status")
            return 1

        # Get sync status
        status = offline_service.get_sync_status(current_user.id)

        print("🔄 Sync Status:")
        print(f"  Pending operations: {status['pending_operations']}")
        print(f"  Local data count: {status['local_data_count']}")
        print(f"  Online: {'Yes' if status.get('is_online', False) else 'No'}")
        if status.get('last_sync_time'):
            print(f"  Last sync: {status['last_sync_time']}")

        if status.get('error'):
            print(f"  Error: {status['error']}")

        return 0

    except Exception as e:
        print(f"❌ Error getting sync status: {str(e)}")
        return 1


def handle_sync_run(args: argparse.Namespace) -> int:
    """
    Handle the sync run command.

    Args:
        args (argparse.Namespace): Parsed arguments

    Returns:
        int: Exit code
    """
    try:
        db_service = get_database_service()
        auth_service = get_auth_service()

        # Check if user is authenticated
        current_user = auth_service.get_current_user()
        if not current_user:
            print("❌ You must be logged in to run sync")
            return 1

        # Execute sync
        result = db_service.execute_sync(current_user.id)

        print("🔄 Sync Results:")
        print(f"  Operations processed: {result['operations_processed']}")
        print(f"  Successful: {result['successful_operations']}")
        print(f"  Failed: {result['failed_operations']}")
        print(f"  Sync time: {result['sync_time']}")

        return 0

    except Exception as e:
        print(f"❌ Error running sync: {str(e)}")
        return 1


def handle_sync_clear(args: argparse.Namespace) -> int:
    """
    Handle the sync clear command.

    Args:
        args (argparse.Namespace): Parsed arguments

    Returns:
        int: Exit code
    """
    try:
        offline_service = get_offline_service()
        auth_service = get_auth_service()

        # Check if user is authenticated
        current_user = auth_service.get_current_user()
        if not current_user:
            print("❌ You must be logged in to clear sync queue")
            return 1

        # Clear sync queue
        count = offline_service.local_cache.clear_sync_queue(current_user.id)

        print(f"🗑️  Cleared {count} completed sync operations from the queue")

        return 0

    except Exception as e:
        print(f"❌ Error clearing sync queue: {str(e)}")
        return 1


def main() -> int:
    """
    Main entry point for the CLI application.

    Returns:
        int: Exit code
    """
    parser = create_parser()
    args = parser.parse_args()

    # If no command is provided, show help
    if not args.command:
        parser.print_help()
        return 0

    # Route to appropriate handler
    try:
        if args.command == 'init':
            return handle_init(args)

        elif args.command == 'auth':
            if not args.auth_command:
                print("❌ Please specify an auth command")
                return 1
            elif args.auth_command == 'login':
                return handle_auth_login(args)
            elif args.auth_command == 'logout':
                return handle_auth_logout(args)
            elif args.auth_command == 'signup' or args.auth_command == 'register':
                return handle_auth_signup(args)
            else:
                print(f"❌ Unknown auth command: {args.auth_command}")
                return 1

        elif args.command == 'data':
            if not args.data_command:
                print("❌ Please specify a data command")
                return 1
            elif args.data_command == 'list':
                return handle_data_list(args)
            elif args.data_command == 'add':
                return handle_data_add(args)
            elif args.data_command == 'update':
                return handle_data_update(args)
            elif args.data_command == 'remove':
                return handle_data_remove(args)
            else:
                print(f"❌ Unknown data command: {args.data_command}")
                return 1

        elif args.command == 'sync':
            if not args.sync_command:
                print("❌ Please specify a sync command")
                return 1
            elif args.sync_command == 'status':
                return handle_sync_status(args)
            elif args.sync_command == 'run':
                return handle_sync_run(args)
            elif args.sync_command == 'clear':
                return handle_sync_clear(args)
            else:
                print(f"❌ Unknown sync command: {args.sync_command}")
                return 1

        else:
            print(f"❌ Unknown command: {args.command}")
            return 1

    except KeyboardInterrupt:
        print("\n⚠️  Operation cancelled by user")
        return 0
    except Exception as e:
        print(f"❌ Unexpected error: {str(e)}")
        return 1


if __name__ == "__main__":
    sys.exit(main())