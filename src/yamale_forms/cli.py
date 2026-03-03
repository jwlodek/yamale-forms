"""Command-line interface for yamale-forms."""
import argparse
from .server import run_server


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description='Yamale Forms - Generate web forms from Yamale schemas'
    )
    parser.add_argument(
        '--host',
        default='127.0.0.1',
        help='Host to bind the server to (default: 127.0.0.1)'
    )
    parser.add_argument(
        '--port',
        type=int,
        default=5000,
        help='Port to bind the server to (default: 5000)'
    )
    parser.add_argument(
        '--no-debug',
        action='store_true',
        help='Disable debug mode'
    )
    
    args = parser.parse_args()
    
    run_server(
        host=args.host,
        port=args.port,
        debug=not args.no_debug
    )


if __name__ == '__main__':
    main()
