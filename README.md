# CodeVault

![Licence MIT](https://img.shields.io/badge/Licence-MIT-green.svg)
![Version](https://img.shields.io/badge/version-1.0.0-blue.svg)
![Python](https://img.shields.io/badge/Python-3.12-blue.svg)
![macOS](https://img.shields.io/badge/macOS-Apple%20Silicon-black.svg)

**Votre bibliothèque personnelle de code source.**

CodeVault est une application de bureau permettant aux développeurs de centraliser, organiser, retrouver et conserver leurs morceaux de code dans un environnement local, moderne et personnalisable.

Développée en Python avec PySide6, l'application fonctionne sans connexion Internet et ne nécessite aucun serveur distant.

## Fonctionnalités

### Gestion du code

- Création, modification et suppression de morceaux de code.
- Organisation par catégories et sous-catégories.
- Recherche dans les titres, descriptions, codes et mots-clés.
- Gestion des favoris.
- Copie rapide du code dans le presse-papiers.
- Export des fichiers sources.

### Éditeur de code

- Coloration syntaxique multilangage.
- Numérotation automatique des lignes.
- Indentation automatique.
- Taille de police personnalisable.
- Plusieurs thèmes de coloration syntaxique.
- Protection des modifications non enregistrées.

### Historique des versions

- Enregistrement automatique des versions.
- Consultation des anciennes versions.
- Comparaison du code entre une ancienne version et la version actuelle.
- Restauration d'une version antérieure sans suppression de l'historique.

### Gestion des données

- Base de données SQLite locale.
- Importation et exportation au format JSON.
- Sauvegardes automatiques et manuelles.
- Restauration des sauvegardes.
- Configuration du nombre de sauvegardes à conserver.

### Personnalisation

- Thèmes clair et sombre.
- Adaptation au thème du système.
- Préférences utilisateur.
- Mémorisation de la configuration de la fenêtre.

## Langages pris en charge

Python, JavaScript, HTML, CSS, SQL, JSON, Bash, PHP, Java, C, C++, YAML, XML, Markdown et texte brut.

## Technologies utilisées

| Technologie | Utilisation |
|---|---|
| Python | Langage principal |
| PySide6 / Qt | Interface graphique |
| SQLAlchemy | Gestion de la base de données |
| SQLite | Stockage local |
| Pygments | Coloration syntaxique |
| PyInstaller | Création des applications autonomes |

## Installation depuis le code source

### Prérequis

- Python 3.12 recommandé.
- Git.
- macOS, Windows ou Linux.

### Cloner le dépôt

```bash
git clone https://github.com/II-Luc-II/CodeVault.git
cd CodeVault
```

### Créer un environnement virtuel

```bash
python -m venv .venv
```

Sous macOS et Linux :

```bash
source .venv/bin/activate
```

Sous Windows :

```powershell
.venv\Scripts\activate
```

### Installer les dépendances

```bash
pip install -r requirements.txt
```

### Démarrer l'application

```bash
python main.py
```

La base de données est automatiquement créée lors du premier démarrage.

## Compilation pour macOS

Installer PyInstaller si nécessaire :

```bash
pip install pyinstaller
```

Générer l'application :

```bash
python -m PyInstaller \
  --name CodeVault \
  --windowed \
  --onedir \
  --clean \
  --noconfirm \
  --add-data "assets:assets" \
  --collect-all pygments \
  --osx-bundle-identifier "com.bds.codevault" \
  main.py
```

L'application est disponible dans :

```text
dist/CodeVault.app
```

Elle peut ensuite être déplacée dans le dossier Applications de macOS.

## Architecture du projet

```text
CodeVault/
├── main.py
├── requirements.txt
├── README.md
├── .gitignore
├── assets/
├── database/
│   ├── connection.py
│   ├── models.py
│   └── migrations.py
├── services/
│   ├── category_service.py
│   ├── snippet_service.py
│   ├── history_service.py
│   ├── export_service.py
│   ├── backup_service.py
│   ├── settings_service.py
│   └── theme_service.py
├── views/
│   ├── main_window.py
│   ├── preferences_dialog.py
│   └── history_dialog.py
└── widgets/
    ├── code_editor.py
    └── syntax_highlighter.py
```

## Stockage et confidentialité

CodeVault fonctionne entièrement en local.

Les morceaux de code, les catégories et l'historique sont conservés dans une base de données SQLite située dans le dossier de données applicatives de l'utilisateur.

Sous macOS :

```text
~/Library/Application Support/CodeVault/
```

Aucun compte utilisateur ni serveur distant n'est nécessaire.

## Compatibilité

| Plateforme | Statut |
|---|---|
| macOS Apple Silicon | Version compilée et testée |
| macOS Intel | À tester |
| Windows | À tester |
| Linux | À tester |

## Version

**Version 1.0.0**

Première version de CodeVault.

## Contributions

Les suggestions, signalements de bugs et propositions d'amélioration sont les bienvenus via les Issues et Pull Requests de GitHub.

## Auteur

Développé par Luc Bélier.

GitHub : https://github.com/II-Luc-II

## Licence

CodeVault est un logiciel libre et open source distribué
sous licence MIT.

Vous êtes libre d'utiliser, de modifier et de redistribuer
ce logiciel, y compris à des fins commerciales, sous
réserve de respecter les conditions de la licence.

Pour plus d'informations, consultez le fichier
[LICENSE](LICENSE).

Copyright © 2026 Luc Bélier.
