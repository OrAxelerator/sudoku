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

---

## Modèle Vite d'origine

This template provides a minimal setup to get React working in Vite with HMR and some ESLint rules.

Currently, two official plugins are available:

- [@vitejs/plugin-react](https://github.com/vitejs/vite-plugin-react/blob/main/packages/plugin-react) uses [Oxc](https://oxc.rs)
- [@vitejs/plugin-react-swc](https://github.com/vitejs/vite-plugin-react/blob/main/packages/plugin-react-swc) uses [SWC](https://swc.rs/)

## React Compiler

The React Compiler is enabled on this template. See [this documentation](https://react.dev/learn/react-compiler) for more information.

Note: This will impact Vite dev & build performances.
You can also try [the experimental native React Compiler support in plugin-react](https://github.com/vitejs/vite-plugin-react/blob/main/packages/plugin-react/README.md#rust-react-compiler) by using `compiler: true` in the plugin options instead of using the Babel plugin.

## Expanding the ESLint configuration

If you are developing a production application, we recommend updating the configuration to enable type-aware lint rules:

```js
export default defineConfig([
  globalIgnores(['dist']),
  {
    files: ['**/*.{ts,tsx}'],
    extends: [
      // Other configs...

      // Remove tseslint.configs.recommended and replace with this
      tseslint.configs.recommendedTypeChecked,
      // Alternatively, use this for stricter rules
      tseslint.configs.strictTypeChecked,
      // Optionally, add this for stylistic rules
      tseslint.configs.stylisticTypeChecked,

      // Other configs...
    ],
    languageOptions: {
      parserOptions: {
        project: ['./tsconfig.node.json', './tsconfig.app.json'],
        tsconfigRootDir: import.meta.dirname,
      },
      // other options...
    },
  },
])

```

You can also install [eslint-plugin-react-x](https://npmx.dev/package/eslint-plugin-react-x) and [eslint-plugin-react-dom](https://npmx.dev/package/eslint-plugin-react-dom) for React-specific lint rules:

```js
// eslint.config.js
import reactX from 'eslint-plugin-react-x'
import reactDom from 'eslint-plugin-react-dom'

export default defineConfig([
  globalIgnores(['dist']),
  {
    files: ['**/*.{ts,tsx}'],
    extends: [
      // Other configs...
      // Enable lint rules for React
      reactX.configs['recommended-typescript'],
      // Enable lint rules for React DOM
      reactDom.configs.recommended,
    ],
    languageOptions: {
      parserOptions: {
        project: ['./tsconfig.node.json', './tsconfig.app.json'],
        tsconfigRootDir: import.meta.dirname,
      },
      // other options...
    },
  },
])

```



1. Python ne fait tourner qu'un thread à la fois (le GIL). Si tu lances les deux algos en même temps dans le même processus, ils se partagent le CPU, et le temps de l'un dépend de l'autre. Lance chaque solveur dans un processus séparé avec multiprocessing, ou l'un après l'autre.
2. Envoyer les étapes coûte du temps. Si le bruteforce envoie un message à chaque essai, tu mesures surtout le réseau et le JSON, pas l'algo. Je te conseille de :
   - faire tourner l'algo à pleine vitesse et mesurer le vrai temps avec time.perf_counter() ;
   - enregistrer en parallèle un échantillon des étapes (par exemple une sur 500 pour le bruteforce, ou chaque génération pour le génétique) ;
   - puis rejouer cet échantillon vers le front à la vitesse choisie.

   C'est exactement ce que fait le faux backend actuel : le temps affiché est séparé de la vitesse de l'animation, et les stats finales sont les vraies.

Bonus : comme ça, ton solveur reste du Python pur, testable seul en ligne de commande. Flask n'est qu'une fine couche autour.

Si tu veux, je te monte le squelette Flask (les deux routes, le CORS ou le proxy Vite, les solveurs dans des processus séparés) avec une première version du bruteforce.
