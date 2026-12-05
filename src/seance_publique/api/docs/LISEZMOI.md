# Swagger UI embarqué

Fichiers copiés tels quels depuis le paquet npm `swagger-ui-dist` **5.36.0**
(intégrité du paquet vérifiée le 5 déc. 2026) : `swagger-ui-bundle.js`,
`swagger-ui.css`, `LICENSE` (Apache 2.0), `NOTICE`.

Servis par l'API sous `/docs`, sans CDN, pour respecter la CSP
`default-src 'self'`. `index.html` et `demarrer.js` sont à nous : la page de
FastAPI démarre Swagger UI par un script en ligne, que la CSP bloque.

Limite connue : les quatre images `data:` de `swagger-ui.css` (petites icônes)
sont bloquées par la CSP.

Mise à jour : télécharger la nouvelle version de `swagger-ui-dist`, remplacer
les quatre fichiers, changer le numéro de version ci-dessus.
