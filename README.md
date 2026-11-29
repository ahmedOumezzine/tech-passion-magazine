# Tech Passion Magazine — Official Website V1.0

Le résumé mensuel des développeurs · CODING • CLOUD • AI • DATA

Site statique francophone, sans backend ni base de données. Les fichiers dans `docs/` sont déjà générés : aucun build, Node.js, npm ou serveur n'est requis pour les héberger sur GitHub Pages.

## 1. Prévisualisation locale

Ouvrir `docs/index.html` dans un navigateur. Pour simuler un hébergement HTTP local (facultatif), depuis la racine du pack :

```powershell
py -m http.server 8080 --directory docs
```

Ouvrir `http://localhost:8080/`. Sous macOS/Linux, remplacer `py` par `python3`. Le menu reste accessible si JavaScript est désactivé. Le lien vers le dépôt et les URL canoniques sont préconfigurés pour l'adresse envisagée ; ils ne prouvent pas qu'un dépôt a été créé.

## 2. Déploiement gratuit sur GitHub Pages

1. Décompresser le ZIP dans un répertoire local.
2. Créer un dépôt **public** `tech-passion-magazine` sur le compte `ahmedOumezzine`, sans README initial si tu souhaites utiliser les commandes ci-dessous. Vérifier auparavant si le dépôt existe déjà ; ne pas écraser un dépôt existant.
3. Importer les fichiers de la racine de ce pack, en conservant `docs/`, `tools/` et `editions.json`.
4. Dans GitHub : **Settings → Pages → Build and deployment → Source → Deploy from a branch** ; sélectionner `main` et **`/docs`**, puis **Save**.
5. Consulter le statut du déploiement et ouvrir l'URL indiquée par GitHub. Activer HTTPS si l'option est disponible.
6. Dans **Settings → Social preview**, importer `github-social-preview.png`.

Adresse attendue : https://ahmedoumezzine.github.io/tech-passion-magazine/

Référence officielle : https://docs.github.com/fr/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site

### Option Git CLI (dépôt distant neuf et vide)

```powershell
git init -b main
git add .
git commit -m "Initial release of Tech Passion Magazine website"
git remote add origin https://github.com/ahmedOumezzine/tech-passion-magazine.git
git push -u origin main
```

Si le dépôt existe déjà, le cloner, copier les fichiers utiles après comparaison, puis committer les changements. Ne pas utiliser de force push. Les commandes n'activent pas GitHub Pages automatiquement.

**Attention :** tout le contenu d'un dépôt public est accessible, y compris les fichiers hors de `docs/`. Les brouillons, sources PowerPoint, notes privées, identifiants et documents internes doivent rester dans un dépôt privé distinct ou sur ton ordinateur. Publier seulement les ressources destinées au public.

## 3. Publier le numéro 001

Le site est actuellement en mode pré-lancement. Le PDF final n'est volontairement pas inclus. La couverture de démonstration, le sommaire et la date de février 2027 sont provisoires. Le bouton de téléchargement n'existe pas tant qu'aucune édition n'est marquée comme publiée.

1. Terminer la rédaction dans le modèle PowerPoint du Pack 02 et passer la checklist éditoriale du Pack 05.
2. Exporter le PDF définitif, puis le copier dans `docs/editions/001/TPM-2027-02-N001.pdf`.
3. Exporter la couverture définitive (par exemple `cover.webp`), la copier dans `docs/editions/001/`, puis remplacer `cover` par `editions/001/cover.webp` dans `editions.json`.
4. Dans `editions.json`, corriger `title`, `month`, `date`, `description`, `pages`, `toc` et `pdf` si nécessaire. Modifier `status` de `planned` vers `published` **uniquement après validation humaine**. La date doit correspondre à la publication réelle.
5. À la racine du pack, exécuter `py tools/build.py` puis `py tools/check.py` (ou `python3` à la place de `py`). Le générateur n'accepte pas une édition publiée dont le PDF est absent ou ne commence pas par un en-tête PDF.
6. Vérifier la page locale, le téléchargement, la couverture, les sources et les métadonnées, puis committer les modifications et les pousser sur `main`.
7. Vérifier le déploiement et télécharger réellement le PDF depuis l'adresse publique.

Le script régénère les pages HTML, le sitemap et les liens de téléchargement. Le PDF et la couverture ne sont jamais générés automatiquement. Il ne vérifie pas l'intégralité du PDF, sa pagination réelle ou le contenu rédactionnel : ces contrôles restent manuels.

## 4. Ajouter une nouvelle édition

Créer `docs/editions/002/`, copier une nouvelle entrée dans `editions.json`, changer l'identifiant (trois chiffres minimum), la date et les métadonnées, et déposer les ressources publiques. Relancer `py tools/build.py` et `py tools/check.py`. Les archives sont triées par date décroissante ; la page d'accueil met en avant la dernière édition publiée, ou la première prévue en l'absence d'édition publiée. Les entrées `planned` apparaissent publiquement comme « En préparation » : ne pas y mettre de sujets non annoncés ou confidentiels.

Ne pas modifier directement les pages générées si tu souhaites conserver tes changements lors d'une régénération. Pour un changement global, modifier `tools/build.py` ; pour le design, modifier `docs/assets/css/site.css`. Pour une édition, modifier `editions.json`. Si tu préfères travailler exclusivement en HTML, les pages préconstruites sont utilisables telles quelles : il faudra alors mettre à jour manuellement l'accueil, les archives, le sitemap et la page du numéro.

Ne pas supprimer une ancienne édition du JSON sans gérer ses anciens fichiers HTML et ses URL : le script ne supprime pas les fichiers préexistants. Conserver les PDF publiés et documenter les corrections dans `errata.html` (contenu dans `tools/build.py`).

## 5. SEO, accessibilité et confidentialité

- Métadonnées title, description, Open Graph, Twitter Cards, URL canoniques, sitemap XML et données structurées JSON-LD. Aucune date de publication d'article fictive.
- Soumettre le sitemap à Google Search Console après déploiement et vérification de propriété. `robots.txt` est fourni pour un éventuel hébergement à la racine d'un domaine ; sur un site projet GitHub Pages, les règles robots effectives sont celles de la racine du domaine.
- Le PDF ne remplace pas une page HTML pour le référencement : chaque numéro dispose d'un résumé et d'un sommaire indexables.
- Navigation clavier, lien d'évitement, focus visibles, menu mobile, textes alternatifs, respect de la réduction des animations. Aucun audit complet WCAG n'est revendiqué.
- Aucun tracker, formulaire, cookie ajouté par le code du site, script publicitaire, police externe ou appel réseau tiers nécessaire au rendu. Les liens externes redirigent vers des sites tiers et GitHub Pages a ses propres règles de confidentialité.
- Les familles Montserrat, Inter et JetBrains Mono sont déclarées dans CSS. Les polices ne sont pas distribuées : selon les polices installées, le navigateur utilise les substitutions prévues. Les logos vectoriels existants sont réutilisés.
- La politique de confidentialité, la charte publique et les mentions de droits sont des textes de travail à valider avant une ouverture officielle. Aucun régime juridique ou disponibilité de marque n'est garanti.

## 6. Structure

```text
README.md
editions.json                   # Métadonnées des numéros et URL de base
github-social-preview.png       # Image à charger dans les paramètres GitHub
tools/
  build.py                      # Génération statique facultative pour les mises à jour
  check.py                      # Validation des fichiers et liens locaux
  test_publication.py           # Tests isolés du mode publication
docs/                           # Seul dossier servi par GitHub Pages
  index.html
  editions/index.html
  editions/001/index.html
  about.html
  contact.html
  charte.html
  errata.html
  privacy.html
  404.html
  sitemap.xml
  robots.txt
  .nojekyll
  assets/
    css/site.css
    site.js
    logos/
    images/
    favicon.svg
    favicon.ico
    icon-180.png
```

## 7. Contrôles avant mise en ligne

- [ ] Nom et identité de marque vérifiés (recherche d'antériorité à finaliser).
- [ ] Charte éditoriale publique, politique de confidentialité et mentions validées.
- [ ] Nom du dépôt et URL finale confirmés ; `base_url` adapté si nécessaire.
- [ ] Aucun brouillon ni secret dans le dépôt public.
- [ ] Menu et pages contrôlés en local, puis sur GitHub Pages.
- [ ] En pré-lancement, aucun PDF fictif ni bouton de téléchargement non fonctionnel.
- [ ] Après publication, PDF réel et couverture définitive vérifiés.
- [ ] Sitemap soumis, liens externes et aperçu de partage vérifiés.

© Tech Passion Magazine — proposition de site V1.0. Les ressources graphiques proviennent des packs validés, avec une nouvelle maquette de couverture web. Aucune licence Open Source n'est imposée par ce pack ; choisir et documenter séparément la licence du code et les droits éditoriaux avant diffusion.
