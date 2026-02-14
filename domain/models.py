from dataclasses import dataclass

@dataclass(frozen=True)
class Repository:
    node_id: str
    name: str
    owner: str
    stars: int