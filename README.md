# Sudoku Arena

## Lancer l'application

Dans un premier terminal, démarre l'API Flask :

```bash
source .venv/bin/activate
python -m backend.app
```

Dans un second terminal, démarre le front React :

```bash
npm run dev
```

Vite relaie `/api` vers Flask sur `127.0.0.1:5000`. L'API génère les grilles
avec le code de `main.py` et diffuse les événements de résolution en JSON
ligne par ligne (`application/x-ndjson`). Le front met à jour la grille à chaque
événement. Le compteur de temps mesure le calcul et exclut les pauses d'animation.

Trois solveurs sont proposés : brute force dans `main.py`, génétique dans
`test_genetic_sudoku.py` et MRV dans `mdr_algo.py`. Flask appelle ces fichiers
et transmet leurs états au front ; il ne contient pas une seconde version des
algorithmes. En solo, choisis un solveur ; en duel, choisis les deux solveurs à comparer.

## Démo GitHub Pages

La version publiée utilise les JSON statiques de `public/data/` et rejoue les
résolutions préenregistrées. Elle n'exécute pas les solveurs Python. La même
fenêtre d'information s'ouvre en développement pour permettre de vérifier son
affichage ; `npm run dev` utilise Flask pour les calculs en direct.

Pour régénérer les JSON (les recherches génétiques peuvent prendre du temps) :

```bash
source .venv/bin/activate
python scripts/generate_demo_fixtures.py
```

Le script conserve uniquement des runs génétiques résolues. Il peut relancer
plusieurs grilles et plusieurs runs avant d'en trouver une convenable.

Pour créer l'environnement Python sur une autre machine :

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

`/api/health` permet de vérifier que le serveur est démarré.
