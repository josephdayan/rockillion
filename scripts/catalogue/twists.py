"""The twists asked about: which words each one looks for, in song titles, album titles and names of acts."""
import re

import themes as t
import words
from words import Twist, bag


def say(s):
    """The word itself and the forms of it: "party" also finds parties."""
    return Twist(bag(s))


class Starts:
    """A title that starts with one of these letters, leading article or not."""

    def __init__(self, letters):
        self.start = re.compile(rf"^(?:(?:the|a|an)\s+)?[^\w]*[{letters}]", re.I)

    def hit(self, name):
        return bool(self.start.search(name))


class Repeats:
    """A title in which a word comes back: "Louie Louie", "Sunday Bloody Sunday"."""

    def hit(self, name):
        w = Twist.TOKEN.findall(name.lower().replace("’", "'"))
        return len(set(w)) < len(w)


class Question:
    """A title that starts by asking."""

    def hit(self, name):
        w = Twist.TOKEN.findall(name.lower().replace("’", "'"))
        return bool(w) and w[0] in QUESTION


QUESTION = set(t.QUESTION)
ARMS = ["brothers in arms", "call to arms", "up in arms", "coat of arms", "arms race", "comrades in arms", "farewell to arms", "to arms"]

SONG = {
    **words.SONG,
    "royal": Twist(words.ROYALS, words.ROYAL_PARTS, words.ROYAL_ACTS, ends=False),
    "fire": Twist(t.FIRE_WORDS),
    "water": Twist(t.WATER),
    "storm": Twist(t.STORMY),
    "sun": Twist(t.SUN),
    "moon": Twist(t.SPACE),
    "night": Twist(t.NIGHT),
    "god": Twist(t.GODS),
    "monster": Twist(t.MONSTER),
    "kill": Twist(t.KILLING),
    "dance": Twist(t.DANCE),
    "vehicle": Twist(t.VEHICLE, also=r"\b(?:camper|chevy|tour|transit|white|blue|black|red|the|my|your|a) van\b(?! (?:halen|morrison|zandt|der|den|de)\b)|^van$"),
    "road": Twist(t.ROAD),
    "city": Twist((), phrases=t.CITY),
    "country": Twist(t.COUNTRY, phrases=t.COUNTRY_PHRASES),
    "girl": Twist(t.GIRL),
    "man": Twist(t.MAN),
    "home": Twist(t.HOME),
    "money": Twist(t.CASH),
    "clothes": Twist(t.CLOTHES, phrases=["bell bottom", "bell bottoms"]),
    "time": Twist(t.TIME),
    "dream": Twist(t.DREAM),
    "weapon": Twist(t.WEAPON, phrases=ARMS),
    "crazy": Twist(t.CRAZY),
    "run": Twist(t.RUN),
    "cry": Twist(t.CRY),
    "light": Twist(t.LIGHT),
    "man-name": Twist(t.MEN),
    "hello": Twist(t.HELLO, phrases=t.HELLO_P),
    "flower": Twist(t.FLOWER),
    "instrument": Twist(t.INSTRUMENT),
    "family": Twist(t.FAMILY),
    "drug": Twist(t.DRUG),
    "media": Twist(t.MEDIA),
    "compass": Twist(t.COMPASS),
    "metal": Twist(t.METAL),
    "building": Twist(t.BUILDING),
    "world": Twist(t.WORLD),
    "life": Twist(t.LIFE),
    "free": Twist(t.FREE),
    "baby": Twist(t.BABY),
    "blues": Twist(t.BLUES),
    "question": Question(),
    "repeat": Repeats(),
    "letter-j": Starts("j"),
    "letter-k": Starts("k"),
    "letter-v": Starts("v"),
    "letter-u": Starts("u"),
    "letter-qxz": Starts("qxz"),
    "alone": say("alone lonely lonesome loner loneliness lonelier loneliest lonesomest lonesome's"),
    "beautiful": say("beautiful beautifully beauty beauties beautify pretty prettier prettiest prettyface pretties"),
    "old-young": say("old older oldest oldies oldie olde young younger youngest youngster youngsters youngblood youth youthful"),
    "big-little": say("big bigger biggest biggie little littler littlest bigmouth"),
    "party": say("party parties partying partied partytime partying's afterparty"),
    "kiss": say("kiss kisses kissed kissing kissin kissin' kisser"),
    "smile": say("smile smiles smiled smiling smilin smilin' smiley laugh laughs laughed laughing laughin laughin' laughter laughable"),
    "forever": say("forever always never nevermore evermore neverland nevermind neverending"),
    "today": say("today today's tomorrow tomorrow's tomorrows yesterday yesterday's yesterdays"),
    "sweet": say("sweet sweeter sweetest sweets sweetness sweetheart sweethearts sweetie sweeties bittersweet sweetly sweeten sweetening"),
    "fool": say("fool fools fooled fooling foolin foolin' foolish foolproof foolishness april-fool tomfoolery fool's"),
    "wild": say("wild wilder wildest wildness wildcat wildcats wildfire wildflower wildflowers wildlife wildly wilderness"),
    "magic": say("magic magical magician magicians magick magically magia"),
    "break": say("break breaks breaking breakin breakin' broke broken breaker breakers breakdown breakdowns breakout breakaway breakthrough breakup breakable unbreakable unbroken outbreak heartbreak heartbreaks heartbreaker heartbreakers heartbreaking heartbroken daybreak jailbreak jailbreaker lawbreaker breakfast windbreaker brokenhearted breakthru breakneck firebreak"),
    "lost": say("lost lose loses losing losin losin' loser losers loss losses"),
    "stop": say("stop stops stopped stopping stoppin stoppin' stopper stoplight nonstop unstoppable showstopper doorstop stopwatch"),
    "soul": say("soul souls soulful soulless soulmate soulmates soulman"),
    "believe": say("believe believes believed believer believers believing believin believin' belief beliefs disbelief unbelievable unbeliever unbelievers unbelieving nonbeliever"),
    "good-bad": say("good goodness goodbye goodbyes goodnight goods goodtime goodtimes goodie goodies feelgood bad baddest badass badder badly badlands badman badge- badness baddy baddies"),
    "happy-sad": say("happy happier happiest happiness happily unhappy sad sadder saddest sadness sadly"),
    "hot-cold": say("hot hotter hottest hotshot hotrod hothouse hotwire hotwired hotline red-hot cold colder coldest coldblooded coldness coldhearted coldcock"),
    "fly": say("fly flies flying flyin flyin' flier flyer flew flown flight flights wing wings winged butterfly butterflies firefly fireflies dragonfly flyaway flyby flyover flightless gadfly flywheel"),
    "stone": say("stone stones stoned stoner stoners stony rollingstone brimstone tombstone tombstones cornerstone milestone milestones gemstone gemstones sandstone moonstone stonewall stonewalled stonehenge gravestone limestone headstone keystone whetstone millstone touchstone cobblestone cobblestones stonecutter stonecold bloodstone lodestone fieldstone firestone"),
    "high-low": say("high higher highest highs highway highways highlands highland highly highlife highlight highlights highschool sky-high skyhigh junior-high low lower lowest lowdown lowlife lowlifes lowlands lowland lowrider lows"),
    "song": say("song songs songbird songbirds songwriter songwriter's music musical musician musicians musicbox swansong folksong lovesong lovesongs plainsong birdsong battlesong singsong singalong- música musica musique musik"),
    "rain-man": None,
    "school": say("school schools schoolboy schoolboys schoolgirl schoolgirls schoolhouse schooldays schoolyard schoolbus schoolin' schooled schooling highschool preschool oldschool college colleges university teacher teachers teach teaches teaching teachin teacher's student students class classes classroom classmate classmates lesson lessons homework professor professors kindergarten graduate graduated graduation detention headmaster escuela escola école schule maestro- profesor professeur lehrer"),
}
del SONG["rain-man"]

COLOUR_NAME = bag("black")
ACT = {
    **words.ACT,
    "body": Twist(words.BODY, words.BODY_PARTS, bag("motorhead motörhead radiohead buckethead talking- portishead skinhead beefheart machinehead machine- blockheads crowbar lemonheads headless heartbreakers fishheads mudhead stereophonics- eyehategod facelift barefoot barenaked bareback backbone nosebleed earshot lipstick handsome- handsome bonehead bonehouse bonethugs skinny skinnerbox- skindred skinyard tonguetied cheekface")),
    "place": Twist(t.PLACE_ACT, phrases=set(t.CITY) | set(t.COUNTRY_PHRASES), extra=bag("europe asia berlin texas kansas america boston chicago alabama japan")),
    "weapon": Twist(t.WEAPON, also=r"\bb-?52", phrases=ARMS, extra=bag("sexpistols pistolas guns gunner megadeth-")),
    "death": Twist(t.DEATH, extra=bag("megadeth deathcab deathklok dethklok deafheaven- slaughterhouse deadsy deadmau5 deadboy deadeye")),
    "family": Twist(t.FAMILY, extra=bag("wolfmother mothers mudmother")),
    "religion": Twist(t.RELIGION, extra=bag("godsmack godflesh godhead angelfish angeldust churchill- deafheaven genesis judas eyehategod godspeed godless godsmacked faithless hellacopters helloween hellyeah helloween's hellogoodbye- hellzapoppin rotting-christ priestess heathen heathens inquisition")),
    "clothes": Twist(t.CLOTHES, extra=bag("whitesnake- bluejeans hatebreed- hatfield- bootsy- suede velvet")),
    "time": Twist(t.TIME_ACT, extra=bag("nightwish nightfall nightrage nightmares- sundays")),
    "space": Twist(t.SPACE + bag("sky skies"), extra=bag("starsailor starset starfish starcrawler starfucker starfuckers stargate stardust audioslave- moonspell moonsorrow moonbabies moonface planetshakers spacehog spiritualized- jawbreaker- starflyer starland starship")),
    "storm": Twist(t.WEATHER, extra=bag("rainer- thunderhead thundermother stormwitch stormzone hawkwind windhand windir windhand woodwind- skyclad thundercat rainbirds raindogs stormtroopers")),
    "and": Twist(bag("and & n 'n' 'n n' y und och et og ja"), also=r"&|\+|\band\b|\s'?n'?\s"),
    "girl": Twist(t.WOMAN, extra=bag("girlschool girlpool wolfmother girlfriendo ladytron ladyhawke ladysmith ladyfuzz- halestorm- motherlode- motherfucker- motherless- motherland-")),
    "man": Twist(t.MALE, extra=bag("manfred- mansun- manson- manowar manic- menswear menswear- mannequin- manchester- hoobastank- beastieboys stellastarr- walkmen boysetsfire boyzone boyhitscar menomena- madman northmen")),
    "vehicle": Twist(t.VEHICLE, also=r"\b(?:camper|chevy|tour|transit|white|blue|black|red|the|my|your|a) van\b(?! (?:halen|morrison|zandt|der|den|de)\b)|^van$", extra=bag("motorhead motörhead speedwagon motorpsycho motorcade shipping- motorcycles rollerskate rem- motor motors engine engines motocross")),
    "metal": Twist(t.METAL, extra=bag("metallica silverchair silverstein goldfinger goldfrapp silversun ironmonkey ironbridge- diamondhead metalium metalucifer steelheart steeleye steelwing goldrush leadbelly led-zeppelin")),
    "monster": Twist(t.MONSTER, extra=bag("lordi- gorgon gwar- draconian dragonforce dragonland wolfsheim- witchfinder witchfynde witchrider witchsorrow ghostland ghosteen wolfmother- helloween- ghoulies munsters spook gigantic- monstertruck")),
    "water": Twist(t.WATER, extra=bag("wavves oceansize seahorses seaweed oasis- riverdogs riverdales clearwater waterboys waterparks waterboy coldwater beachwood beachheads swampers")),
    "fire": Twist(t.FIRE, extra=bag("firehose firewind firehouse flamin' burnside- flaming ash ashes")),
    "building": Twist(t.BUILDING + t.HOME + bag("room rooms hotel motel tower towers castle castles church temple cathedral palace prison jail barn cabin cottage cellar attic basement garage kitchen bathroom bedroom ballroom hall- halls bridge bridges arch- factory factories theater theatre theatres museum library school- station stations casa casas maison haus neubauten building buildings mansion villa chapel inn- tavern saloon bar- store shop café cafe asylum hospital fort- fortress citadel bunker apartment apartments shack shed- tent stairs stairway staircase steps balcony porch"), extra=bag("silverchair- bauhaus wallflowers wallows- treehouse roomful homegrown temples castles")),
    "instrument": Twist(t.INSTRUMENT, extra=bag("drums guitarwolf violent- harpers- hornets-")),
    "nature": Twist(t.FLOWER, extra=bag("treepeople rosetta- mudhoney- screaming- wallflowers rosebuds woods wood woodstock- gardener ivy")),
    "light": Twist(t.LIGHT + bag("shadow shadows bright shine shining shiny glow lamp lamps lantern lanterns candle candles bulb lux luz luce licht sombra ombre dim gloom"), extra=bag("darkthrone darkest darkwater- lightspeed- skylights")),
    "medicine": Twist(t.DRUG + bag("cure cures sick sickness ill- illness disease diseases virus viruses infection plague fever cancer poison poisoned poisonous toxic toxin venom anthrax cholera leprosy tumor tumour flu influenza epidemic pandemic allergy bleeding- infected infectious malaria rabies scurvy syndrome symptoms trauma wound wounds wounded amputation anemia migraine insomnia paralysis psychosis schizophrenia schizo epilepsy bacteria germ germs antibodies bandage bandages healing healer health patient patients stereophonics- pharmacist")),
    "job": Twist(bag("police policeman cop cops sheriff sheriffs detective detectives doctor doctors nurse nurses surgeon dentist teacher teachers professor professors student- preacher preachers priest priests pastor bishop pope judge judges lawyer lawyers attorney president presidents senator minister ministers mayor governor king- soldier soldiers captain general generals major- sergeant colonel admiral lieutenant sailor sailors pirate- pilot pilots driver drivers trucker truckers mechanic mechanics engineer engineers architect architects builder builders carpenter carpenters mason masons plumber electrician painter painters artist artists sculptor writer writers author authors poet poets journalist editor actor actors actress dancer dancers singer singers drummer drummers musician musicians conductor conductors dj djs clown clowns magician magicians juggler acrobat acrobats butcher butchers baker bakers cook cooks chef chefs waiter waitress waitresses barber barbers tailor tailors shoemaker blacksmith miner miners farmer farmers fisherman fishermen hunter hunters shepherd shepherds cowboy cowboys gardener gardeners florist postman mailman milkman fireman firemen garbageman undertaker undertakers gravedigger executioner hangman assassin assassins spy spies agent agents scientist scientists chemist astronaut astronauts cosmonaut cosmonauts secretary clerk clerks banker bankers accountant salesman merchant merchants trader traders maid maids butler servant servants nanny babysitter model models photographer photographers janitor librarian librarians referee boxer boxers wrestler wrestlers jockey racer racers knight- guard guards bodyguard watchman gunman gunslinger mercenary mercenaries bandmaster- fixer smith- walkmen carter- tanner weaver weavers potter- miller- cooper- shipbuilder lumberjack lumberjacks logger welder plumbers policia médico mineros vendedor drivers' barkeep bartender bouncer courier dealer dealers operator operators director directors inspector commander producers producer workers worker"), extra=bag("wolfmother- maidens-")),
    "crazy": Twist(t.CRAZY + bag("lunatic lunatics lunacy maniac maniacs manic psycho psychos psychotic psychosis psychopath psychopaths lunatica loco locos loca nuts- deranged demented dementia berserk berserker cuckoo- bonkers wacko wacky whacko nutty screwball bedlam delirium delirious deranged hysteria hysterics freak freaks freaky"), extra=bag("madrugada- maddox-")),
    "size": Twist(bag("big bigger biggest little littlest small smaller smallest tiny huge giant giants gigantic great- grand- large- massive mini minor- major- tall- short- mighty- enormous colossal colossus mega micro grande pequeno pequeña grandes gran petit petite groß klein kleine large"), extra=bag("minuteman-")),
}
ACT["and"].words.clear()

# starting letters for acts
ACT_LETTERS = {"j": "J", "k": "K", "v": "V", "xyz": "X, Y or Z", "q": "Q", "o": "O", "u": "U", "i": "I", "n": "N", "e": "E", "w": "W", "l": "L"}

ALBUM = {**SONG, "death": Twist(t.DEATH), "love": say("love loves loved lover lovers loving lovin lovin' lovely loveless lovesick lovers' amor amore amour liebe beloved"), "home": Twist(t.HOME), "metal": Twist(t.METAL, extra=["metallica"])}

_word = {}
_slow = []
for _k, _t in SONG.items():
    if type(_t) is Twist:
        for _w in _t.words:
            _word.setdefault(_w, []).append(_k)
        if _t.parts or _t.also or _t.phrases:
            _slow.append((_k, _t))
    else:
        _slow.append((_k, _t))


def twists_of(title):
    """Every song twist a title fits: the same answer as asking each one, but quick enough for all of MusicBrainz."""
    found = set()
    for w in Twist.TOKEN.findall(title.lower().replace("’", "'")):
        found.update(_word.get(w, ()))
        if w.endswith("'s"):
            found.update(_word.get(w[:-2], ()))
    return list(found) + [k for k, x in _slow if k not in found and x.hit(title)]
