"""Word lists behind the twists ("…with an animal in its name"). Matching ignores case and accents."""
import re

def bag(s):
    return [w for w in s.split() if w]

COLOURS = bag("""colour colours color colors coloured colored black white red blue green yellow orange purple pink brown grey gray gold golden silver violet crimson scarlet indigo
turquoise teal magenta maroon navy ivory ebony amber beige tan lavender lilac mauve cyan ruby emerald sapphire bronze copper burgundy vermilion
vermillion fuchsia khaki ochre aqua jade auburn blond blonde brunette rust cobalt azure cerulean chartreuse umber sepia olive peach plum cherry rose
blackened blackest blacker whiter whitest redder bluer greener greenest reddest bluest blues reds greens whites blacks browns golds pinks purples
hazel charcoal cream mahogany russet saffron ultraviolet blueish reddish greenish coral salmon mustard mint rojo roja negro negra negros negras blanco
blanca blancos blancas azul azules verde verdes amarillo amarilla dorado dorada plata gris rosa morado preto preta pretos pretas branco branca brancos vermelho vermelha
vermelhos amarelo amarela dourado roxo cinza noir noire noirs noires blanc blanche rouge rouges bleu bleue bleus vert verte verts jaune jaunes argent schwarz
schwarze schwarzer schwarzes schwarzen weiss weiße weisse weißes rot rote roter roten rotes blau blaue blauer blauen grün grüne grau graue silber gelb gelbe nero
nera bianco bianca rosso rossa rossi azzurro giallo svart svarta svarte rød röd blå vit grön zwart rood blauw wit groen groene""")
# also as the first or last part of one word: Whitesnake, Blackfoot, Evergreen
COLOUR_PARTS = bag("black white green blue purple yellow orange silver crimson scarlet")
COLOUR_ACTS = bag("""redd redbone redgum redhead redman redemption- goldfrapp goldfinger goldie goldrush goldenhorse pinkerton pinkshinyultrablast pinkish greyhound greyhaven graveyard-
greyhoundz evergrey redwood redwoods goldspot marigold goldblade goldheart greyboy""")

ANIMALS = bag("""piggy piggies doggy doggie doggies birdies foxey pussycat pussycats albatross bicho bichos leãozinho leãozinhos ladybug ladybird cockatoo impala impalas rex tyrannosaurus budgie budgies birdie rato ratos ornitorrinco sapo sapos coruja boi vaca vacas vache vaches cochon poisson poissons animal animals beast beasts ant ants ape apes monkey monkeys gorilla gorillas chimp chimps chimpanzee orangutan baboon baboons lemur bat bats bear
bears beaver beavers bee bees bumblebee wasp wasps hornet hornets beetle beetles bird birds blackbird bluebird boar bison buffalo buffaloes bug bugs bull bulls bulldog bulldogs
butterfly butterflies camel camels canary cat cats kitten kittens kitty caterpillar catfish cattle cheetah cheetahs chicken chickens chick chicks cobra cobras cock cockroach
cockroaches roach roaches cow cows coyote coyotes crab crabs crane cranes cricket crickets crocodile crocodiles alligator alligators gator crow crows cuckoo deer doe stag stags
elk moose dinosaur dinosaurs dino raptor mammoth mastodon dog dogs dogg doggs hound hounds puppy puppies pup pups dolphin dolphins donkey donkeys mule mules dove doves dragonfly
duck ducks ducky eagle eagles eel eels elephant elephants falcon falcons ferret finch fish fishes flamingo flamingos flamingoes flea fleas flies firefly fireflies fox foxes foxy frog frogs toad
toads gecko gazelle giraffe giraffes gnu goat goats goose geese grasshopper grizzly gull gulls seagull seagulls hamster hare hares hawk hawks hedgehog hedgehogs hen heron herons hippo hippos
hippopotamus hog hogs horse horses hummingbird hyena hyenas iguana iguanas insect insects jackal jackals jaguar jaguars jay jellyfish kangaroo kangaroos kestrel kingfisher koala lamb lambs lark leech leeches
leopard leopards lion lions lioness lizard lizards llama lobster lobsters locust locusts louse lice lynx macaw magpie magpies mantis mink mole moles mongoose monster- mosquito mosquitos mosquitoes moth moths mouse
mice mustang mustangs narwhal newt newts nightingale octopus octopuses opossum possum ostrich otter otters owl owls ox oxen oyster oysters panda pandas panther panthers parrot parrots peacock peacocks pelican pelicans
penguin penguins pig pigs piglet pigeon pigeons piranha pony ponies porcupine porcupines pheasant quail rabbit rabbits bunny bunnies bunnymen raccoon ram rams rat rats rattlesnake rattlesnakes raven ravens reindeer reptile
reptiles rhino rhinos rhinoceros rooster roosters salamander salamanders salmon sardine scorpion scorpions seahorse seahorses seal seals shark sharks sheep shrew shrimp skunk skunks sloth sloths slug slugs snail
snails snake snakes serpent serpents viper vipers python pythons adder rattler sparrow sparrows spider spiders tarantula squid squids squirrel squirrels starfish starling starlings stallion stallions steer stork swallow
swallows swan swans swine tiger tigers tortoise trout tuna turkey turtle turtles termite termites ticks turtledove unicorn unicorns dragon dragons phoenix griffin vulture vultures walrus warthog weasel weasels whale whales
wildebeest wolf wolves wolverine wolverines werewolf werewolves wombat wombats woodpecker worm worms yak yeti zebra zebras cub cubs hound mutt mutts mongrel mongrels poodle poodles chihuahua terrier terriers rottweiler hyaena
armadillo badger badgers barracuda barracudas centipede chameleon chameleons chinchilla cicada cicadas clam cod condor condors cougar cougars puma pumas critter critters creature creatures dodo dodos emu gibbon lobo lobos gato
gatos gata perro perros tigre tigres toro toros toreros- caballo caballos pájaro pajaro pájaros león leon- leones oso osos rata ratas ratones ratón pez peces cuervo cuervos aguila águila águilas mosca moscas lagarto serpiente víbora pantera
panteras cavalo cavalos cachorro cachorros gato macaco macacos urubu pato patos porco porcos leão leões loup loups chien chiens chat chats cheval chevaux oiseau oiseaux wolfe hund hunde katze katzen vogel vögel pferd pferde bär affe
affen ratte ratten varg ulv ulver hest ravn krähe adler falke löwe fuchs hase""")
ANIMAL_PARTS = bag("wolf wolves snake snakes bird birds horse horses tiger monkey monkeys spider dogs hounds hound fish hawk hawks crow bull")
ANIMAL_START = bag("dragon goat rabbit raven oyster swan panther cobra viper zebra penguin pigeon eagle falcon buffalo wasp hornet")
ANIMAL_ACTS = bag("""tygers wasp foxygen foxboro pigface housemartins deadmau5 ravenous- ravenously- dragonfruit- beatles byrds monkees leppard phish gorillaz ratt lyger bulldozer- wolfmother beastie beasties beastmaster shihad- cowboy cowboys steppenwolf turtlenecked puddle- eels foals finntroll- ratdog hoobastank-
sleater- jellyfish mudhoney- bullet- bullets- dogma- crowded- crowd- crowds- crowley- crown- crowns- crowbar- crowned- crowning- hogwash- fishbone fisher- monkeywrench pantera swans buffalo dogstar mew- hawklords hawkwind wolfsheim fishmans""")

THE_FLY = r"\b(?:the|a|spanish|human) fly\b|^fly$|\bw\.a\.s\.p\b"  # the insect, not the verb

NUMBERS = bag("""zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy
eighty ninety hundred hundreds thousand thousands million millions billion trillion dozen dozens first second third fourth fifth sixth seventh eighth ninth tenth eleventh thirteenth twentieth hundredth once twice thrice double
triple triplets half nil sixes sevens uno dos tres cuatro cinco seis siete ocho nueve diez once doce trece veinte treinta cien ciento dois duas três quatro oito nove dez vinte deux trois quatre cinq sept huit neuf
dix cent mille eins zwei drei vier fünf sechs sieben acht neun zehn zwölf hundert tausend ii iii iv vii viii ix xi xii xiii xiv xv xvi xx xxx""")
NUMBER_PARTS = bag("seven eleven hundred thousand")
NUMBER_ACTS = bag("threes twos quadruple matchbox- u2 mxpx- seventeen onerepublic oneida- twentyone blink- everclear- tool- twothirds")

FOODS = bag(""" cerveja cervejas feijoada alcohol truffle truffles jellÿ food foods bread toast bun buns burger burgers hamburger hamburgers cheeseburger bacon ham beef steak steaks pork meat meats meatloaf meatball meatballs sausage sausages hotdog hotdogs jerky ribs egg eggs omelette
omelet pancake pancakes waffle waffles cereal oatmeal porridge honey jam jelly marmalade butter margarine cheese cheddar brie mozzarella cream milk buttermilk yogurt yoghurt chocolate chocolates cocoa candy candies lollipop lollipops bubblegum
gum sugar sweets syrup molasses caramel toffee fudge cookie cookies biscuit biscuits cracker crackers cake cakes cupcake cupcakes muffin muffins brownie brownies pie pies tart tarts pastry donut donuts doughnut doughnuts icecream popsicle
pudding custard trifle fruit fruits apple apples banana bananas orange oranges lemon lemons lime limes grape grapes grapefruit cherry cherries strawberry strawberries raspberry raspberries blueberry blueberries blackberry blackberries
cranberry cranberries berry berries peach peaches pear pears plum plums prune prunes apricot apricots mango mangoes mangos papaya pineapple pineapples coconut coconuts melon melons watermelon watermelons kiwi fig figs date- olive olives
tangerine tangerines mandarin avocado tomato tomatoes potato potatoes spud spuds onion onions garlic carrot carrots cabbage cabbages lettuce spinach broccoli cauliflower celery cucumber cucumbers pickle pickles pepper peppers chili chilli
chile chilies jalapeno corn popcorn bean beans pea peas lentil lentils mushroom mushrooms pumpkin pumpkins squash turnip turnips radish beet beets beetroot rhubarb artichoke asparagus eggplant aubergine rice noodle noodles ramen
spaghetti pasta macaroni ravioli lasagna pizza pizzas taco tacos burrito burritos nacho nachos salsa guacamole tortilla enchilada tamale curry sushi soup soups stew broth chowder gravy sauce ketchup mustard mayonnaise mayo vinegar salt salty salted
spice spices spicy cinnamon ginger vanilla mint peppermint peppermints spearmint nutmeg basil rosemary parsley sage- thyme cloves licorice liquorice peanut peanuts nut nuts almond almonds walnut walnuts cashew pistachio hazelnut chestnut chestnuts acorn
sandwich sandwiches salad salads fries chips pretzel pretzels popcorns gelatin jello marshmallow marshmallows pop- soda sodapop cola coke lemonade juice juices smoothie milkshake shake- coffee espresso cappuccino latte mocha tea teas teacup- beer beers ale ales lager
stout cider wine wines champagne whiskey whisky bourbon rum gin vodka tequila brandy cognac absinthe moonshine liquor liqueur mead cocktail cocktails martini margarita mojito sangria sake booze breakfast lunch dinner supper brunch snack snacks dessert feast
buffet chicken turkey tuna salmon lobster shrimp oyster oysters sardines anchovies caviar fishfingers tofu falafel hummus kebab kimchi dumpling dumplings vindaloo sauerkraut bratwurst schnitzel pan- pão arroz frijoles frijol café cafe cerveza vino
queso leche azúcar azucar miel limón limon naranja manzana chocolat fromage vin pain- bier kaffee käse brot wurst schnaps zucker cachaça feijão feijoada paçoca açúcar""")
FOOD_PARTS = bag("cheese butter sugar honey pepper berry candy cake cookie")
NOT_FOOD = bag("butterfly- butterflies- honeymoon- honeymoons- honeymooner- honeymooners- buttercup-")
FOOD_ACTS = NOT_FOOD + bag("lemonheads beefheart cream wheatus korn buckcherry smashing- bowling- jellyfish mudhoney honeyblood honeycrack honeydrippers beerbongs coffeehouse")

ROYALS = bag("""barão barões king kings queen queens prince princes princess princesses emperor emperors empress duke dukes duchess duchesses baron barons baroness earl earls count- countess lord lords lady ladies- knight knights sir royal royals royale royalty
regal reign- majesty majesties highness monarch monarchs sultan sultans sultana sheik sheikh shah czar tsar tsarina kaiser pharaoh pharaohs pharoah pharoahs rajah raja maharaja maharajah caliph khan viscount marquis marquess marquee- crown crowns crowned
kingdom kingdoms noble nobles nobility aristocrat aristocrats dynasty throne thrones rey reyes reina reinas príncipe principe principes príncipes rei reis rainha princesa conde roi rois reine könig könige königin prinz prinzen kung kong- konge graf caesar cesar kingsmen""")
ROYAL_PARTS = bag("king queen lord knight royal")
ROYAL_ACTS = bag("elvenking goatking sunking rainking queensryche kingston kingston- kingmaker kinks- viking- vikings-")

BODY = bag("""body bodies head heads face faces eye eyes ear ears nose noses mouth mouths lip lips tongue tongues tooth teeth chin cheek cheeks neck necks throat throats shoulder shoulders arm arms elbow elbows wrist wrists hand hands fist fists finger fingers thumb thumbs
fingernail fingernails knuckle knuckles palm palms nail nails chest chests breast breasts back- belly bellies stomach stomachs waist hip hips butt ass asses bum buttocks leg legs thigh thighs knee knees shin ankle ankles foot feet toe toes heel heels hair hairs beard
beards moustache mustache skin skins bone bones skull skulls spine spines rib ribs brain brains heart hearts lung lungs liver livers kidney kidneys blood vein veins artery arteries muscle muscles nerve nerves skeleton skeletons flesh womb wombs eyelid eyelids eyebrow eyelash eyelashes lash lashes forehead
corazón corazon ojos ojo mano manos cabeza sangre piel boca cara pies pie- coração mão mãos olhos olho cabeça sangue pele coeur yeux main- mains tête sang- herz augen auge hand hände kopf blut haut heartbeat heartbreak heartbreaker heartbreaking heartache heartaches heartless eyed haired headed hearted handed faced legged skinned blooded blooded footed fingertips fingertip toenail backbone jawbone jaw jaws""")
BODY_PARTS = bag("heart")

CALENDAR = bag("""sexta segunda monday mondays tuesday tuesdays wednesday wednesdays thursday thursdays friday fridays saturday saturdays sunday sundays january february april june july august september october november december spring summer summers summertime autumn winter winters wintertime
springtime summer's winter's weekend- lunes martes miércoles jueves viernes sábado domingo enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre verano invierno otoño primavera janeiro fevereiro março maio junho julho setembro outubro novembro
dezembro verão inverno outono montag dienstag mittwoch donnerstag freitag samstag sonntag januar februar juni juli oktober dezember sommer herbst frühling winterzeit lundi mardi mercredi jeudi vendredi samedi dimanche janvier février avril juin juillet août septembre octobre novembre décembre
été hiver automne printemps""")
MARCH_MAY = r"(?:\bin (?:march|may)\b|\b(?:march|may) (?:\d+|(?:the )?(?:first|\d+(?:st|nd|rd|th)))\b|\bfirst of may\b|\bmonth of may\b|\bqueen of the may\b|\b\d+(?:st|nd|rd|th)? of (?:may|march)\b)"

ROCK_WORDS = bag("roque rock rocks rocked rocker rockers rockin rocking rockabilly rockaway rock'n'roll rockn rocknroll punkrock hardrock rockstar rockstars rockaholic")

WOMEN = bag("""lulu windy valleri sharona aubrey abby abigail ada adela adele adelaide adriana adrienne agatha agnes aileen aisha alana alejandra alessandra alexa alexandra alexis alice alicia alina alison allison alma althea alyssa amanda amber amelia amy ana anabelle anastasia andrea angela angelica angelina angeline
angie anita anja anna annabel annabelle anne annette annie antoinette antonia apollonia april ariel arlene ashley astrid athena audrey aurora ava barbara barbarella beatrice beatriz becky belinda bella bernadette bertha beryl bess bessie beth betsy bettie betty beverly bianca billie blanche bobbie
bonnie brandi brandy brenda bridget brigitte britney brittany caitlin camila camilla candace candice candida candy cara carla carly carmela carmelita carmen carol carola carole carolina caroline carolyn carrie cassandra cassie cassidy catalina caterina catherine cathy cecilia celeste celia celine chantal
charlene charlotte charlotte's chelsea cheryl chloe chloë chrissie christie christina christine cindy claire clara clarice clarissa claudette claudia clementine cleo cleopatra colette colleen connie constance cora cordelia corinna corinne corrina cristina cynthia daisy dana danielle daniela daphne darlene dawn
deanna deanne debbie deborah debora debra dee deirdre delia delilah della denise desiree destiny diana diane dianne dina dinah dolly dolores dominique donna dora doreen doris dorothea dorothy ebony edie edith edna eileen elaine eleanor electra elena eleonora elisa elisabeth elise eliza elizabeth ella
elle ellen ellie eloise elsa elsie elvira emily emilia emma enid erica erika erin esmeralda esperanza estelle esther ethel etta eugenia eunice eva evangeline eve evelyn faith fatima fay faye felicia felicity fernanda fiona flora florence frances francesca francine francoise frankie freda frieda gabriela gabrielle
gail genevieve georgia georgie georgina geraldine germaine gertrude gigi gilda gina ginger ginny giovanna gisele gladys glenda gloria grace gracie greta gretchen gretel guinevere gwen gwendolyn hannah harriet hazel heather heidi helen helena helene helga henrietta hermione hilary hilda holly hope ida ilona ilse
imogen ines ingrid irene iris irma isabel isabella isabelle isadora isis isobel ivy jackie jacqueline jade jamie jan jane janet janice janie janine janis jasmine jean jeanette jeanie jeanine jeannie jemima jen jenna jennie jennifer jenny jeraldine jess jesse- jessica jessie jezebel jill jillian jo joan joana joanna joanne
jocelyn jodi jodie jody johanna jolene josephine josie joy joyce juana juanita judith judy julia juliana julianne julie juliet juliette june justine kaitlyn kara karen karin karina karla kate katerina katherine kathleen kathryn kathy katie katja katrina katy kay kayla kayleigh keira kelly kendra kerry kim kimberley
kimberly kirsten kitty kristen kristin kristina krystal lana lara larissa laura lauren laurie laverne lavinia layla lea leah leanne leila lena leonora leslie leticia libby lila lili lilian lilith lillian lily linda lindsay lindsey lisa liv liz liza lizzie lizzy lois lola lolita lorelei lorena loretta lori lorna lorraine lottie lotte lou louisa
louise luana lucia lucille lucinda lucretia lucy luisa luna lydia lyla lynette lynn mabel mabellene maybellene maybelline mable madeleine madeline madge madonna mae magdalena magdalene maggie magnolia mandy marcella marcia margaret margarita margaux marge margie margo margot marguerite maria mariah mariana marianne maribel marie mariel
marietta marilyn marina marion marisa marissa marjorie marlena marlene marnie marsha marta martha martina mary maryann matilda maud maude maureen mavis maxine meg megan melanie melinda melissa melody mercedes meredith mia michelle michele mildred millicent millie mimi mina minerva minnie miranda miriam misty mitzi moira molly mona monica monique
morgana muriel myra myrtle nadia nadine nana- nancy naomi natalia natalie natasha nell nellie nelly nettie nichole nicole nicolette nico nikita nikki nina noelle nora noreen norma octavia odette olga olive olivia ophelia paige pam pamela pandora patience patricia patsy patti patty paula pauline pearl peg peggy penelope penny persephone petra petunia
philomena phoebe phyllis polly pollyanna portia priscilla prudence rachel raquel ramona rebecca regina renata renee renée rhiannon rhoda rhonda rita roberta robin- rochelle ronda rosa rosalie rosalind rosalinda rosaline rosalita rosalyn rosamund rosanna rosanne rose roseanne rosemarie rosemary rosetta rosie rosy roxana roxanna roxanne roxy ruby ruth
sabrina sadie sally salome samantha sandra sandy sara sarah sasha saskia savannah scarlett selena selene selma serena shannon sharon shauna sheba sheena sheila shelby shelley shelly sherry sheryl shirley sidney- sierra silvia simone siobhan sofia solange sonia sonja sonya sophia sophie stacey stacie stacy stella stephanie sue susan susanna susannah
susanne susie suzanne suzette suzi suzie suzy svetlana sybil sylvia sylvie tabitha tamara tammy tania tanya tara tasha tatiana tess tessa thelma theodora theresa therese tiffany tina toni tracey traci tracie tracy tricia trina trisha trixie trudy ursula valentina valeria valerie vanessa velma vera verity veronica veronika veronique vicki vickie vicky victoria viola
violet violetta virginia vivian vivienne wanda wendy whitney wilhelmina wilma winifred winona xanadu- xena yolanda yoko yvette yvonne zelda zoe zoey zoë zora angelita teresa lucía inés mónica verónica maría josefina consuelo guadalupe lupita soledad ximena yesenia iracema gabi anitta- bete- luzia lígia ana júlia juliana beatriz angélica
aurélie amélie hélène mélanie océane aline natacha svetlana olga tatyana katyusha- erzsébet- ingeborg lili marlene- anneliese ulrike sabine monika renate uschi heike kerstin silke""")


class Twist:
    """Whether a name holds one of the words: on its own, or (for `parts`) as the start or end of a longer one."""

    TOKEN = re.compile(r"[^\W_]+(?:['’][^\W_]+)*")

    def __init__(self, words, parts=(), extra=(), also=None, ends=True, start=(), phrases=()):
        keep = lambda ws: {w for w in ws if not w.endswith("-")}
        self.words = keep(words) | keep(extra)
        self.parts = tuple(keep(parts))
        self.ends = self.parts if ends else ()
        self.parts += tuple(start)
        self.never = {w[:-1] for w in extra if w.endswith("-")}
        self.also = re.compile(also, re.I) if also else None
        self.phrases = {p for p in phrases if " " in p}
        self.words |= {p for p in phrases if " " not in p}

    def hit(self, name):
        tokens = self.TOKEN.findall(name.lower().replace("’", "'"))
        if self.phrases and any(" ".join(tokens[i:j]) in self.phrases for i in range(len(tokens) - 1) for j in range(i + 2, min(i + 5, len(tokens) + 1))):
            return True
        for t in tokens:
            if t in self.words or (t.endswith("'s") and t[:-2] in self.words):
                return True
            if self.parts and t not in self.never and (t.startswith(self.parts) or (self.ends and t.endswith(self.ends))):
                return True
        return bool(self.also and self.also.search(name))


SONG = {
    "woman": Twist(WOMEN),
    "colour": Twist(COLOURS, COLOUR_PARTS),
    "number": Twist(NUMBERS, NUMBER_PARTS, also=r"\d|\b(?:vol\.?|part|pt\.?|illusion|chapter|book|act) I\b"),
    "calendar": Twist(CALENDAR, also=MARCH_MAY),
    "animal": Twist(ANIMALS, ANIMAL_PARTS, start=ANIMAL_START, also=THE_FLY, extra=[w for w in ANIMAL_ACTS if w.endswith("-")]),
    "body": Twist(BODY, BODY_PARTS, also=r"\b(?:my|your|his|her) back$"),
    "food": Twist(FOODS, FOOD_PARTS, NOT_FOOD),
    "rock": Twist(ROCK_WORDS),
}
ACT = {
    "colour": Twist(COLOURS, COLOUR_PARTS, COLOUR_ACTS),
    "number": Twist(NUMBERS, NUMBER_PARTS, NUMBER_ACTS, also=r"\d|\b(?:vol\.?|part|pt\.?|illusion|chapter|book|act) I\b"),
    "animal": Twist(ANIMALS, ANIMAL_PARTS, ANIMAL_ACTS, start=ANIMAL_START, also=THE_FLY),
    "food": Twist(FOODS, FOOD_PARTS, FOOD_ACTS),
    "royal": Twist(ROYALS, ROYAL_PARTS, ROYAL_ACTS, ends=False),  # "talking" is not a king
}
