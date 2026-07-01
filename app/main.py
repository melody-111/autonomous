import asyncio
import typer
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn
from datetime import datetime

from utils.logger import get_logger
from scraper.search import BusinessSearcher
from scraper.business import BusinessListingParser
from scraper.parser import HTMLParser
from website.checker import WebsiteChecker
from website.social import SocialMediaExtractor
from website.email import EmailExtractor
from analyzer.gap import GapAnalyzer
from analyzer.validator import DataValidator
from exporter.excel import ExcelExporter

# Typer app
app = typer.Typer(help="AI Business Lead Finder CLI")
console = Console()
logger = get_logger(__name__)

async def run_pipeline(city: str, category: str, count: int, headless: bool = True):
    console.print(f"[bold green]Starting AI Business Lead Finder[/bold green]")
    console.print(f"City: [bold]{city}[/bold] | Category: [bold]{category}[/bold] | Target Count: [bold]{count}[/bold]\n")
    
    # 1. Search Phase
    searcher = BusinessSearcher(headless=headless)
    
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console
    ) as search_progress:
        search_progress.add_task(description="Searching for business listings...", total=None)
        raw_leads = searcher.search(city, category, max_count=count * 2) # Search for more to account for duplicates
        
    if not raw_leads:
        console.print("[bold red]No leads found during search phase. Exiting.[/bold red]")
        return
        
    # 2. Validation / Deduplication Phase
    unique_leads = DataValidator.remove_duplicates(raw_leads)
    leads_to_process = unique_leads[:count]
    console.print(f"[green]Found {len(leads_to_process)} unique businesses to analyze.[/green]\n")
    
    # 3. Processing Phase
    processed_leads = []
    
    with Progress(
        "[progress.description]{task.description}",
        BarColumn(),
        TaskProgressColumn(),
        console=console
    ) as progress:
        task = progress.add_task("[cyan]Analyzing Businesses...", total=len(leads_to_process))
        
        for lead in leads_to_process:
            progress.update(task, description=f"[cyan]Analyzing: {lead.name[:20]}...")
            
            # Step A: If we have a website, analyze it deeply
            if lead.website:
                # Check status
                lead.website_status = WebsiteChecker.check_status(lead.website)
                
                # Fetch HTML if accessible
                if lead.website_status == "200":
                    html = HTMLParser.fetch_html(lead.website)
                    if html:
                        # Extract basic details if missing (Phone, Address, etc.)
                        lead = BusinessListingParser.extract_details_from_html(html, lead)
                        
                        # Extract Social & Email
                        lead = SocialMediaExtractor.extract(html, lead)
                        lead = EmailExtractor.extract(html, lead)
                        
            # Step B: Generate Gaps
            lead = GapAnalyzer.analyze(lead)
            processed_leads.append(lead)
            progress.advance(task)
            
    # 4. Export Phase
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"leads_{city.lower()}_{category.lower().replace(' ', '_')}_{timestamp}.xlsx"
    
    filepath = ExcelExporter.export(processed_leads, filename=filename)
    
    if filepath:
        console.print(f"\n[bold green]Success![/bold green] Exported {len(processed_leads)} leads to [bold]{filepath}[/bold]")
    else:
        console.print("\n[bold red]Failed to export leads.[/bold red]")


@app.command()
def find(
    city: str = typer.Argument(..., help="The city to search in (e.g., 'Lucknow')"),
    category: str = typer.Argument(..., help="The business category (e.g., 'Dental Clinic')"),
    count: int = typer.Option(25, "--count", "-c", help="Number of leads to extract"),
    headed: bool = typer.Option(False, "--headed", help="Run browser in headed mode (visible)")
):
    """
    Search and extract business leads.
    """
    try:
        asyncio.run(run_pipeline(city, category, count, headless=not headed))
    except KeyboardInterrupt:
        console.print("\n[bold red]Process interrupted by user.[/bold red]")
    except Exception as e:
        logger.exception(f"Unhandled error in main execution: {e}")
        console.print(f"\n[bold red]An unexpected error occurred: {e}[/bold red]")

if __name__ == "__main__":
    app()
