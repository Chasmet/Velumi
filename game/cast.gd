extends RefCounted
## Index des personnages par chapitre, à partir de zéro.
## Les clés correspondent aux clips réels des GLB.
## Les guides emploient des gestes pacifiques pour les actions de combat.

const BOSSES := [
	{"name": "Bramor", "code": "B001", "size": 0.59, "idle": "Idle_Guardian", "walk": "Walk_Heavy", "attack": "Root_Slam", "anticipate": "Roar", "hurt": "Stagger", "talk": "Roar"},
	{"name": "Nacreon", "code": "B002", "size": 0.8, "idle": "Idle_Breathing", "walk": "Swim", "attack": "Lunge", "anticipate": "Roar", "hurt": "Stagger", "talk": "Roar"},
	{"name": "Aérovyr", "code": "B007", "size": 0.48, "idle": "Hover", "walk": "Flight", "attack": "Talon_Strike", "anticipate": "Call", "hurt": "Stagger", "talk": "Call"},
	{"name": "Litharion", "code": "B004", "size": 0.82, "idle": "Idle_Guard", "walk": "Walk_Heavy", "attack": "Wing_Buffet", "anticipate": "Roar", "hurt": "Stagger", "talk": "Roar"},
	{"name": "Sablune", "code": "B008", "size": 0.64, "idle": "Idle_Listen", "walk": "Sand_Swim", "attack": "Crescent_Strike", "anticipate": "Roar", "hurt": "Stagger", "talk": "Roar"},
	{"name": "Givremorne", "code": "B005", "size": 0.89, "idle": "Idle_Guard", "walk": "Walk_Heavy", "attack": "Trunk_Sweep", "anticipate": "Roar", "hurt": "Stagger", "talk": "Roar"},
	{"name": "Myrk", "code": "B009", "size": 0.88, "idle": "Idle_Croak", "walk": "Swim", "attack": "Tongue_Lash", "anticipate": "Croak", "hurt": "Stagger", "talk": "Croak"},
	{"name": "Ignorak", "code": "B010", "size": 0.779, "idle": "Idle_Guard", "walk": "Walk_Heavy", "attack": "Ground_Slam", "anticipate": "Roar", "hurt": "Stagger", "talk": "Roar"},
	{"name": "Orvane", "code": "B011", "size": 0.79, "idle": "Idle_Guard", "walk": "Walk", "attack": "Vine_Lash", "anticipate": "Roar", "hurt": "Stagger", "talk": "Roar"},
	{"name": "Umbrelith", "code": "B012", "size": 0.58, "idle": "Idle_Mist", "walk": "Glide", "attack": "Claw_Sweep", "anticipate": "Roar", "hurt": "Stagger", "talk": "Roar"},
]

const GUIDES := [
	{"name": "Maelor", "code": "P001", "size": 0.68, "idle": "Idle", "walk": "Walk", "attack": "Point", "anticipate": "Look_Around", "hurt": "Rest", "talk": "Talk"},
	{"name": "Teralyne", "code": "P002", "size": 0.69, "idle": "Idle", "walk": "Walk", "attack": "Point", "anticipate": "Look_Around", "hurt": "Rest", "talk": "Talk"},
	{"name": "Garruk", "code": "P003", "size": 0.77, "idle": "Idle", "walk": "Walk", "attack": "Point", "anticipate": "Look_Around", "hurt": "Rest", "talk": "Talk"},
	{"name": "Lyris", "code": "P004", "size": 0.67, "idle": "Idle", "walk": "Walk", "attack": "Point", "anticipate": "Look_Around", "hurt": "Rest", "talk": "Talk"},
	{"name": "Sorella", "code": "P005", "size": 0.64, "idle": "Idle", "walk": "Walk", "attack": "Point", "anticipate": "Look_Around", "hurt": "Rest", "talk": "Talk"},
	{"name": "Ondar", "code": "P006", "size": 0.66, "idle": "Idle", "walk": "Walk", "attack": "Point", "anticipate": "Look_Around", "hurt": "Rest", "talk": "Talk"},
	{"name": "Tivren", "code": "P007", "size": 0.77, "idle": "Idle", "walk": "Walk", "attack": "Point", "anticipate": "Look_Around", "hurt": "Rest", "talk": "Talk"},
	{"name": "Bardoc", "code": "P008", "size": 0.91, "idle": "Idle", "walk": "Walk", "attack": "Point", "anticipate": "Look_Around", "hurt": "Rest", "talk": "Talk"},
	{"name": "Mourvan", "code": "P009", "size": 0.66, "idle": "Idle", "walk": "Walk", "attack": "Point", "anticipate": "Look_Around", "hurt": "Rest", "talk": "Talk"},
	{"name": "Felyra", "code": "P010", "size": 0.78, "idle": "Idle", "walk": "Walk", "attack": "Point", "anticipate": "Look_Around", "hurt": "Rest", "talk": "Talk"},
]

const FOES := [
	{"name": "Roncegriffe", "code": "X001", "size": 0.51, "idle": "Idle", "walk": "Walk", "attack": "Claw_Sweep", "anticipate": "Anticipation", "hurt": "Hit_Reaction", "talk": "Idle"},
	{"name": "Coralcroc", "code": "X011", "size": 0.9, "idle": "Idle", "walk": "Scuttle", "attack": "Claw_Sweep", "anticipate": "Anticipation", "hurt": "Hit_Reaction", "talk": "Idle"},
	{"name": "Zephyron", "code": "X023", "size": 0.76, "idle": "Idle", "walk": "Hover", "attack": "Crystal_Burst", "anticipate": "Anticipation", "hurt": "Hit_Reaction", "talk": "Idle"},
	{"name": "Quartzor", "code": "X004", "size": 0.55, "idle": "Idle", "walk": "Hover", "attack": "Crystal_Burst", "anticipate": "Anticipation", "hurt": "Hit_Reaction", "talk": "Idle"},
	{"name": "Dunefor", "code": "X019", "size": 0.92, "idle": "Idle", "walk": "Crawl", "attack": "Bite", "anticipate": "Anticipation", "hurt": "Hit_Reaction", "talk": "Idle"},
	{"name": "Givregriffe", "code": "X021", "size": 0.49, "idle": "Idle", "walk": "Walk", "attack": "Claw_Sweep", "anticipate": "Anticipation", "hurt": "Hit_Reaction", "talk": "Idle"},
	{"name": "Denteliane", "code": "X018", "size": 0.7, "idle": "Idle", "walk": "Crawl", "attack": "Bite", "anticipate": "Anticipation", "hurt": "Hit_Reaction", "talk": "Idle"},
	{"name": "Millebraise", "code": "X008", "size": 1.15, "idle": "Idle", "walk": "Crawl", "attack": "Bite", "anticipate": "Anticipation", "hurt": "Hit_Reaction", "talk": "Idle"},
	{"name": "Nuitail", "code": "X013", "size": 0.73, "idle": "Idle", "walk": "Fly", "attack": "Dive", "anticipate": "Anticipation", "hurt": "Hit_Reaction", "talk": "Idle"},
	{"name": "Drakarne", "code": "X024", "size": 0.83, "idle": "Idle", "walk": "Fly", "attack": "Bite", "anticipate": "Anticipation", "hurt": "Hit_Reaction", "talk": "Idle"},
]
