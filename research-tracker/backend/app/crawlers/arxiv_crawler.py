"""
arXiv API Crawler
Fetches research papers from arXiv based on sensor-related keywords
"""
import arxiv
import time
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from sqlalchemy.orm import Session
from app.models.paper import Paper
from app.core.database import SessionLocal

class ArxivCrawler:
    """
    Crawler for fetching papers from arXiv API
    Focuses on sensor perception research (LiDAR, Radar, Camera, Fusion)
    """
    
    # Sensor-specific keywords
    SENSOR_KEYWORDS = {
        "LiDAR": ["lidar", "point cloud", "3d object detection", "range image", 
                  "pointnet", "sparse convolution", "voxel"],
        "Radar": ["radar", "mmwave", "fmcw", "4d radar", "range-doppler",
                  "radar point cloud", "radar object detection"],
        "Camera": ["monocular", "stereo", "bev", "bird's eye view", "bird eye view",
                   "perspective", "image-based", "camera"],
        "Fusion": ["sensor fusion", "multi-modal", "lidar-camera", "radar-camera",
                   "early fusion", "late fusion", "multi-sensor"]
    }
    
    # arXiv categories for sensor perception
    CATEGORIES = ["cs.CV", "cs.RO", "eess.IV", "eess.SP"]
    
    def __init__(self, rate_limit: int = 3):
        """
        Initialize crawler
        
        Args:
            rate_limit: Requests per second (arXiv limit is 3/sec)
        """
        self.rate_limit = rate_limit
        self.delay = 1.0 / rate_limit
    
    def build_query(self, sensor_types: Optional[List[str]] = None, 
                    days_back: int = 7) -> str:
        """
        Build arXiv search query
        
        Args:
            sensor_types: List of sensor types to search for (default: all)
            days_back: Number of days to look back
            
        Returns:
            Query string for arXiv API
        """
        if sensor_types is None:
            sensor_types = list(self.SENSOR_KEYWORDS.keys())
        
        # Collect all keywords for selected sensors
        keywords = []
        for sensor in sensor_types:
            if sensor in self.SENSOR_KEYWORDS:
                keywords.extend(self.SENSOR_KEYWORDS[sensor])
        
        # Build query: (keyword1 OR keyword2 OR ...) AND (cat:cs.CV OR cat:cs.RO ...)
        keyword_query = " OR ".join([f'all:"{kw}"' for kw in keywords[:10]])  # Limit to avoid too long query
        category_query = " OR ".join([f"cat:{cat}" for cat in self.CATEGORIES])
        
        query = f"({keyword_query}) AND ({category_query})"
        return query
    
    def detect_sensor_types(self, title: str, abstract: str) -> List[str]:
        """
        Detect which sensor types a paper is about
        
        Args:
            title: Paper title
            abstract: Paper abstract
            
        Returns:
            List of detected sensor types
        """
        text = (title + " " + abstract).lower()
        detected = []
        
        for sensor, keywords in self.SENSOR_KEYWORDS.items():
            if any(kw.lower() in text for kw in keywords):
                detected.append(sensor)
        
        return detected if detected else ["Other"]
    
    def fetch_papers(self, 
                     max_results: int = 100,
                     sensor_types: Optional[List[str]] = None,
                     days_back: int = 7) -> List[Dict]:
        """
        Fetch papers from arXiv
        
        Args:
            max_results: Maximum number of papers to fetch
            sensor_types: Sensor types to search for
            days_back: How many days back to search
            
        Returns:
            List of paper dictionaries
        """
        query = self.build_query(sensor_types, days_back)
        
        print(f"Searching arXiv with query: {query[:100]}...")
        print(f"Max results: {max_results}")
        
        # Create arXiv search
        search = arxiv.Search(
            query=query,
            max_results=max_results,
            sort_by=arxiv.SortCriterion.SubmittedDate,
            sort_order=arxiv.SortOrder.Descending
        )
        
        papers = []
        for result in search.results():
            # Rate limiting
            time.sleep(self.delay)
            
            # Detect sensor types
            sensor_types_detected = self.detect_sensor_types(
                result.title, 
                result.summary
            )
            
            # Extract categories (handle both old and new arxiv library versions)
            if hasattr(result.categories[0], 'term'):
                # Old version: categories are objects with .term attribute
                categories = [cat.term for cat in result.categories]
            else:
                # New version: categories are already strings
                categories = list(result.categories)
            
            paper = {
                "arxiv_id": result.entry_id.split("/")[-1],
                "title": result.title,
                "abstract": result.summary,
                "authors": [author.name for author in result.authors],
                "date_published": result.published,
                "date_updated": result.updated,
                "source": "arxiv",
                "categories": categories,
                "sensor_types": sensor_types_detected,
                "pdf_url": result.pdf_url,
                "citation_count": 0  # arXiv doesn't provide this
            }
            
            papers.append(paper)
            print(f"  Fetched: {result.title[:60]}... [{', '.join(sensor_types_detected)}]")
        
        print(f"\n✅ Fetched {len(papers)} papers from arXiv")
        return papers
    
    def save_to_database(self, papers: List[Dict], db: Optional[Session] = None) -> int:
        """
        Save papers to database
        
        Args:
            papers: List of paper dictionaries
            db: Database session (creates new if None)
            
        Returns:
            Number of papers saved
        """
        if db is None:
            db = SessionLocal()
            close_db = True
        else:
            close_db = False
        
        saved_count = 0
        
        try:
            for paper_data in papers:
                # Check if paper already exists
                existing = db.query(Paper).filter(
                    Paper.arxiv_id == paper_data["arxiv_id"]
                ).first()
                
                if existing:
                    print(f"  Skipping (already exists): {paper_data['title'][:60]}...")
                    continue
                
                # Create new paper
                paper = Paper(**paper_data)
                db.add(paper)
                saved_count += 1
            
            db.commit()
            print(f"\n✅ Saved {saved_count} new papers to database")
            
        except Exception as e:
            db.rollback()
            print(f"❌ Error saving papers: {e}")
            raise
        finally:
            if close_db:
                db.close()
        
        return saved_count
    
    def crawl_and_save(self, 
                       max_results: int = 100,
                       sensor_types: Optional[List[str]] = None,
                       days_back: int = 7) -> int:
        """
        Fetch papers from arXiv and save to database
        
        Args:
            max_results: Maximum papers to fetch
            sensor_types: Sensor types to search for
            days_back: Days to look back
            
        Returns:
            Number of papers saved
        """
        print("=" * 60)
        print("arXiv Crawler - Starting")
        print("=" * 60)
        
        # Fetch papers
        papers = self.fetch_papers(max_results, sensor_types, days_back)
        
        # Save to database
        saved = self.save_to_database(papers)
        
        print("=" * 60)
        print(f"Crawl complete: {saved} new papers added")
        print("=" * 60)
        
        return saved


# Example usage
if __name__ == "__main__":
    crawler = ArxivCrawler()
    
    # Test: Fetch 20 papers about LiDAR and Radar from last 30 days
    crawler.crawl_and_save(
        max_results=20,
        sensor_types=["LiDAR", "Radar"],
        days_back=30
    )
