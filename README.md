# mcp-ameli-data

Serveur **MCP (Model Context Protocol)** pour interroger le portail open data de l'Assurance Maladie française : [data.ameli.fr](https://data.ameli.fr).

Permet à Claude (Desktop, Claude Code, etc.) d'explorer et d'analyser directement les données de santé publiques françaises — effectifs de professionnels de santé, remboursements, médicaments, pathologies, etc.

---

## Outils disponibles

| Outil | Description |
|---|---|
| `list_datasets` | Liste les datasets disponibles, avec recherche et filtre par thème |
| `search_datasets` | Recherche un dataset par mot-clé |
| `list_themes` | Liste les thèmes disponibles avec le nombre de datasets |
| `get_dataset_info` | Métadonnées complètes d'un dataset (champs, licence, éditeur) |
| `get_records` | Récupère des enregistrements avec filtres ODSQL optionnels |
| `aggregate_records` | Agrégations (somme, compte, moyenne) avec regroupement |

---

## Installation

### Prérequis

- Python 3.11+
- [uv](https://docs.astral.sh/uv/) (recommandé) ou pip

### Avec uv (recommandé)

```bash
git clone https://github.com/benoitleq/mcp-ameli-data.git
cd mcp-ameli-data
uv sync
```

### Avec pip

```bash
git clone https://github.com/benoitleq/mcp-ameli-data.git
cd mcp-ameli-data
pip install mcp[cli] httpx
```

---

## Configurer Claude Desktop

Ajoute ce bloc dans ton fichier de configuration Claude Desktop
(`~/AppData/Roaming/Claude/claude_desktop_config.json` sur Windows) :

```json
{
  "mcpServers": {
    "ameli-data": {
      "command": "uv",
      "args": [
        "--directory",
        "C:/chemin/vers/mcp-ameli-data",
        "run",
        "server.py"
      ]
    }
  }
}
```

Ou avec Python directement :

```json
{
  "mcpServers": {
    "ameli-data": {
      "command": "python",
      "args": ["C:/chemin/vers/mcp-ameli-data/server.py"]
    }
  }
}
```

---

## Configurer Claude Code (CLI)

```bash
claude mcp add ameli-data -- python /chemin/vers/mcp-ameli-data/server.py
```

Ou avec uv :

```bash
claude mcp add ameli-data -- uv --directory /chemin/vers/mcp-ameli-data run server.py
```

---

## Exemples d'utilisation

Une fois connecté dans Claude, tu peux poser des questions comme :

- *"Quels datasets sont disponibles sur les médecins ?"*
- *"Montre-moi les effectifs de médecins généralistes par département en 2022"*
- *"Quels sont les médicaments les plus remboursés ?"*
- *"Liste les thèmes disponibles sur data.ameli.fr"*

### Syntaxe ODSQL (filtres)

L'outil `get_records` accepte des filtres en syntaxe [ODSQL](https://help.opendatasoft.com/apis/ods-query-language/v2/) :

```
where="annee=2022"
where="departement='75' AND annee>=2020"
where="libelle_profession like 'Médecin%'"
```

---

## Données disponibles

Le portail data.ameli.fr publie des données sur :
- Effectifs et démographie des professionnels de santé
- Remboursements de soins (actes, médicaments, dispositifs médicaux)
- Pathologies chroniques et prévalences
- Consommation médicamenteuse
- Données hospitalières (PMSI)
- Arrêts de travail et indemnités journalières

---

## Licence

MIT — données source sous licence ouverte Etalab (data.ameli.fr).
