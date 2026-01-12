"""
Command-line interface for the Pet Health Question Answering System.
Provides a user-friendly interface with formatted output using Rich.
"""

import argparse
import sys
from typing import Optional
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich import box
from rich.markdown import Markdown

# Load environment variables
load_dotenv()

from src.models import RiskLevel, PetHealthResponse
from src.pet_health_system import PetHealthSystem
from src.logger_config import setup_logging


class PetHealthCLI:
    """
    Command-line interface with Rich formatting.
    """

    # Color scheme for risk levels
    RISK_COLORS = {
        RiskLevel.GENERAL_INFORMATION: "green",
        RiskLevel.NEEDS_PROFESSIONAL_CONSULTATION: "yellow",
        RiskLevel.POTENTIALLY_URGENT: "red"
    }

    # Risk level display names
    RISK_DISPLAY = {
        RiskLevel.GENERAL_INFORMATION: "ℹ️  General Information",
        RiskLevel.NEEDS_PROFESSIONAL_CONSULTATION: "⚠️  Professional Consultation Recommended",
        RiskLevel.POTENTIALLY_URGENT: "🚨 Potentially Urgent"
    }

    def __init__(self):
        """Initialize CLI with Rich console."""
        self.console = Console()
        self.system: Optional[PetHealthSystem] = None

    def display_banner(self):
        """Display welcome banner."""
        banner = Text()
        banner.append("🐾 Pet Health Question Answering System 🐾\n", style="bold cyan")
        banner.append("Safe, Responsible Pet Health Information\n", style="dim")

        self.console.print(Panel(
            banner,
            box=box.DOUBLE,
            border_style="cyan"
        ))

    def display_response(self, response: PetHealthResponse, show_explanation: bool = False):
        """
        Display formatted response to user.

        Args:
            response: Complete pet health response
            show_explanation: If True, show detailed explanation
        """
        risk_level = response.risk_classification.risk_level
        risk_color = self.RISK_COLORS[risk_level]
        risk_display = self.RISK_DISPLAY[risk_level]

        # Display risk level
        self.console.print(f"\n[bold {risk_color}]{risk_display}[/bold {risk_color}]\n")

        # Display primary response
        self.console.print(Panel(
            response.primary_response,
            title="[bold]Response[/bold]",
            border_style=risk_color,
            box=box.ROUNDED
        ))

        # Display disclaimer
        self.console.print(Panel(
            f"[italic]{response.safety_disclaimer}[/italic]",
            title="[bold]Safety Disclaimer[/bold]",
            border_style="dim",
            box=box.ROUNDED
        ))

        # Display explanation if requested
        if show_explanation:
            self._display_explanation(response, risk_color)

    def _display_explanation(self, response: PetHealthResponse, risk_color: str):
        """
        Display explainability information.

        Args:
            response: Complete response
            risk_color: Color for risk level
        """
        explanation = response.risk_classification.explanation

        explanation_text = f"""
[bold]Risk Classification Explanation:[/bold]

[bold]Detected Keywords:[/bold]
{', '.join(explanation.detected_keywords) if explanation.detected_keywords else 'None'}

[bold]Severity Tier:[/bold]
{explanation.matched_severity}

[bold]Reasoning:[/bold]
{explanation.risk_reasoning}
"""

        if explanation.confidence_notes:
            explanation_text += f"\n[bold]Additional Notes:[/bold]\n{explanation.confidence_notes}"

        self.console.print(Panel(
            explanation_text.strip(),
            title="[bold]Decision Explanation[/bold]",
            border_style=risk_color,
            box=box.ROUNDED
        ))

    def run_interactive_mode(self, show_explanation: bool = False):
        """
        Run interactive query mode.

        Args:
            show_explanation: If True, show decision explanations
        """
        self.display_banner()
        self.console.print("[dim]Enter your pet health questions. Type 'exit' or 'quit' to end.[/dim]\n")

        # Initialize system
        try:
            self.system = PetHealthSystem()
            self.console.print("[green]✓[/green] System initialized successfully\n")
        except ValueError as e:
            self.console.print(f"[red]✗ Error:[/red] {str(e)}")
            self.console.print("[yellow]Please set your ANTHROPIC_API_KEY environment variable.[/yellow]")
            return

        while True:
            try:
                # Get user input
                self.console.print("[bold cyan]Your question:[/bold cyan] ", end="")
                query = input().strip()

                # Check for exit
                if query.lower() in ['exit', 'quit', 'q']:
                    self.console.print("\n[cyan]Thank you for using Pet Health QA System![/cyan]")
                    break

                # Skip empty queries
                if not query:
                    continue

                # Process query
                self.console.print("\n[dim]Processing...[/dim]")
                response = self.system.process_query(query)

                # Display response
                self.display_response(response, show_explanation)
                self.console.print()

            except KeyboardInterrupt:
                self.console.print("\n\n[cyan]Goodbye![/cyan]")
                break
            except Exception as e:
                self.console.print(f"\n[red]Error processing query:[/red] {str(e)}\n")

    def run_single_query(self, query: str, show_explanation: bool = False):
        """
        Process a single query and display result.

        Args:
            query: User query
            show_explanation: If True, show decision explanations
        """
        try:
            self.system = PetHealthSystem()
            response = self.system.process_query(query)
            self.display_response(response, show_explanation)
        except ValueError as e:
            self.console.print(f"[red]✗ Error:[/red] {str(e)}")
            self.console.print("[yellow]Please set your ANTHROPIC_API_KEY environment variable.[/yellow]")
            sys.exit(1)
        except Exception as e:
            self.console.print(f"[red]Error:[/red] {str(e)}")
            sys.exit(1)


def main():
    """Main entry point for CLI."""
    parser = argparse.ArgumentParser(
        description="Pet Health Question Answering System - Safe, responsible pet health information",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Interactive mode
  python -m src.cli

  # Single query
  python -m src.cli -q "Can dogs eat chocolate?"

  # Show explanation
  python -m src.cli -q "My dog is vomiting" --explain

  # Set log level
  python -m src.cli --log-level DEBUG
        """
    )

    parser.add_argument(
        "-q", "--query",
        type=str,
        help="Single query to process (if not provided, enters interactive mode)"
    )

    parser.add_argument(
        "--explain",
        action="store_true",
        help="Show detailed explanation of risk classification"
    )

    parser.add_argument(
        "--log-level",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        default="INFO",
        help="Logging level (default: INFO)"
    )

    parser.add_argument(
        "--structured-logs",
        action="store_true",
        help="Use structured JSON logging format"
    )

    args = parser.parse_args()

    # Setup logging
    setup_logging(
        log_level=args.log_level,
        structured=args.structured_logs
    )

    # Create CLI instance
    cli = PetHealthCLI()

    # Run in appropriate mode
    if args.query:
        cli.run_single_query(args.query, args.explain)
    else:
        cli.run_interactive_mode(args.explain)


if __name__ == "__main__":
    main()
