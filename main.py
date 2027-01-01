   #!/usr/bin/env python3
"""
Fortallix - Beta PII/GDPR Detection CLI
Main entry point for the application

This is the refactored main entry point that uses the new modular CLI system.
"""

import sys
import os
from pathlib import Path

def main():
    """Main entry point for Fortallix CLI application."""
    try: 
        # Add the levox package to Python path
        levox_path = Path(__file__).parent / "levox"
        if str(levox_path) not in sys.path:
            sys.path.insert(0, str(levox_path))

        # Import the new CLI system
        from levox.cli.commands import cli
        
        # If arguments are provided, dispatch directly to CLI (non-interactive)
        if len(sys.argv) > 1:
            try:
                cli.main(args=sys.argv[1:], standalone_mode=False)
            except SystemExit as e:
                # Click may call sys.exit; respect exit code
                sys.exit(e.code)
            except Exception as e:
                # SECURITY: Don't expose sensitive error details in production
                import os
                if os.getenv('FORTALLIX_DEBUG', '').lower() in ('1', 'true', 'yes'):
                    print(f"Fatal error: {e}", file=sys.stderr)
                else:
                    print("Fatal error: An unexpected error occurred. Enable debug mode for details.", file=sys.stderr)
                sys.exit(2)
            return

        # Interactive mode - import and run interactive CLI
        from levox.cli.interactive import InteractiveCLI
        
        interactive_cli = InteractiveCLI()
        interactive_cli.run()
        
    except KeyboardInterrupt:
        print("\nOperation cancelled by user.")
        sys.exit(1)
    except Exception as e:
        # SECURITY: Don't expose sensitive error details in production
        import os
        if os.getenv('FORTALLIX_DEBUG', '').lower() in ('1', 'true', 'yes'):
            print(f"Fatal error: {e}", file=sys.stderr)
        else:
            print("Fatal error: An unexpected error occurred. Enable debug mode for details.", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
