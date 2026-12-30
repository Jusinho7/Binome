# Donnees utilisateur

Les reglages audio et langue sont sauvegardes dans le dossier de donnees
utilisateur de l'application (`Pacman`), determine par `platformdirs`. Le fichier
de scores configure est lu dans ce dossier ; l'ecriture des scores reste a
implementer. Les anciens fichiers `audio.json` et `language.json` a la racine
sont lus si aucune sauvegarde utilisateur correspondante n'existe. Les nouvelles
sauvegardes sont toujours ecrites dans le dossier utilisateur.