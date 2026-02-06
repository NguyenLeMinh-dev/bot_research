"""
Test script for arXiv crawler
Fetches a small number of papers and saves to database
"""
import sys
from pathlib import Path

# Add backend to path
backend_dir = Path(__file__).parent.parent / "backend"
sys.path.insert(0, str(backend_dir))

from app.crawlers.arxiv_crawler import ArxivCrawler

def main():
    print("=" * 70)
    print("Testing arXiv Crawler")
    print("=" * 70)
    print()
    
    # Create crawler
    crawler = ArxivCrawler()
    
    # Test 1: Fetch 10 LiDAR papers from last 30 days
    print("Test 1: Fetching 10 LiDAR papers...")
    print("-" * 70)
    saved = crawler.crawl_and_save(
        max_results=10,
        sensor_types=["LiDAR"],
        days_back=30
    )
    print(f"\n✅ Test 1 complete: {saved} papers saved\n")
    
    # Test 2: Fetch 10 Radar papers
    print("Test 2: Fetching 10 Radar papers...")
    print("-" * 70)
    saved = crawler.crawl_and_save(
        max_results=10,
        sensor_types=["Radar"],
        days_back=30
    )
    print(f"\n✅ Test 2 complete: {saved} papers saved\n")
    
    print("=" * 70)
    print("All tests complete!")
    print("=" * 70)
    print()
    print("Next steps:")
    print("1. Check database: docker exec -it research_tracker_db psql -U user -d research_tracker")
    print("2. Query papers: SELECT title, sensor_types FROM papers LIMIT 5;")
    print("3. Visit API: http://localhost:8000/api/papers")

if __name__ == "__main__":
    main()
