class_name Talk
extends RefCounted
## What the heroes who live on the colossus say when the keeper stops by. Each of them in their own voice.

const LINES: Dictionary[StringName, Array] = {
	&"iskrak": ["Ten ogień na placu? Moja robota. No dobra, trochę pomagałem. No dobra, patrzyłem.", "Kto ostatni przy ognisku, ten nosi drewno!"],
	&"glazomir": ["Kolos ma dobry krok. Równy. Kamień pozna kamień.", "Nie stój w przeciągu. Ja mogę, mnie nie zwieje."],
	&"szkwalia": ["Czujesz? Wiatr ze wschodu. Jutro coś upolujemy.", "Na grzbiecie olbrzyma wieje prawie jak w domu. Prawie."],
	&"perlosz": ["Woda w tej studni? Jest jej za mało. Studni też.", "Perłę trzyma się blisko, a przyjaciół jeszcze bliżej."],
	&"switka": ["Policzyłam latarnie na porożu. Za każdym razem wychodzi inna liczba.", "Z tak wysoka widać jutro. Jest trochę za mgłą."],
	&"zgliszcz": ["Lubię siedzieć przy ogniu. On też kiedyś był lasem.", "Spłonąłem dwa razy. Do trzech razy sztuka, jak mówią."],
	&"velmo": ["Nie, nie widziałem Twojego zegarka. Ale jest dwadzieścia po.", "Sekret za sekret? Ty zaczynasz."],
	&"fulmi": ["Paczka dla Ciebie! A nie, to dla sąsiada. Znowu.", "Kolos idzie tak wolno, że zdążyłem obiec go trzy razy."],
	&"kettlo": ["Herbaty? Tylko nie podnoś pokrywki. Naprawdę.", "Ktoś postawił mnie wczoraj na palniku. Przeprosił. Długo przepraszał."],
	&"rootusk": ["Zasadziłem coś za domem. Jak zacznie gryźć, daj znać.", "Ta trawa rośnie na grzbiecie olbrzyma i nie narzeka. Ucz się od trawy."],
	&"umbrelle": ["Pogoda dopisuje. Mój cień jest innego zdania.", "Ukłoń się mojemu cieniowi, bo potem marudzi cały wieczór."],
	&"basalda": ["Dziś zupa lawowa. Próbujesz na własną odpowiedzialność!", "Kto nie zje, ten zmywa. Chochlę też."],
	&"rimvald": ["Cisza przed bitwą trwa krótko. Cisza po niej dłużej.", "Przy ognisku stoję z grzeczności."],
	&"glimra": ["Patrz, jak się mieni! Nie, nie ten. TEN!", "Jeden kryształ oddałam Feli. Nadal mi się śni."],
	&"tarkana": ["Ha! Stajesz ze mną na arenie, czy dalej tylko spacerujesz?", "Publiczność była wczoraj cudowna. Cała ósemka!"],
	&"sirrok": ["Tu nie ma piasssku. Ale kamienie są ciepłe, więc zossstaję.", "Ssspokojnie. Gdybym chciał ugryźć, nie mówiłbym dzień dobry."],
	&"ossandra": ["Zatańczysz? Kości nie powiedziały jeszcze ostatniego słowa.", "Zgubiłam gdzieś mały palec. Jeśli znajdziesz, nie graj nim w kości."],
	&"benthra": ["Akustyka na tym placu jest skandaliczna. Zaśpiewam mimo to.", "Cisza, proszę. Ćwiczę pauzę."],
	&"aurelin": ["To niebo prosi się o odrobinę zieleni. Zajmę się tym.", "Nie ruszaj się. Masz dziś wspaniałe światło na policzku."],
	&"morvane": ["Śniło Ci się coś dzisiaj? Nie musisz mówić. Byłem tam.", "Zgaś tę latarnię. Żartuję. Chyba."],
	&"mirello": ["Rozmawiasz ze mną czy z moim odbiciem? Ono jest lepiej ubrane.", "Brawa na wejście wystarczą. Kwiaty proszę do garderoby."],
	&"carmesine": ["Kolacja o północy. Przyjdź w czerwieni i bez latarni.", "Nietoperze Cię polubiły. To się nie zdarza dwa razy."],
	&"tidara": ["Brumbo chce popływać w fontannie. Nie ma fontanny? To robimy fontannę!", "Kolos to najwolniejsza fala, na jakiej stałam. Ale jaka wysoka!"],
}

static var _said: Dictionary[StringName, int] = {}


## The next thing they have to say.
static func next(id: StringName) -> String:
	var all: Array = LINES.get(id, ["…"])
	var at: int = _said.get(id, randi() % all.size())
	_said[id] = at + 1
	return Lang.t(all[at % all.size()])
