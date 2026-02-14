import os
import sys
from infrastructure.github_api import GitHubClient
from infrastructure.db import DatabaseConfig
from application.crawler_service import CrawlerService

def main():
    # 1. Grab secrets from the environment (passed by GitHub Actions)
    github_token = os.environ.get("GITHUB_TOKEN")
    db_url = os.environ.get("DATABASE_URL")

    if not github_token or not db_url:
        print("ERROR: GITHUB_TOKEN and DATABASE_URL must be set in the environment.")
        sys.exit(1)

    # 2. Initialize Infrastructure
    github_client = GitHubClient(token=github_token)
    db_config = DatabaseConfig(dsn=db_url)

    # 3. Initialize Application Service
    crawler = CrawlerService(github_client=github_client, db_config=db_config)

    # 4. Execute
    crawler.run()

if __name__ == "__main__":
    main()