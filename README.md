# GitHub Crawler Assignment

## Overview
This project is a GitHub Crawler built with Python that fetches 100,000 repositories using the GitHub GraphQL API and stores them in a Postgres database. It respects rate limits, handles pagination chunking, and is designed with clean architecture principles to separate the external API layer from the domain logic.

## 1. Scaling to 500 Million Repositories
If this were run to collect data on 500 million repositories instead of 100,000, a single sequential script would be completely insufficient. 
* **Distributed Architecture:** We would need to architect this like a distributed batch job running on a Kubernetes cluster, perhaps orchestrated by a workflow manager like Prefect. Multiple worker nodes would process different date chunks concurrently.

* **Database Scaling:** We would need to partition the Postgres database (e.g., by creation date range) to maintain query and insertion performance. Bulk `COPY` operations would replace row-by-row `UPSERT` commands.
* **API Bottleneck:** GitHub's API rate limits (5,000 points/hour) would be the primary bottleneck. We would need to distribute the load across multiple authenticated GitHub Apps or Enterprise accounts, implementing robust backoff and token rotation strategies.

## 2. Schema Evolution for Metadata
If we want to gather more metadata (issues, PRs, comments) in the future, the schema must evolve into a fully normalized relational model.
* **Relational Tables:** We would create separate tables for `pull_requests`, `issues`, and `comments`. These would be linked back to the main `repositories` table using the `github_node_id` as a Foreign Key.

* **Efficient Updates:** Just like ensuring strict data isolation and separation of concerns in a vectorization service, managing these database updates efficiently requires filtering at the API level. We would modify our GraphQL query to only fetch entities where `updatedAt` is greater than our `last_updated_at` timestamp. This ensures we only perform database updates for the minimal subset of rows that actually changed, rather than rewriting the entire dataset daily.