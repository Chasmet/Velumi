extends RefCounted
## Secteurs 2 à 8. Les voix alternent entre allié et guide de la région.
const TALES := [
	# 1 Maelor Corvyn Sylvarche Bramor
	[
		["La souche creuse", "Psst, Veloluni ! C’est moi, Corvyn. Ces chaînes m’ont pris au piège quand j’ai voulu cacher les graines.", "Brise les maillons, puis débarrasse-nous de la sentinelle. Je te suivrai jusqu’à l’abri."],
		["Les prismes de sève", "Corvyn m’a raconté ton exploit. Je peux donner à tes poings la force du chêne ou à ta peau son écorce.", "Le don tiendra jusqu’au bout de ces bois. Frappe ensuite les prismes pour que la sève circule à nouveau."],
		["Le vieux verger", "On grimpait sur les épaules de Sylvarche pour cueillir les pommes. La brume lui fait voir des loups partout.", "Quand il lève ses branches, sors de sa portée. Reviens frapper juste après le choc, entre ses racines."],
		["La sente des loirs", "Regarde ces petites empreintes. Même les loirs ont trouvé un passage qui évite les patrouilles.", "Tu peux filer sans bruit ou affronter les ronces. Chaque combat remporté te donnera de l’expérience."],
		["Le saut du mulot", "On faisait la course ici, Bramor et moi. Avec ses grandes jambes, il gagnait toujours. Jusqu’au jour où j’ai plané !", "Prends ton élan, saute et déploie ta voile. Tu peux viser un bon temps ou simplement profiter du vol."],
		["Les trois futaies", "Les trois postes du verger sont aux mains de la brume. Leurs guetteurs empêchent nos familles de rentrer.", "Libère chaque poste en chassant les occupants. Je veux entendre les enfants courir sur les feuilles ce soir."],
		["La clairière mère", "J’ai reconnu le pas de Bramor sous nos pieds. Trois verrous le séparent encore des graines que tu portes.", "Ouvre les trois verrous et va l’apaiser. S’il lève ses racines, saute au moment où le cercle se referme."],
	],
	# 2 Teralyne Nymara Nerivelle Nacreon
	[
		["La crique muette", "Nymara, c’est mon nom. Je le répète depuis que ces chaînes ont commencé à me voler mes souvenirs.", "Détache-moi et terrasse la sentinelle. Guide-moi jusqu’à l’abri avant que j’oublie le visage de ma mère."],
		["Les prismes bleus", "La mer m’a confié deux dons. La marée donne de la force à tes coups et la nacre protège des blessures.", "Tu garderas ton don jusqu’à notre départ de Nérive. Éprouve-le en frappant les prismes pleins d’écume."],
		["La cloche de mer", "La chanson que tu entends sous les vagues, ma mère me la chantait. Nerivelle en a gardé les dernières notes.", "Attention à ses tentacules ! Dès que sa cloche se gonfle, recule et attends la fin de la décharge."],
		["Le banc des épaves", "La marée basse a découvert un chemin entre les épaves. Un pas prudent te fera passer sous leur nez.", "Tu peux aussi défier ceux qui gardent la côte. Tu gagneras de l’expérience à chaque victoire."],
		["Le vol des embruns", "Je me souviens du premier vers ! Ma mère le fredonnait en courant sur la grève, les bras ouverts.", "Cours, saute et laisse ta voile te porter au-dessus des embruns. Le temps compte seulement si tu le souhaites."],
		["Les vigies du sel", "Trois vigies surveillaient autrefois les tempêtes. Les créatures qui les occupent égarent maintenant les barques.", "Reprends ces trois postes pour que les pêcheurs distinguent enfin la côte au milieu des vagues."],
		["La chambre des marées", "Le refrain est revenu en entier. Nacreon le reprend derrière les trois verrous, d’une voix qui tremble.", "Brise les verrous, puis rejoins-le. Passe au-dessus de sa vague ou quitte le cercle avant qu’elle déferle."],
	],
	# 3 Garruk Piprel Mantavol Aérovyr
	[
		["Le nid renversé", "Hé, là-haut ! Piprel, courrier des cimes, à ton service. Enfin, si tu arrives à casser ces chaînes.", "Bats la sentinelle et conduis-moi à l’abri. J’ai une lettre pour Garruk qui ne doit surtout pas s’envoler."],
		["Les éclats du col", "La lettre de Piprel porte le sceau des sonneurs. Ils t’accordent la poigne du faucon ou la garde de ses ailes.", "Ce pouvoir durera jusqu’à la fin de la traversée. Fais sonner les prismes à coups de poing pour ouvrir la voie."],
		["L’aile de pierre", "Je reconnaîtrais cette ombre entre mille ! Mantavol m’a pris trois sacoches et une botte depuis hier.", "Guette son plongeon. Écarte-toi de sa trajectoire, puis profite du virage pour passer à l’attaque."],
		["Le lacet des aigles", "Le vent couvre le bruit de tes pas sur ce lacet. Tu peux traverser la ligne des guetteurs en toute discrétion.", "Si tu veux éprouver ton courage, livre bataille. Tes victoires t’apporteront de l’expérience pour la suite."],
		["Le courrier du ciel", "D’habitude je livre le courrier par ici. Je cours jusqu’au bord, je saute et je laisse la voile faire le reste.", "Qui sait, tu battras peut-être mon temps ! Rien ne presse, tant que tu arrives de l’autre côté."],
		["Les tours du levant", "Les trois postes des sonneurs ont été pris. De là, les intrus repèrent chaque messager qui quitte le village.", "Déloge les intrus de chaque tour. Quand les trois postes seront libres, les cloches pourront se répondre."],
		["Le perchoir royal", "La lettre disait qu’Aérovyr tournait en rond depuis que les cloches se taisent. Trois verrous le retiennent ici.", "Fais-les céder et approche-toi. Quand son ombre tombe sur toi, décale-toi vite avant le coup de serre."],
	],
	# 4 Lyris Oryvan Resonark Litharion
	[
		["La fosse aux voix", "Je suis Oryvan, le tailleur de pierre. Tu as entendu mon appel ? L’écho le répète depuis que je suis enchaîné.", "Casse mes liens et neutralise la sentinelle. Je te suivrai jusqu’à l’abri, loin de cette voix qui imite la mienne."],
		["La taille du quartz", "Je peux accorder tes coups au chant du quartz ou faire vibrer autour de toi une coque de cristal.", "Cette résonance t’accompagnera jusqu’à la sortie des cavernes. À présent, frappe les prismes pour les éveiller."],
		["Le puits de l’écho", "Voilà le voleur de voix ! Resonark garde un éclat de chaque cri au creux de son anneau de pierre.", "Quand les éclats se rapprochent, il prépare un choc. Laisse passer l’onde avant de lui rendre le coup."],
		["La galerie sourde", "Dans cette galerie, la pierre absorbe les bruits de pas. C’est le moment de contourner les gardes en silence.", "Tu peux préférer le fracas du combat. Chaque adversaire vaincu te vaudra un peu plus d’expérience."],
		["Le gouffre chantant", "J’entends mon rire pour la première fois depuis des jours ! Voyons si ton vol sait faire chanter cette voûte.", "Élance-toi en courant, saute et ouvre ta voile. Si le défi du chrono te tente, essaie de devancer ton écho."],
		["Les feux de mine", "Trois postes de mineurs sont tombés. Les occupants étouffent la lueur des cristaux sous la poussière.", "Chasse les intrus des trois postes et nos équipes pourront enfin remonter à la surface sans se perdre."],
		["La nef de cristal", "Écoute cette note grave. Litharion appelle depuis le fond de la nef. Trois verrous retiennent encore son chant.", "Brise-les et rejoins le gardien. Au premier choc, garde assez de souffle pour sauter par-dessus le second."],
	],
	# 5 Sorella Tortelis Sablomante Sablune
	[
		["La halte enfouie", "Je m’appelle Tortelis. Je gardais le dernier seau d’eau de la caravane quand ces chaînes ont surgi du sable.", "Libère-moi et chasse la sentinelle. Je resterai dans tes traces jusqu’à l’abri pour que la tempête nous épargne."],
		["Les miroirs du vent", "Les étoiles que tu as lues sur les pierres peuvent affermir ta frappe ou te couvrir d’une armure de sable.", "Leur effet cessera à la sortie du désert. Frappe les prismes avant que le vent n’efface nos traces."],
		["Le croissant pâle", "Tu vois ces deux lames au-dessus de la dune ? Sablomante s’y cache chaque fois qu’une caravane approche.", "Quand ses pattes se replient, elle va bondir. Gagne le côté du sentier et frappe dès qu’elle touche terre."],
		["Le défilé ocre", "Ici, tes traces disparaissent derrière toi. Tu peux te faufiler entre les patrouilles à la faveur du vent.", "Il y a de l’expérience à gagner si tu choisis de combattre. Surveille ton souffle dans le sable profond."],
		["La crête des voiles", "Une course sur les dunes, ça te dit ? J’ai vu des enfants parcourir la moitié de cette crête sans toucher le sol.", "Cours jusqu’au sommet, saute et plane sur la pente. Le chronomètre est là pour les amateurs de records."],
		["Les relais de soif", "Les voyageurs faisaient boire leurs montures aux trois postes du puits. Aujourd’hui, les pillards y montent la garde.", "Libère nos trois relais. Tortelis a déjà réparti le peu d’eau qui restait entre les plus petits."],
		["La dune du puits", "Trois verrous couvrent la bouche du puits. J’entends Sablune tourner sous le sable chaque fois que je m’approche.", "Fais sauter ces verrous, puis guette la gardienne. Attends qu’elle remonte pour la toucher sans t’épuiser."],
	],
	# 6 Ondar Serevane Frimadonte Givremorne
	[
		["Le refuge blanc", "Veloluni, par ici ! C’est Serevane. En voulant sauver les couvertures du refuge, je me suis fait enchaîner.", "Brise mes chaînes et repousse la sentinelle. Reste devant moi jusqu’à l’abri, je ne sens presque plus mes pieds."],
		["Les facettes du gel", "Une braise serrée dans ton poing renforce tes coups. Près de ton cœur, elle te protège des assauts.", "Elle te servira jusqu’à la fin de notre route dans les neiges. Frappe les prismes pour fendre leur gangue de glace."],
		["Le col des défenses", "Frimadonte portait nos réserves chaque hiver. Tu peux encore voir un fil de ma couverture autour de sa défense.", "Quand il baisse la tête, sa charge est proche. Décale-toi assez tôt pour ne pas glisser sous ses pattes."],
		["Le pas feutré", "La neige fraîche étouffe les pas, même ceux d’Ondar, et crois-moi, mes bottes font un bruit terrible.", "Passe en douce ou défie les créatures du col. Si tu te bats, tes victoires te rapporteront de l’expérience."],
		["La grande glissade", "Quand j’étais petite, je rêvais de voler jusqu’au refuge. Avec ta voile, on pourrait enfin tenter la traversée.", "Prends de la vitesse, saute et plane jusqu’au bout. Tu peux laisser le chrono de côté et admirer la neige."],
		["Les feux du nord", "Les équipes de garde ont déserté trois postes envahis par les bêtes. Le vent nous apporte leurs cris.", "Reprends les trois postes pour dégager le chemin du refuge. Les porteurs de braises attendent ton signal."],
		["Le glacier bleu", "Ce fil sur la défense de Frimadonte menait ici. Givremorne attend derrière trois verrous pris dans la glace.", "Brise les verrous et ramène-le vers nous. S’il lève la tête, écarte-toi avant que sa trompe balaie la glace."],
	],
	# 7 Tivren Virelio Hydralys Myrk
	[
		["La nasse fleurie", "Moi, c’est Virelio. J’ai suivi une luciole éteinte jusque dans cette nasse. Les chaînes se sont serrées toutes seules.", "Délivre-moi, puis fais fuir la sentinelle. Mène-moi à l’abri, je garde la luciole au chaud entre mes mains."],
		["Les prismes de rosée", "Les fleurs que tu as ouvertes nous offrent deux pollens. L’un durcit tes poings, l’autre amortit les coups reçus.", "Le pollen tiendra jusqu’au bout du marais. Frappe les prismes pour secouer la boue qui les recouvre."],
		["Les trois reflets", "Trois reflets pour une seule bête ! Hydralys se tient sous les feuilles et chacune de ses têtes te surveille.", "Si les trois cous se replient ensemble, recule vite. Après leur détente, tu auras le temps de contre-attaquer."],
		["Les joncs couchés", "Les joncs cachent un sentier à l’écart des créatures. En passant sans bruit, tu peux leur échapper.", "Tu préfères livrer bataille pour gagner de l’expérience ? Garde de l’élan pour te dégager de la boue."],
		["Le vol des lucioles", "Notre petite luciole a rallumé sa lanterne ! Voilà qu’elle veut faire la course avec toi au-dessus des fleurs.", "Cours, saute et déploie ta voile. Tu peux tenter un record ou prendre le temps de voir le marais s’illuminer."],
		["Les pontons perdus", "Nos trois postes de veille sont envahis. Les habitants n’osent plus traverser les pontons après la tombée du jour.", "Reprends chaque poste aux créatures de la brume. La lumière des fleurs guidera les familles vers le village."],
		["La mare de Myrk", "La luciole s’est posée près de trois verrous. Au fond de la mare, Myrk répond à sa lumière par un cri.", "Ouvre les verrous et va le chercher. Si ses spores te repoussent, reviens dans son dos quand il reprend son souffle."],
	],
	# 8 Bardoc Mycora Basalcor Ignorak
	[
		["La forge basse", "Mycora, apprentie de Bardoc ! J’étais venue réparer la soupape quand des chaînes ont jailli de l’enclume.", "Brise-les et mets la sentinelle hors de combat. Guide-moi vers l’abri avant que mon tablier ne prenne feu."],
		["Le foyer des prismes", "Je peux tremper le métal pour renforcer tes frappes ou en faire de fines plaques qui dévieront les coups.", "Cette forge te prête sa force jusqu’à la sortie des Terres Ardentes. Frappe les prismes encore chauds."],
		["La coulée noire", "Tout à l’heure, j’ai pris Basalcor pour un rocher. Je te jure que sa carapace ressemble à de la lave refroidie !", "Quand il rentre ses pattes, il va charger. Esquive par le côté et rejoins-le dès qu’il ralentit."],
		["Le passage des suies", "Avec cette fumée, même mes meilleurs guetteurs voient à peine leurs pieds. Tu peux contourner les patrouilles.", "Le métal se travaille à coups de marteau. Toi aussi, tu gagneras en expérience en affrontant ces créatures."],
		["La rampe rouge", "Bardoc dit que seules les étincelles savent voler ici. J’aimerais bien voir sa tête quand tu ouvriras ta voile !", "Cours sur la pierre sombre, saute et plane loin de la lave. Essaie de battre le chrono si tu en as envie."],
		["Les postes de fonte", "Le métal refroidit dans les conduites. Les ouvriers ne peuvent plus approcher des trois postes pris par les bêtes.", "Chasse les occupants de ces trois postes. Je retiendrai la pression tant que mes pinces tiendront le coup."],
		["Le creuset d’Ignorak", "La chaleur remonte jusque dans mes bottes. Trois verrous bloquent l’accès au creuset où brûle Ignorak.", "Brise-les et affronte le gardien. Dès qu’il rougit, éloigne-toi pour éviter la seconde secousse."],
	],
	# 9 Mourvan Mossin Scorvane Orvane
	[
		["L’île à la dérive", "Je suis Mossin, le cartographe. Mon île a dérivé pendant que ces chaînes me retenaient au bord du vide.", "Fais céder mes liens et bats la sentinelle. Je te suivrai jusqu’à l’abri avec ce qu’il reste de mes cartes."],
		["Les prismes du ciel", "D’ici, je peux appeler la force de l’orage dans tes poings ou plier le vent autour de toi pour te protéger.", "Le vent restera ton allié jusqu’au bout de l’archipel. Vise les prismes et frappe pour dégager la route."],
		["La pince des nuages", "Sur ma carte, cette île a la forme d’un croissant. Depuis que Scorvane y niche, elle a surtout deux grosses pinces.", "Garde un œil sur ses pinces quand elles s’ouvrent. Sors du cercle, puis frappe pendant qu’elles se referment."],
		["Le pont de brume", "Les oiseaux ont délaissé cette route. La brume pourrait bien te cacher aux yeux des créatures qui la gardent.", "Tu peux choisir de les affronter pour gagner de l’expérience. Prends garde au vide dans ton dos."],
		["Le vol du cartographe", "Je donnerais tout pour revoir mon île depuis le ciel. Prends de l’élan et saute, je suivrai ta voile des yeux.", "Plane jusqu’au bout de ce passage. Si tu veux faire la course, je noterai ton temps dans un coin de ma carte."],
		["Les trois amarres", "Les trois postes d’amarrage sont occupés. Sans eux, les îles s’éloignent et nos ponts se tendent dangereusement.", "Reprends les trois postes avant que les dernières attaches cèdent. J’aiderai Mossin à retrouver sa maison."],
		["La balise haute", "Là, tout près d’Orvane, c’est le toit de chez moi ! Trois verrous nous barrent la route du dernier îlot.", "Ouvre-les, puis garde de la place pour sauter. Orvane déplace son cercle juste avant de frapper."],
	],
	# 10 Felyra Lizor Abysmare Umbrelith
	[
		["Le seuil des ombres", "Je suis Lizor. Tu as entendu mon appel depuis les îles ? Ces chaînes me serrent quand je prononce ton nom.", "Aide-moi à les briser et terrasse la sentinelle. Conduis-moi à l’abri, il faut que je te raconte ce que j’ai vu."],
		["Les éclats d’Elyr", "Lizor a reconnu dans la brume un geste de chaque gardien. Leurs souvenirs peuvent guider ta frappe ou ta garde.", "Ce dernier don te suivra jusqu’au cœur d’Elyr. Frappe les prismes pour que la lumière traverse les ombres."],
		["Le fond du souvenir", "J’ai vu la peur de Nacreon prendre la forme d’Abysmare. Ses tentacules cherchent encore le fond de la mer.", "Quand il les dresse, quitte le cercle. Attends que les bras retombent et rends le premier coup."],
		["La marche des peurs", "Ces silhouettes rejouent les batailles de ceux qui t’ont précédé. Tu peux les laisser passer en silence.", "Si tu décides de les affronter, l’expérience gagnée te servira encore devant le dernier gardien."],
		["L’envol des noms", "Tu te souviens des cloches d’Oréal ? Je les entends chaque fois que tu déplies ta voile. Essaie encore !", "Cours, saute et plane jusqu’à l’autre rive. Le chrono peut attendre, je veux entendre les cloches avec toi."],
		["Les postes de l’aube", "Trois postes retiennent les souvenirs de la terre, du vent et de la lumière. La brume y a placé ses derniers soldats.", "Libère les trois postes. Tu as déjà rendu leur voix à neuf gardiens, laisse-les maintenant te montrer la voie."],
		["Le dernier battement", "Trois verrous te séparent d’Umbrelith. Sous chacune de ses formes, j’ai entendu le même cœur battre de peur.", "Brise les verrous et affronte ses trois formes. Quand tu atteindras le sanctuaire, souviens-toi de son nom."],
	],
]
