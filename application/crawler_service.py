import time
from datetime import datetime, timedelta
from infrastructure.github_api import GitHubClient
from infrastructure.db import DatabaseConfig

class CrawlerService:
    def __init__(self, github_client: GitHubClient, db_config: DatabaseConfig):
        self.github_client = github_client
        self.db = db_config
        self.target_repos = 100000

    def run(self):
        total_collected = 0
        # Start crawling from an arbitrary date in the past
        current_date = datetime(2020, 1, 1) 

        print("Starting the GitHub Crawler...")

        while total_collected < self.target_repos:
            # Format dates for GitHub search (e.g., 2020-01-01..2020-01-02)
            next_date = current_date + timedelta(days=1)
            date_query = f"created:{current_date.strftime('%Y-%m-%d')}..{next_date.strftime('%Y-%m-%d')}"
            
            # We also filter for stars > 0 to get meaningful data
            base_query = f"stars:>0 {date_query}"
            
            cursor = None
            has_next_page = True

            while has_next_page and total_collected < self.target_repos:
                print(f"Fetching: {base_query} | Cursor: {cursor}")
                
                repos, cursor, has_next_page = self.github_client.fetch_repositories(
                    query_string=base_query, 
                    cursor=cursor
                )

                if not repos:
                    break

                # Save to database via our infrastructure layer
                self.db.upsert_repositories(repos)
                
                total_collected += len(repos)
                print(f"Saved {len(repos)} repos. Total progress: {total_collected}/{self.target_repos}")

                # Small delay to be polite to the API
                time.sleep(1)

            # Move to the next day block
            current_date = next_date

        print("Crawl complete!")