#!/usr/bin/env python3
"""
Main application entry point for the betting scanner system.
This file provides a simple command-line interface to run different components.
"""

import sys
import argparse
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

def main():
    """Main entry point for the application."""
    parser = argparse.ArgumentParser(
        description='Betting Scanner System - Multi-component application',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --component account_manager
  python main.py --component premium_ui
  python main.py --component simple_ui
  python main.py --component test_auth
        """
    )
    
    parser.add_argument(
        '--component', '-c',
        choices=['account_manager', 'premium_ui', 'simple_ui', 'test_auth'],
        required=True,
        help='Component to run'
    )
    
    parser.add_argument(
        '--debug', '-d',
        action='store_true',
        help='Enable debug logging'
    )
    
    args = parser.parse_args()
    
    # Configure logging level
    if args.debug:
        logging.getLogger().setLevel(logging.DEBUG)
    
    logger = logging.getLogger(__name__)
    logger.info(f"Starting {args.component} component")
    
    try:
        if args.component == 'account_manager':
            from account_manager import AccountManager
            manager = AccountManager()
            manager.run()
            
        elif args.component == 'premium_ui':
            from premium_ui import PremiumUI
            ui = PremiumUI()
            ui.run()
            
        elif args.component == 'simple_ui':
            from simple_ui import SimpleUI
            ui = SimpleUI()
            ui.run()
            
        elif args.component == 'test_auth':
            from test_auth import TestAuth
            tester = TestAuth()
            tester.run()
            
    except ImportError as e:
        logger.error(f"Failed to import {args.component}: {e}")
        print(f"Error: Could not import {args.component}. Make sure all dependencies are installed.")
        print(f"Import error: {e}")
        sys.exit(1)
        
    except Exception as e:
        logger.error(f"Error running {args.component}: {e}")
        print(f"Error: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()