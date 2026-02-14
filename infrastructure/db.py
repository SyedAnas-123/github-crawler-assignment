import psycopg2
import psycopg2.extras
from domain.models import Repository

class DatabaseConfig:
    def __init__(self, dsn: str):
        self.conn = psycopg2.connect(dsn)

    def upsert_repositories(self, repos: list[Repository]):
        with self.conn.cursor() as cur:
            psycopg2.extras.execute_batch(
                cur,
                """
                INSERT INTO repositories (github_node_id, name, owner, stargazer_count, last_updated_at)
                VALUES (%s, %s, %s, %s, CURRENT_TIMESTAMP)
                ON CONFLICT (github_node_id) DO UPDATE SET 
                    stargazer_count = EXCLUDED.stargazer_count,
                    last_updated_at = CURRENT_TIMESTAMP;
                """,
                [(r.node_id, r.name, r.owner, r.stars) for r in repos]
            )
        self.conn.commit()