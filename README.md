# AssurQuote

AssurQuote est une application FastAPI qui simule un devis d’assurance auto. Le pipeline GitHub Actions vérifie le code et l’image Docker.

**[Voir la démo · 2 min 48 s](./AssurQuote_Demo_Final.mp4)** · [Échec sur une fausse clé](https://github.com/Ryan-dot-creator/Study_Case_Tendanz/actions/runs/53016492800) · [Succès après correction](https://github.com/Ryan-dot-creator/Study_Case_Tendanz/actions/runs/53017994170)

## Lancer l’application

Une fois Docker installé, lancez cette commande à la racine du dépôt.

```bash
docker build -t assurquote:local . && docker run --rm -p 127.0.0.1:8080:8000 assurquote:local
```

Ouvrez [/health](http://127.0.0.1:8080/health) pour vérifier que l’API renvoie `{"status":"healthy"}`. Pour tester un devis, utilisez `POST /quote` dans [Swagger UI](http://127.0.0.1:8080/docs).

## Lancer le pipeline

Le [workflow](./.github/workflows/ci.yml) se lance à chaque `git push` et à chaque pull request. Dans [Actions](https://github.com/Ryan-dot-creator/Study_Case_Tendanz/actions/workflows/ci.yml), ouvrez l’exécution pour consulter le résumé et télécharger les rapports JSON dans **Artifacts**.

```mermaid
flowchart TD
    P["Push ou pull request"] --> G["Gitleaks · code et historique Git"]
    P --> D["Construction de l’image Docker"]
    P --> H["Hadolint · Dockerfile"]
    H --> S["Semgrep · code source"]
    D --> T["Trivy · analyse de l’image"]
    T --> Y["Syft · SBOM CycloneDX"]
    Y --> R["Grype · analyse du SBOM"]
    R --> A["Sauvegarde des rapports"]
    A --> B["Trivy · contrôle bloquant"]
    G -->|Secret détecté| N["Alerte Slack"]
    B -->|Faille critique avec correctif| N
```

### Règles de blocage

- **Gitleaks** bloque le pipeline dès qu’il détecte un secret. Même supprimée du fichier, une clé peut rester accessible dans l’historique Git.
- **Trivy** bloque le pipeline si une faille critique a un correctif disponible. L’équipe peut alors la corriger avant la livraison.

Les résultats de Grype, Semgrep et Hadolint sont informatifs. Pour recevoir les alertes Slack, ajoutez l’URL du webhook au secret GitHub Actions `SLACK_WEBHOOK`.

## Contrôles et preuves d’audit

| Contrôle | [ISO 27001, annexe A](https://www.iso.org/standard/27001) | [DORA](https://eur-lex.europa.eu/eli/reg/2022/2554/oj/fra) | Preuve |
|---|---|---|---|
| Secrets dans Git (Gitleaks) | A.8.28 · Codage sécurisé | Art. 25 · Examen du code source | `gitleaks.json` |
| Vulnérabilités de l’image (Trivy) | A.8.8 · Gestion des vulnérabilités | Art. 25 · Analyse des vulnérabilités | `trivy.json` |
| Inventaire des composants (Syft) | A.5.9 · Inventaire des actifs | Art. 8 · Inventaire des actifs TIC | `sbom.json` |
| Vulnérabilités des composants (Grype) | A.8.8 · Gestion des vulnérabilités | Art. 25 · Analyse des vulnérabilités | `grype.json` |
| Analyse du code (Semgrep) | A.8.29 · Tests de sécurité | Art. 25 · Examen du code source | `semgrep.json` |
| Vérification du Dockerfile (Hadolint) | A.8.9 · Gestion des configurations | Art. 9 · Contrôle des changements | `hadolint.json` |

## Questions

### 1. Pourquoi bloquer uniquement les failles critiques avec correctif ?

Je donne la priorité aux failles les plus graves qu’on peut corriger tout de suite. Sans correctif, je garde la faille dans le rapport, je vérifie si l’application est exposée et je cherche une mesure temporaire, comme désactiver la fonction concernée.

### 2. À quoi servent Trivy, Syft et Grype ? En quoi se recoupent-ils ?

Syft génère le SBOM, qui liste les composants de l’image et leurs versions. Trivy et Grype recherchent des vulnérabilités connues. Trivy analyse directement l’image, tandis que Grype analyse le SBOM. Trivy peut aussi générer un SBOM, comme Syft.

### 3. Comment le SBOM aide-t-il en cas de faille comme Log4Shell ?

Je cherche `log4j-core` dans le SBOM, y compris parmi les dépendances indirectes. Je compare la version installée aux versions touchées et je relance Grype sur le SBOM avec une base à jour.

## Mon apprentissage

**Avant le test**, je connaissais les bases de Git, et j’avais vu Docker et GitLab CI en cours. J’avais aussi travaillé sur un projet DevSecOps avec des outils proches.

**Pendant le test**, j’ai écrit mon premier workflow GitHub Actions. J’ai appris à lancer les outils dans des conteneurs et à conserver leurs rapports.

**Mes difficultés**

- J’ai corrigé des erreurs d’indentation dans `ci.yml`. Maintenant, je vérifie le fichier avec `actionlint`.
- J’ai déplacé le blocage de Trivy après la sauvegarde des rapports pour garder les résultats de Syft et Grype même en cas d’échec.
- Sur la branche `demo-secret`, j’ai remplacé la fausse clé par une variable d’environnement. La clé restait dans l’historique Git. J’ai donc réécrit le commit avec `git commit --amend`, puis lancé `git push --force-with-lease`.

**J’aimerais approfondir** la signature des images avec Cosign et l’archivage des rapports sur S3.

## Utilisation de l’IA

J’ai utilisé l’IA pour :

- créer l’application FastAPI de base ;
- m’accompagner comme un mentor sur le pipeline : m’expliquer les outils, m’apprendre à chercher et à lire la documentation, corriger mes erreurs ;
- m’aider à rédiger ce README.
