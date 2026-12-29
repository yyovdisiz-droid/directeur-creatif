# Directeur créatif

**Un skill qui transforme Claude en directeur créatif.** Tu lui dis « crée une vidéo ». Il te pose les bonnes questions, te propose des styles, écrit l'histoire, puis fabrique la vidéo.

![Images du film « GRATUIT »](images/images-cles.jpg)

*« GRATUIT », 31 secondes, réalisé par Claude dans Blender. Tout est généré par code. [Le code complet est ici](skills/directeur-creatif/exemple-gratuit).*

## Ce qu'il fait

1. **Il te questionne** : b-roll, vidéo entière, intro ou pub ? But, format, durée, histoire ?
2. **Il propose 3 concepts** et te dit lequel il choisirait.
3. **Il propose 3 styles** adaptés à ton idée, parmi 51. Tu n'as pas besoin d'en connaître les noms.
4. **Il écrit le storyboard**, que tu valides.
5. **Il fabrique** avec Blender, en motion design ou par IA, puis ajoute le son.

Tu peux répondre « décide pour moi » à tout moment.

## Installer

### Dans Claude Code

```
/plugin marketplace add yyovdisiz-droid/directeur-creatif
/plugin install directeur-creatif@aygpt
```

### Dans l'application Claude

1. Télécharge [directeur-creatif.zip](https://github.com/yyovdisiz-droid/directeur-creatif/raw/main/directeur-creatif.zip).
2. Ajoute ce fichier dans tes skills, depuis les réglages de Claude.

## Utiliser

Écris simplement :

> Directeur créatif, crée-moi une intro de 10 secondes pour ma chaîne de cuisine.

> J'ai besoin d'un b-roll pour la phrase « tes données valent de l'or ».

## Ce qu'il faut savoir

- **Les questions, les concepts et le storyboard** ne demandent rien d'autre que Claude.
- **La 3D** demande Blender : soit sur ton ordinateur avec un add-on MCP, soit installé par Claude dans son espace de travail s'il en a un.
- **Le rendu prend du temps.** Le film d'exemple a demandé environ 2 h 30 sans carte graphique. Commence par 5 à 10 secondes.
- **La vidéo par IA** passe par tes propres outils et peut coûter des crédits. Le skill doit te donner le prix avant.
- **Les mains, les visages et l'eau** restent difficiles en 3D.

## Inspirations

Rédigé à partir d'idées vues dans [director](https://github.com/hoodini/ai-agents-skills), [video-director](https://github.com/sidgaikwad/skills), [film-director](https://github.com/nocodehack/film-director), [visual-skills](https://github.com/smixs/visual-skills) et [cinematic-skills](https://github.com/AustinZ21/cinematic-skills). Aucun code ni texte n'en est repris.

Créé par **Disiz Yyov (AyGPT)** avec Claude. Ce projet n'est affilié ni à Anthropic ni à la Blender Foundation.

## Licence

[MIT](LICENSE) : tu peux utiliser, modifier et partager ce skill, même pour un usage commercial, en gardant la mention de l'auteur.
