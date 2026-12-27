# Test de transférabilité — MailMind n8n

## 1. Objectif
Vérifier qu'une personne **extérieure au projet** peut installer et utiliser l'automatisation
**sur sa propre machine et sa propre boîte Gmail**, uniquement avec nos documents, sans notre aide.

## 2. Protocole
1. Fournir au testeur le dossier complet : `MailMind_workflow.json`, `README.md`,
   `REGISTRE_CREDENTIALS.md`, `ENVIRONNEMENT_ET_DEPENDANCES.md`, `architecture.png`.
2. **Avant le test**, ajouter son adresse Gmail dans *Google Cloud → Audience → Utilisateurs tests*
   (ou lui demander de créer son propre projet Google Cloud, en suivant le registre).
3. Le testeur suit le README **seul**. Nous observons sans intervenir, sauf blocage de plus de 10 minutes.
4. Noter le temps passé, les blocages et les questions à chaque étape.
5. Terminer par les 3 tests fonctionnels (section 4) et un court entretien (section 5).

## 3. Informations sur le test

| | |
|---|---|
| Testeur (prénom) | |
| Profil (étudiant, niveau technique) | |
| Date | |
| Système (Windows / macOS / Linux) | |
| Credential Gmail | ☐ son propre projet Google Cloud ☐ notre Client ID (ajouté comme utilisateur test) |

## 4. Grille d'observation

| Étape du README | Réussie ? | Temps | Blocage ou question | Aide donnée ? |
|---|---|---|---|---|
| 1. Installer et lancer n8n | ☐ Oui ☐ Non | | | |
| 2a. Credential Gmail (Google Cloud) | ☐ Oui ☐ Non | | | |
| 2b. Credential Groq | ☐ Oui ☐ Non | | | |
| 3. Créer les libellés Gmail | ☐ Oui ☐ Non | | | |
| 4. Importer le workflow | ☐ Oui ☐ Non | | | |
| 5. Associer les credentials | ☐ Oui ☐ Non | | | |
| 6. Personnaliser (signature, listes) | ☐ Oui ☐ Non | | | |
| 7. Tester | ☐ Oui ☐ Non | | | |
| 8. Activer | ☐ Oui ☐ Non | | | |
| **Total** | | | | |

### Tests fonctionnels

| Test | E-mail envoyé au testeur | Résultat attendu | Obtenu ? |
|---|---|---|---|
| Brouillon | « Tu es dispo demain à 15h pour réviser ? » | Brouillon dans la bonne langue, avec `[À COMPLÉTER]` | ☐ |
| Libellé | « Pour info, le cours de demain est annulé » | Libellé `MailMind-Traite` | ☐ |
| Corbeille | E-mail d'un domaine en liste noire (ou spam évident) | E-mail dans la corbeille | ☐ |

## 5. Questions d'entretien
1. Quelle étape a été la plus difficile ? Pourquoi ?
2. Une information manquait-elle dans le README ou le registre ?
3. Le vocabulaire (credential, OAuth, nœud…) était-il compréhensible ?
4. Feriez-vous confiance à l'outil pour gérer votre vraie boîte mail ? Pourquoi ?
5. Que faudrait-il changer pour que ce soit plus simple ?

## 6. Réflexion sur l'expérience (à rédiger après le test)

**Ce qui a bien fonctionné :**


**Les difficultés rencontrées :**


**Les améliorations apportées à nos documents suite au test :**


**Conclusion sur la transférabilité :**

> *Points à surveiller, observés pendant notre propre installation :* l'installation de n8n est longue
> sur une machine modeste ; Google Cloud affiche un essai payant inutile (à fermer) ; l'étape OAuth
> (utilisateurs tests, URI de redirection) est la plus technique ; certains nœuds Gmail peuvent
> devoir être reconfigurés après l'import (Resource = Message, Operation = Add Label).
