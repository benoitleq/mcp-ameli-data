"""MCP server for querying data.ameli.fr (OpenDataSoft platform)."""

import json
from typing import Any
import httpx
from mcp.server.fastmcp import FastMCP

BASE_URL = "https://data.ameli.fr/api/v2"
DEFAULT_LIMIT = 20
MAX_LIMIT = 100

mcp = FastMCP("ameli-data")

client = httpx.Client(
    base_url=BASE_URL,
    headers={"Accept": "application/json"},
    timeout=30,
)


def _get(path: str, params: dict[str, Any] | None = None) -> dict:
    response = client.get(path, params={k: v for k, v in (params or {}).items() if v is not None})
    response.raise_for_status()
    return response.json()


@mcp.tool()
def list_datasets(
    search: str | None = None,
    theme: str | None = None,
    sort: str = "-modified",
    limit: int = DEFAULT_LIMIT,
    offset: int = 0,
) -> str:
    """
    Liste les jeux de données disponibles sur data.ameli.fr.

    Args:
        search: Recherche textuelle dans les métadonnées des datasets.
        theme: Filtrer par thème (ex: "Démographie", "Médicaments").
        sort: Tri — ex: "modified" (ancien), "-modified" (récent), "title".
        limit: Nombre de résultats (max 100, défaut 20).
        offset: Décalage pour la pagination.
    """
    limit = min(limit, MAX_LIMIT)
    params = {
        "search": search,
        "refine": f"theme:{theme}" if theme else None,
        "sort_by": sort,
        "limit": limit,
        "offset": offset,
        "timezone": "Europe/Paris",
    }
    data = _get("/catalog/datasets", params)
    total = data.get("total_count", 0)
    datasets = data.get("datasets", [])
    results = []
    for ds in datasets:
        meta = ds.get("dataset", {}).get("metas", {}).get("default", {})
        results.append({
            "id": ds.get("dataset", {}).get("dataset_id"),
            "title": meta.get("title"),
            "description": (meta.get("description") or "")[:200],
            "modified": meta.get("modified"),
            "records_count": meta.get("records_count"),
            "themes": meta.get("theme", []),
        })
    return json.dumps({"total": total, "returned": len(results), "datasets": results}, ensure_ascii=False, indent=2)


@mcp.tool()
def get_dataset_info(dataset_id: str) -> str:
    """
    Retourne les métadonnées complètes d'un dataset (champs, description, licence, etc.).

    Args:
        dataset_id: Identifiant du dataset (ex: "effectifs-de-professionnels-de-sante").
    """
    data = _get(f"/catalog/datasets/{dataset_id}")
    ds = data.get("dataset", {})
    metas = ds.get("metas", {}).get("default", {})
    fields = [
        {
            "name": f.get("name"),
            "label": f.get("label"),
            "type": f.get("type"),
            "description": f.get("description"),
        }
        for f in ds.get("fields", [])
    ]
    return json.dumps(
        {
            "id": ds.get("dataset_id"),
            "title": metas.get("title"),
            "description": metas.get("description"),
            "records_count": metas.get("records_count"),
            "modified": metas.get("modified"),
            "publisher": metas.get("publisher"),
            "license": metas.get("license"),
            "themes": metas.get("theme", []),
            "keywords": metas.get("keyword", []),
            "fields": fields,
        },
        ensure_ascii=False,
        indent=2,
    )


@mcp.tool()
def get_records(
    dataset_id: str,
    where: str | None = None,
    select: str | None = None,
    order_by: str | None = None,
    limit: int = DEFAULT_LIMIT,
    offset: int = 0,
) -> str:
    """
    Récupère les enregistrements d'un dataset avec filtres optionnels (syntaxe ODSQL).

    Args:
        dataset_id: Identifiant du dataset.
        where: Filtre ODSQL (ex: "departement='75'" ou "annee=2023").
        select: Champs à retourner, séparés par virgule (ex: "annee,libelle_profession").
        order_by: Tri sur un champ (ex: "annee DESC").
        limit: Nombre de résultats (max 100, défaut 20).
        offset: Décalage pour la pagination.

    Exemples ODSQL:
        - `where="annee=2022 AND departement='75'"`
        - `where="libelle_profession like 'Médecin%'"`
        - `select="annee, sum(effectif) as total" order_by="annee DESC"`
    """
    limit = min(limit, MAX_LIMIT)
    params = {
        "where": where,
        "select": select,
        "order_by": order_by,
        "limit": limit,
        "offset": offset,
        "timezone": "Europe/Paris",
    }
    data = _get(f"/catalog/datasets/{dataset_id}/records", params)
    total = data.get("total_count", 0)
    records = [r.get("record", {}).get("fields", {}) for r in data.get("records", [])]
    return json.dumps(
        {"total": total, "returned": len(records), "records": records},
        ensure_ascii=False,
        indent=2,
    )


@mcp.tool()
def search_datasets(keyword: str, limit: int = 10) -> str:
    """
    Recherche des datasets par mot-clé dans le titre et la description.

    Args:
        keyword: Mot-clé à rechercher (ex: "médecin", "médicaments", "diabète").
        limit: Nombre de résultats (max 100, défaut 10).
    """
    return list_datasets(search=keyword, limit=limit)


@mcp.tool()
def list_themes() -> str:
    """
    Liste les thèmes disponibles sur data.ameli.fr avec le nombre de datasets par thème.
    """
    params = {
        "facet": "theme",
        "limit": 0,
    }
    data = _get("/catalog/datasets", params)
    facets = data.get("facets", [])
    themes = []
    for facet in facets:
        if facet.get("name") == "theme":
            themes = [
                {"theme": item.get("name"), "count": item.get("count")}
                for item in facet.get("facets", [])
            ]
    return json.dumps(themes, ensure_ascii=False, indent=2)


@mcp.tool()
def aggregate_records(
    dataset_id: str,
    select: str,
    where: str | None = None,
    group_by: str | None = None,
    order_by: str | None = None,
    limit: int = DEFAULT_LIMIT,
) -> str:
    """
    Effectue des agrégations (somme, moyenne, compte, etc.) sur les données d'un dataset.

    Args:
        dataset_id: Identifiant du dataset.
        select: Expression ODSQL avec agrégation (ex: "annee, sum(effectif) as total").
        where: Filtre optionnel ODSQL.
        group_by: Champs de regroupement (ex: "annee, departement").
        order_by: Tri (ex: "total DESC").
        limit: Nombre de résultats (max 100).

    Exemples:
        - Effectifs par année : select="annee, sum(effectif) as total" group_by="annee"
        - Top 10 spécialités : select="libelle_profession, count(*) as nb" group_by="libelle_profession" order_by="nb DESC" limit=10
    """
    limit = min(limit, MAX_LIMIT)
    params = {
        "select": select,
        "where": where,
        "group_by": group_by,
        "order_by": order_by,
        "limit": limit,
        "timezone": "Europe/Paris",
    }
    data = _get(f"/catalog/datasets/{dataset_id}/records", params)
    total = data.get("total_count", 0)
    records = [r.get("record", {}).get("fields", {}) for r in data.get("records", [])]
    return json.dumps(
        {"total": total, "returned": len(records), "records": records},
        ensure_ascii=False,
        indent=2,
    )


if __name__ == "__main__":
    mcp.run()
