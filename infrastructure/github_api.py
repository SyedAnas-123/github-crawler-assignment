import requests
import time
from datetime import datetime
from domain.models import Repository

class GitHubClient:
    def __init__(self, token: str):
        self.headers = {"Authorization": f"Bearer {token}"}
        self.url = "https://api.github.com/graphql"

    def fetch_repositories(self, query_string: str, cursor: str = None) -> tuple[list[Repository], str, bool]:
        query = """
        query($cursor: String, $queryString: String!) {
          search(query: $queryString, type: REPOSITORY, first: 100, after: $cursor) {
            pageInfo { endCursor, hasNextPage }
            edges { node { ... on Repository { id, name, owner { login }, stargazerCount } } }
          }
          rateLimit { remaining, resetAt }
        }
        """
        variables = {"queryString": query_string, "cursor": cursor}
        
        response = requests.post(self.url, json={'query': query, 'variables': variables}, headers=self.headers)
        data = response.json()

        # Handle Rate Limiting
        rate_limit = data['data']['rateLimit']
        if rate_limit['remaining'] == 0:
            reset_time = datetime.fromisoformat(rate_limit['resetAt'].replace("Z", "+00:00"))
            sleep_duration = (reset_time - datetime.now(reset_time.tzinfo)).total_seconds()
            print(f"Rate limit hit. Sleeping for {sleep_duration} seconds...")
            time.sleep(max(sleep_duration, 5)) # Sleep until reset
            return self.fetch_repositories(query_string, cursor) # Retry

        # Anti-Corruption Layer: Translate messy JSON into clean Domain models
        repos = []
        for edge in data['data']['search']['edges']:
            node = edge['node']
            if node: # Sometimes nodes can be null in GH GraphQL
                repos.append(Repository(
                    node_id=node['id'],
                    name=node['name'],
                    owner=node['owner']['login'],
                    stars=node['stargazerCount']
                ))

        page_info = data['data']['search']['pageInfo']
        return repos, page_info.get('endCursor'), page_info.get('hasNextPage', False)