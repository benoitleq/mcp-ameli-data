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

## Datasets disponibles (32)

Liste complète des jeux de données accessibles sur data.ameli.fr, organisée par thème.
L'identifiant (`dataset_id`) est à utiliser dans les outils `get_dataset_info`, `get_records` et `aggregate_records`.

### Accès aux soins (16 datasets)

| dataset_id | Description | Enregistrements |
|---|---|---|
| `couverture-sas` | Couverture territoriale par le service d'accès aux soins — PAR ANNÉE | 480 |
| `couverture-sas-infra-annuelle` | Couverture territoriale par le service d'accès aux soins — ANNÉE EN COURS | 120 |
| `contrats-aide-assistantsmed-annuelle` | Dispositif d'aide à l'emploi d'un assistant médical — PAR ANNÉE | 720 |
| `contrats-aide-assistantsmed-infra-annuelle` | Dispositif d'aide à l'emploi d'un assistant médical — ANNÉE EN COURS | 120 |
| `file-active-medgen-annuelle` | File active moyenne par spécialité et territoire — PAR ANNÉE | 29 760 |
| `file-active-medgen-infra-annuelle` | File active moyenne par spécialité et territoire — ANNÉE EN COURS | 3 360 |
| `medecins-optam-annuelle` | Adhésion à l'Optam/Optam-ACO par spécialité et territoire — PAR ANNÉE | 26 880 |
| `medecins-optam-infra-annuelle` | Adhésion à l'Optam/Optam-ACO par spécialité et territoire — ANNÉE EN COURS | 3 360 |
| `medgen-zones-sous-dotees-annuelle` | Installations de médecins généralistes dans les zones sous-dotées — PAR ANNÉE | 600 |
| `medgen-zones-sous-dotees-infra-annuelle` | Installations de médecins généralistes dans les zones sous-dotées — ANNÉE EN COURS | 120 |
| `patientele-medecintraitant-generalistes-annuelle` | Patientèle "médecin traitant" moyenne des médecins généralistes — PAR ANNÉE | 1 080 |
| `patientele-medecintraitant-generalistes-infra-annuelle` | Patientèle "médecin traitant" moyenne des médecins généralistes — ANNÉE EN COURS | 120 |
| `patients-longueduree-annuelle` | Part de patients en ALD sans médecin traitant — PAR ANNÉE | 847 |
| `patients-longueduree-infra-annuelle` | Part de patients en ALD sans médecin traitant — ANNÉE EN COURS | 121 |
| `primo-installes-medgen-annuelle` | Primo-installations en médecine générale — PAR ANNÉE | 1 560 |
| `primo-installes-medgen-infra-annuelle` | Primo-installations en médecine générale — ANNÉE EN COURS | 120 |

### Professionnels de santé libéraux (8 datasets)

| dataset_id | Description | Enregistrements |
|---|---|---|
| `demographie-effectifs-et-les-densites` | Effectif et densité par tranche d'âge, sexe et territoire | 3 456 960 |
| `demographie-exercices-liberaux` | Effectif par type d'exercice libéral et par territoire | 132 960 |
| `demographie-secteurs-conventionnels` | Effectif par secteur conventionnel et par territoire | 177 720 |
| `demographie-ages-moyens-part-des-femmes-part-des-plus-de-60-ans` | Âges moyens, part hommes/femmes par territoire | 554 |
| `honoraires` | Montants des honoraires par territoire | 66 480 |
| `honoraires-detailles` | Montants des honoraires par catégorie et par territoire | 1 267 200 |
| `patientele` | Patientèle par territoire | 40 560 |
| `prescriptions` | Montants des prescriptions par poste et par territoire | 420 120 |

### Pathologies (3 datasets)

| dataset_id | Description | Enregistrements |
|---|---|---|
| `comorbidites` | Comorbidités associées à chaque pathologie | 40 221 |
| `depenses` | Dépenses remboursées affectées à chaque pathologie | 22 320 |
| `effectifs` | Effectif de patients par pathologie, sexe, classe d'âge et territoire | 5 216 400 |

### Référentiels (5 datasets)

| dataset_id | Description | Enregistrements |
|---|---|---|
| `referentiel-departements` | Référentiel des départements | 110 |
| `referentiel-regions` | Référentiel des régions | 27 |
| `referentiel-pathologies` | Référentiel des pathologies | 78 |
| `referentiel-professions` | Référentiel des professions de santé libérales | 38 |
| `georef-svg0` | Formes géographiques des départements et régions en SVG | 123 |

---

## Licence

MIT — données source sous licence ouverte Etalab (data.ameli.fr).
