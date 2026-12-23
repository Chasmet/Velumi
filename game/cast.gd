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

const EXTRA := [
	{"name": "Noctyr", "code": "X002", "size": 0.66, "idle": "Idle", "walk": "Run", "attack": "Pounce", "anticipate": "Anticipation", "hurt": "Hit_Reaction", "talk": "Idle"},
	{"name": "Sporox", "code": "X003", "size": 0.64, "idle": "Idle", "walk": "Crawl", "attack": "Spore_Burst", "anticipate": "Anticipation", "hurt": "Hit_Reaction", "talk": "Idle"},
	{"name": "Vespicore", "code": "X005", "size": 0.8, "idle": "Idle", "walk": "Fly", "attack": "Sting", "anticipate": "Anticipation", "hurt": "Hit_Reaction", "talk": "Idle"},
	{"name": "Carapax", "code": "X006", "size": 0.86, "idle": "Idle", "walk": "Charge", "attack": "Bite", "anticipate": "Anticipation", "hurt": "Hit_Reaction", "talk": "Idle"},
	{"name": "Araknyx", "code": "X007", "size": 0.77, "idle": "Idle", "walk": "Scuttle", "attack": "Venom_Strike", "anticipate": "Anticipation", "hurt": "Hit_Reaction", "talk": "Idle"},
	{"name": "Sangbrume", "code": "X009", "size": 0.91, "idle": "Idle", "walk": "Crawl", "attack": "Bite", "anticipate": "Anticipation", "hurt": "Hit_Reaction", "talk": "Idle"},
	{"name": "Epivyr", "code": "X010", "size": 0.89, "idle": "Idle", "walk": "Crawl", "attack": "Venom_Strike", "anticipate": "Anticipation", "hurt": "Hit_Reaction", "talk": "Idle"},
	{"name": "Cendregueule", "code": "X012", "size": 0.91, "idle": "Idle", "walk": "Run", "attack": "Bite", "anticipate": "Anticipation", "hurt": "Hit_Reaction", "talk": "Idle"},
	{"name": "Charognor", "code": "X014", "size": 0.61, "idle": "Idle", "walk": "Fly", "attack": "Dive", "anticipate": "Anticipation", "hurt": "Hit_Reaction", "talk": "Idle"},
	{"name": "Argilok", "code": "X015", "size": 0.5, "idle": "Idle", "walk": "Walk", "attack": "Claw_Sweep", "anticipate": "Anticipation", "hurt": "Hit_Reaction", "talk": "Idle"},
	{"name": "Ecorlame", "code": "X016", "size": 0.47, "idle": "Idle", "walk": "Walk", "attack": "Claw_Sweep", "anticipate": "Anticipation", "hurt": "Hit_Reaction", "talk": "Idle"},
	{"name": "Brumombre", "code": "X017", "size": 0.54, "idle": "Idle", "walk": "Hover", "attack": "Crystal_Burst", "anticipate": "Anticipation", "hurt": "Hit_Reaction", "talk": "Idle"},
	{"name": "Bifidard", "code": "X020", "size": 0.67, "idle": "Idle", "walk": "Scuttle", "attack": "Sting", "anticipate": "Anticipation", "hurt": "Hit_Reaction", "talk": "Idle"},
	{"name": "Abyscroc", "code": "X022", "size": 0.82, "idle": "Idle", "walk": "Swim", "attack": "Bite", "anticipate": "Anticipation", "hurt": "Hit_Reaction", "talk": "Idle"},
]

const ALLIES := [
	{"name": "Corvyn", "code": "P011", "size": 0.73, "idle": "Idle", "walk": "Walk", "attack": "Point", "anticipate": "Look_Around", "hurt": "Rest", "talk": "Talk"},
	{"name": "Nymara", "code": "P012", "size": 0.91, "idle": "Idle", "walk": "Walk", "attack": "Point", "anticipate": "Look_Around", "hurt": "Rest", "talk": "Talk"},
	{"name": "Piprel", "code": "P013", "size": 0.92, "idle": "Idle", "walk": "Walk", "attack": "Point", "anticipate": "Look_Around", "hurt": "Rest", "talk": "Talk"},
	{"name": "Oryvan", "code": "P014", "size": 0.66, "idle": "Idle", "walk": "Walk", "attack": "Point", "anticipate": "Look_Around", "hurt": "Rest", "talk": "Talk"},
	{"name": "Tortelis", "code": "P015", "size": 0.85, "idle": "Idle", "walk": "Walk", "attack": "Point", "anticipate": "Look_Around", "hurt": "Rest", "talk": "Talk"},
	{"name": "Serevane", "code": "P016", "size": 0.58, "idle": "Idle", "walk": "Walk", "attack": "Point", "anticipate": "Look_Around", "hurt": "Rest", "talk": "Talk"},
	{"name": "Virelio", "code": "P017", "size": 0.76, "idle": "Idle", "walk": "Walk", "attack": "Point", "anticipate": "Look_Around", "hurt": "Rest", "talk": "Talk"},
	{"name": "Mycora", "code": "P018", "size": 0.87, "idle": "Idle", "walk": "Walk", "attack": "Point", "anticipate": "Look_Around", "hurt": "Rest", "talk": "Talk"},
	{"name": "Mossin", "code": "P019", "size": 0.72, "idle": "Idle", "walk": "Walk", "attack": "Point", "anticipate": "Look_Around", "hurt": "Rest", "talk": "Talk"},
	{"name": "Lizor", "code": "P020", "size": 0.72, "idle": "Idle", "walk": "Walk", "attack": "Point", "anticipate": "Look_Around", "hurt": "Rest", "talk": "Talk"},
]

const MINIS := [
	{"name": "Sylvarche", "code": "B013", "size": 0.53, "idle": "Idle", "walk": "Root_March", "attack": "Bough_Slam", "anticipate": "Telegraph", "hurt": "Stagger", "talk": "Telegraph"},
	{"name": "Nerivelle", "code": "B014", "size": 0.7, "idle": "Idle", "walk": "Swim", "attack": "Tentacle_Sting", "anticipate": "Telegraph", "hurt": "Stagger", "talk": "Telegraph"},
	{"name": "Mantavol", "code": "B015", "size": 0.83, "idle": "Idle", "walk": "Glide", "attack": "Dive_Sweep", "anticipate": "Telegraph", "hurt": "Stagger", "talk": "Telegraph"},
	{"name": "Resonark", "code": "B016", "size": 0.7, "idle": "Idle", "walk": "Hover", "attack": "Resonance_Slam", "anticipate": "Telegraph", "hurt": "Stagger", "talk": "Telegraph"},
	{"name": "Sablomante", "code": "B017", "size": 0.63, "idle": "Idle", "walk": "Stalk", "attack": "Scythe_Lunge", "anticipate": "Telegraph", "hurt": "Stagger", "talk": "Telegraph"},
	{"name": "Frimadonte", "code": "B018", "size": 0.78, "idle": "Idle", "walk": "Heavy_March", "attack": "Tusk_Charge", "anticipate": "Telegraph", "hurt": "Stagger", "talk": "Telegraph"},
	{"name": "Hydralys", "code": "B019", "size": 0.767, "idle": "Idle", "walk": "Marsh_March", "attack": "Triple_Lunge", "anticipate": "Telegraph", "hurt": "Stagger", "talk": "Telegraph"},
	{"name": "Basalcor", "code": "B020", "size": 1.04, "idle": "Idle", "walk": "Heavy_March", "attack": "Shell_Charge", "anticipate": "Telegraph", "hurt": "Stagger", "talk": "Telegraph"},
	{"name": "Scorvane", "code": "B003", "size": 0.58, "idle": "Idle_Guard", "walk": "Walk", "attack": "Claw_Snap", "anticipate": "Threat", "hurt": "Stagger", "talk": "Threat"},
	{"name": "Abysmare", "code": "B006", "size": 0.565, "idle": "Idle_Guard", "walk": "Patrol_Swim", "attack": "Tentacle_Slam", "anticipate": "Roar", "hurt": "Stagger", "talk": "Roar"},
]

## Décalage de l'armature, en unités du modèle avant la mise à l'échelle.
## L'origine logique conserve sa position sur le sol et les clips restent intacts.
## Les espèces volantes et les esprits en suspension gardent leur mouvement vertical.
const CONTACT_Y := {
	"X006": -.021, "X009": -.193, "X010": -.018, "X020": -.009, "X022": -.199,
	"B014": -.145, "B017": -.031, "B019": -.009, "B020": -.006
}

static func align_body(obj: Node3D, code: String) -> void:
	if not CONTACT_Y.has(code) or obj.has_meta("contact_y"):
		return
	var rigs := obj.find_children("*", "Skeleton3D", true, false)
	if not rigs.is_empty():
		var skeleton: Skeleton3D = rigs[0]
		skeleton.position.y += float(CONTACT_Y[code])
		obj.set_meta("contact_y", true)
