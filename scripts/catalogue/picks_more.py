"""More choices made by hand: the answers everybody gives first, and the Rockillion answer (see picks.py)."""


def table(text):
    out = {}
    for line in text.strip().split("\n"):
        id, names = line.split(": ", 1)
        assert id not in out, id
        out[id] = [x.strip() for x in names.split(" | ")]
    return out


ONE = table("""
by-stones: (I Can't Get No) Satisfaction | Paint It Black | Sympathy for the Devil | Gimme Shelter | Angie | Start Me Up | Brown Sugar | Wild Horses
by-elvis: Jailhouse Rock | Hound Dog | Heartbreak Hotel | Suspicious Minds | Can't Help Falling in Love | Love Me Tender | Blue Suede Shoes | Always on My Mind
by-who: My Generation | Baba O'Riley | Behind Blue Eyes | Won't Get Fooled Again | Pinball Wizard | Who Are You
by-kinks: You Really Got Me | Lola | Waterloo Sunset | All Day and All of the Night | Sunny Afternoon
by-doors: Light My Fire | Riders on the Storm | Break On Through | People Are Strange | The End | Hello, I Love You | Roadhouse Blues
by-beach-boys: Good Vibrations | Surfin' U.S.A. | God Only Knows | Wouldn't It Be Nice | California Girls | Kokomo | I Get Around | Barbara Ann
by-ccr: Have You Ever Seen the Rain? | Fortunate Son | Bad Moon Rising | Proud Mary | Down on the Corner | Green River
by-fleetwood-mac: Dreams | Go Your Own Way | The Chain | Everywhere | Landslide | Don't Stop | Rhiannon | Little Lies
by-black-sabbath: Paranoid | Iron Man | War Pigs | Black Sabbath | N.I.B. | Children of the Grave
by-deep-purple: Smoke on the Water | Highway Star | Black Night | Child in Time | Hush | Burn | Perfect Strangers
by-iron-maiden: The Trooper | The Number of the Beast | Run to the Hills | Fear of the Dark | Hallowed Be Thy Name | Aces High
by-judas-priest: Breaking the Law | Painkiller | Living After Midnight | You've Got Another Thing Comin' | Hell Bent for Leather
by-aerosmith: I Don't Want to Miss a Thing | Dream On | Crazy | Walk This Way | Cryin' | Sweet Emotion | Janie's Got a Gun
by-kiss: Rock and Roll All Nite | I Was Made for Lovin' You | Detroit Rock City | Beth | Love Gun
by-van-halen: Jump | Panama | Eruption | Hot for Teacher | Runnin' With the Devil | Ain't Talkin' 'bout Love | You Really Got Me
by-bon-jovi: Livin' on a Prayer | It's My Life | You Give Love a Bad Name | Always | Wanted Dead or Alive | Bed of Roses
by-nirvana: Smells Like Teen Spirit | Come as You Are | Heart-Shaped Box | Lithium | In Bloom | About a Girl | All Apologies
by-pearl-jam: Alive | Even Flow | Jeremy | Black | Better Man | Daughter | Last Kiss
by-foo-fighters: Everlong | Best of You | The Pretender | Learn to Fly | My Hero | Times Like These | All My Life
by-chili-peppers: Under the Bridge | Californication | Otherside | Scar Tissue | Can't Stop | By the Way | Give It Away | Snow
by-radiohead: Creep | Karma Police | No Surprises | Paranoid Android | High and Dry | Fake Plastic Trees
by-oasis: Wonderwall | Don't Look Back in Anger | Champagne Supernova | Live Forever | Supersonic | Stand by Me
by-blur: Song 2 | Girls & Boys | Parklife | Country House | Coffee & TV | Tender
by-u2: With or Without You | One | Sunday Bloody Sunday | Beautiful Day | I Still Haven't Found What I'm Looking For | Where the Streets Have No Name | Vertigo
by-rem: Losing My Religion | Everybody Hurts | Man on the Moon | Shiny Happy People | It's the End of the World as We Know It | The One I Love
by-green-day: Basket Case | American Idiot | Boulevard of Broken Dreams | Wake Me Up When September Ends | Good Riddance (Time of Your Life) | When I Come Around | Holiday
by-coldplay: Yellow | Viva la Vida | The Scientist | Fix You | Clocks | Paradise | A Sky Full of Stars | Something Just Like This
by-muse: Uprising | Supermassive Black Hole | Starlight | Time Is Running Out | Hysteria | Knights of Cydonia | Plug In Baby
by-arctic-monkeys: Do I Wanna Know? | I Bet You Look Good on the Dancefloor | R U Mine? | Why'd You Only Call Me When You're High? | 505 | Fluorescent Adolescent | I Wanna Be Yours
by-strokes: Last Nite | Reptilia | Someday | You Only Live Once | Hard to Explain | The Adults Are Talking
by-killers: Mr. Brightside | Somebody Told Me | Human | When You Were Young | All These Things That I've Done | Read My Mind
by-white-stripes: Seven Nation Army | Fell in Love With a Girl | Blue Orchid | Icky Thump | The Hardest Button to Button
by-clash: London Calling | Should I Stay or Should I Go | Rock the Casbah | Train in Vain | I Fought the Law | White Riot
by-ramones: Blitzkrieg Bop | I Wanna Be Sedated | Sheena Is a Punk Rocker | Pet Sematary | Rockaway Beach | Rock 'n' Roll High School
by-cure: Friday I'm in Love | Boys Don't Cry | Just Like Heaven | Lovesong | Close to Me | Lullaby | A Forest
by-smiths: There Is a Light That Never Goes Out | This Charming Man | How Soon Is Now? | Bigmouth Strikes Again | Heaven Knows I'm Miserable Now
by-police: Every Breath You Take | Roxanne | Message in a Bottle | Every Little Thing She Does Is Magic | Don't Stand So Close to Me | Walking on the Moon
by-depeche-mode: Enjoy the Silence | Personal Jesus | Just Can't Get Enough | Never Let Me Down Again | People Are People | Policy of Truth
by-genesis: Invisible Touch | Land of Confusion | I Can't Dance | That's All | Follow You Follow Me | Mama
by-rush: Tom Sawyer | Limelight | The Spirit of Radio | Closer to the Heart | YYZ | Fly by Night
by-tom-petty: Free Fallin' | American Girl | I Won't Back Down | Learning to Fly | Mary Jane's Last Dance | Refugee | Runnin' Down a Dream
by-springsteen: Born in the U.S.A. | Dancing in the Dark | Born to Run | Streets of Philadelphia | Thunder Road | I'm on Fire | The River
by-dylan: Like a Rolling Stone | Blowin' in the Wind | Knockin' on Heaven's Door | The Times They Are A-Changin' | Mr. Tambourine Man | Hurricane | All Along the Watchtower
by-neil-young: Heart of Gold | Rockin' in the Free World | Old Man | Harvest Moon | Down by the River | Cinnamon Girl | Hey Hey, My My
by-mccartney: Band on the Run | Live and Let Die | Maybe I'm Amazed | Jet | Silly Love Songs | Mull of Kintyre | Wonderful Christmastime
by-elton-john: Rocket Man | Your Song | Tiny Dancer | Candle in the Wind | I'm Still Standing | Crocodile Rock | Goodbye Yellow Brick Road | Sacrifice
by-bowie: Space Oddity | "Heroes" | Starman | Let's Dance | Life on Mars? | Changes | Ziggy Stardust | Under Pressure
by-linkin-park: In the End | Numb | What I've Done | Crawling | Faint | One Step Closer | Breaking the Habit
by-blink-182: All the Small Things | What's My Age Again? | I Miss You | Dammit | First Date | The Rock Show
by-offspring: Pretty Fly (for a White Guy) | Self Esteem | The Kids Aren't Alright | Why Don't You Get a Job? | Come Out and Play | You're Gonna Go Far, Kid
by-weezer: Buddy Holly | Say It Ain't So | Island in the Sun | Beverly Hills | Undone - The Sweater Song | Hash Pipe | Africa
by-rage: Killing in the Name | Bulls on Parade | Guerrilla Radio | Sleep Now in the Fire | Bombtrack | Know Your Enemy
by-system-of-a-down: Chop Suey! | Toxicity | B.Y.O.B. | Aerials | Lonely Day | Hypnotize
by-smashing-pumpkins: 1979 | Bullet With Butterfly Wings | Tonight, Tonight | Today | Disarm | Cherub Rock
by-monkees: I'm a Believer | Daydream Believer | Last Train to Clarksville | (Theme From) The Monkees | Pleasant Valley Sunday
by-motorhead: Ace of Spades | Overkill | Killed by Death | Iron Fist | Bomber
by-billy-joel: Piano Man | Uptown Girl | We Didn't Start the Fire | Just the Way You Are | Vienna | New York State of Mind | It's Still Rock and Roll to Me
by-talking-heads: Psycho Killer | Once in a Lifetime | Burning Down the House | Road to Nowhere | This Must Be the Place | And She Was
by-scorpions: Wind of Change | Rock You Like a Hurricane | Still Loving You | No One Like You | Send Me an Angel | Big City Nights
by-rammstein: Du hast | Sonne | Engel | Deutschland | Ich will | Amerika | Mein Teil
by-my-chemical-romance: Welcome to the Black Parade | Teenagers | Helena | I'm Not Okay (I Promise) | Famous Last Words | Na Na Na
by-dire-straits: Sultans of Swing | Money for Nothing | Brothers in Arms | Walk of Life | Romeo and Juliet | So Far Away
by-eagles: Hotel California | Take It Easy | Desperado | Tequila Sunrise | The Boys of Summer | Life in the Fast Lane | New Kid in Town | Rocky Mountain Way
by-guns: Sweet Child o' Mine | Welcome to the Jungle | November Rain | Paradise City | Don't Cry | Patience | Knockin' on Heaven's Door | Slither
by-def-leppard: Pour Some Sugar on Me | Photograph | Hysteria | Love Bites | Rock of Ages | Animal | Two Steps Behind
by-simon-garfunkel: The Sound of Silence | Mrs. Robinson | Bridge Over Troubled Water | The Boxer | You Can Call Me Al | 50 Ways to Leave Your Lover | Scarborough Fair
by-lennon: Imagine | Jealous Guy | Give Peace a Chance | Woman | Instant Karma! | Happy Xmas | (Just Like) Starting Over | Working Class Hero
by-harrison-ringo: My Sweet Lord | Got My Mind Set on You | What Is Life | Give Me Love (Give Me Peace on Earth) | Photograph | It Don't Come Easy | All Things Must Pass
by-jett-benatar: I Love Rock 'n Roll | Bad Reputation | Love Is a Battlefield | Hit Me With Your Best Shot | Cherry Bomb | Heartbreaker | Crimson and Clover
by-blondie-pretenders: Heart of Glass | Call Me | One Way or Another | Maria | I'll Stand by You | Brass in Pocket | Back on the Chain Gang | Don't Get Me Wrong
by-heart-stevie-nicks: Barracuda | Alone | Crazy on You | Edge of Seventeen | These Dreams | Magic Man | Stand Back
by-journey-foreigner: Don't Stop Believin' | I Want to Know What Love Is | Separate Ways | Any Way You Want It | Cold as Ice | Juke Box Hero | Faithfully | Waiting for a Girl Like You
by-boston-toto-kansas-styx: Africa | More Than a Feeling | Hold the Line | Carry On Wayward Son | Dust in the Wind | Rosanna | Come Sail Away | Mr. Roboto
by-zz-skynyrd-allman: Sweet Home Alabama | Free Bird | La Grange | Sharp Dressed Man | Gimme All Your Lovin' | Simple Man | Ramblin' Man | Jessica
by-grateful-dead: Touch of Grey | Truckin' | Casey Jones | Friend of the Devil | Ripple | Uncle John's Band | Sugar Magnolia | Dark Star
by-santana-joplin: Smooth | Black Magic Woman | Oye como va | Maria Maria | Piece of My Heart | Me and Bobby McGee | Mercedes Benz | Summertime
by-seger-mellencamp: Old Time Rock & Roll | Jack & Diane | Night Moves | Hurts So Good | Turn the Page | Against the Wind | Small Town
by-bryan-adams-rod-stewart: Summer of '69 | Heaven | (Everything I Do) I Do It for You | Maggie May | Sailing | Da Ya Think I'm Sexy? | Forever Young | Please Forgive Me
by-glam: Bang a Gong (Get It On) | The Ballroom Blitz | Children of the Revolution | 20th Century Boy | All the Young Dudes | Cum On Feel the Noize | Merry Xmas Everybody | Love Is the Drug
by-lizzy-rainbow-snake: The Boys Are Back in Town | Here I Go Again | Is This Love | Whiskey in the Jar | Since You Been Gone | Jailbreak | Stargazer | Man on the Silver Mountain
by-prog: Owner of a Lonely Heart | Roundabout | Aqualung | Lucky Man | The Court of the Crimson King | 21st Century Schizoid Man | Locomotive Breath
by-pistols-damned-buzzcocks: Anarchy in the U.K. | God Save the Queen | Pretty Vacant | New Rose | Ever Fallen in Love | Golden Brown | Holidays in the Sun
by-joy-division-new-order: Love Will Tear Us Apart | Blue Monday | Bizarre Love Triangle | She's Lost Control | Regret | True Faith | Transmission | Disorder
by-jam-elvis-costello: Town Called Malice | Alison | Going Underground | Pump It Up | That's Entertainment | Veronica | Oliver's Army | You Do Something to Me
by-duran-tears-minds: Hungry Like the Wolf | Everybody Wants to Rule the World | Don't You (Forget About Me) | Rio | Shout | Ordinary World | Mad World | Save a Prayer
by-aussies: Need You Tonight | Down Under | Beds Are Burning | Don't Dream It's Over | Never Tear Us Apart | Who Can It Be Now? | New Sensation | Weather With You
by-pixies-sonic-youth: Where Is My Mind? | Here Comes Your Man | Debaser | Kool Thing | Teen Age Riot | Monkey Gone to Heaven | Hey | Superstar
by-soundgarden-cornell: Black Hole Sun | Like a Stone | Spoonman | Hunger Strike | Fell on Black Days | You Know My Name | Cochise | Rusty Cage
by-alice-in-chains: Man in the Box | Would? | Rooster | Down in a Hole | Nutshell | Them Bones | No Excuses
by-stp-bush-live: Plush | Interstate Love Song | Creep | Glycerine | Machinehead | Lightning Crashes | Shine | I Alone | Sex Type Thing
by-cranberries-garbage: Zombie | Linger | Dreams | Only Happy When It Rains | Ode to My Family | Stupid Girl | I'm Only Happy When It Rains | Just My Imagination
by-no-doubt-alanis: Don't Speak | Ironic | You Oughta Know | Just a Girl | Hand in My Pocket | It's My Life | Thank U | You Learn
by-suede-pulp: Common People | Disco 2000 | Beautiful Ones | Animal Nitrate | Babies | Trash | This Is Hardcore
by-verve-manics-travis: Bitter Sweet Symphony | Why Does It Always Rain on Me? | Lucky Man | The Drugs Don't Work | A Design for Life | Sing | Sonnet | If You Tolerate This Your Children Will Be Next
by-placebo-stereophonics-keane: Somewhere Only We Know | Every You Every Me | Dakota | Everybody's Changing | Pure Morning | Running Up That Hill | Is It Any Wonder? | Maybe Tomorrow
by-kaisers-franz-bloc: Take Me Out | Ruby | I Predict a Riot | Do You Want To | Banquet | This Fire | No You Girls | Everyday I Love You Less and Less
by-arcade-fire-national: Wake Up | Rebellion (Lies) | Evil | Bloodbuzz Ohio | Obstacle 1 | The Suburbs | Reflektor | I Need My Girl
by-kings-of-leon-black-keys: Sex on Fire | Use Somebody | Lonely Boy | Gold on the Ceiling | Tighten Up | Howlin' for You | Molly's Chambers | Pyro
by-qotsa-tool: No One Knows | Schism | Go With the Flow | Sober | Little Sister | Lateralus | Forty Six & 2 | Make It wit Chu | Stinkfist
by-korn-bizkit: Freak on a Leash | Rollin' (Air Raid Vehicle) | Break Stuff | Falling Away From Me | Blind | Behind Blue Eyes | My Way | Nookie | Coming Undone
by-slipknot-disturbed: Down With the Sickness | Duality | Before I Forget | Psychosocial | The Sound of Silence | Wait and Bleed | Snuff | Stricken | Indestructible
by-megadeth: Symphony of Destruction | Holy Wars... The Punishment Due | Hangar 18 | Peace Sells | Tornado of Souls | A Tout le Monde | Trust
by-slayer-anthrax-pantera: Raining Blood | Walk | Cowboys From Hell | Angel of Death | Cemetery Gates | South of Heaven | Bring the Noise | Madhouse | I'm Broken
by-dio-ozzy: Crazy Train | Holy Diver | Mr. Crowley | No More Tears | Mama, I'm Coming Home | Rainbow in the Dark | Bark at the Moon | Dreamer
by-evanescence-nightwish-within: Bring Me to Life | My Immortal | Going Under | Nemo | Wish I Had an Angel | Ice Queen | Ghost Love Score | Lithium
by-paramore-fob: Misery Business | Sugar, We're Goin Down | Still Into You | Decode | Centuries | Thnks fr th Mmrs | Dance, Dance | Ain't It Fun | Hard Times
by-panic-pilots: I Write Sins Not Tragedies | Stressed Out | Ride | High Hopes | Heathens | Car Radio | Say Amen (Saturday Night) | House of Gold
by-dragons-maroon: Radioactive | Believer | This Love | Demons | Moves Like Jagger | Counting Stars | Sugar | She Will Be Loved | Thunder | Apologize | Enemy
by-nickelback-creed-3dd: How You Remind Me | Photograph | Rockstar | Kryptonite | Here Without You | With Arms Wide Open | One Last Breath | Higher | Far Away
by-sum-simple-good: In Too Deep | Fat Lip | I'm Just a Kid | Perfect | The Anthem | Lifestyles of the Rich and Famous | Pieces | Welcome to My Life | Still Waiting
by-nin-manson: Closer | Hurt | The Beautiful People | Sweet Dreams (Are Made of This) | Head Like a Hole | Tainted Love | Coma White | Personal Jesus | The Dope Show
by-faith-no-more-janes: Epic | Easy | Been Caught Stealing | Jane Says | Midlife Crisis | My Name Is Mud | Jerry Was a Race Car Driver | We Care a Lot
by-abba: Dancing Queen | Mamma Mia | Waterloo | Fernando | Gimme! Gimme! Gimme! | Take a Chance on Me | The Winner Takes It All | Super Trouper | Chiquitita
by-chuck-berry-richard: Johnny B. Goode | Tutti Frutti | Long Tall Sally | Roll Over Beethoven | Lucille | Good Golly, Miss Molly | Maybellene | You Never Can Tell | My Ding-A-Ling
by-buddy-roy: Oh, Pretty Woman | That'll Be the Day | Peggy Sue | Everyday | Crying | Only the Lonely | You Got It | Not Fade Away | In Dreams
by-jerry-lee-everly: Great Balls of Fire | All I Have to Do Is Dream | Summertime Blues | Be-Bop-A-Lula | Bye Bye Love | Wake Up Little Susie | Whole Lotta Shakin' Goin' On | C'mon Everybody | Cathy's Clown
by-byrds-airplane: Mr. Tambourine Man | Somebody to Love | White Rabbit | For What It's Worth | Turn! Turn! Turn! | Eight Miles High | Mr. Soul | My Back Pages
by-yardbirds-animals-hollies: The House of the Rising Sun | For Your Love | Time of the Season | She's Not There | Bus Stop | The Air That I Breathe | Don't Let Me Be Misunderstood | Heart Full of Soul | We Gotta Get Out of This Place
by-clapton: Layla | Tears in Heaven | Wonderful Tonight | Cocaine | Sunshine of Your Love | White Room | I Shot the Sheriff | Crossroads
by-gabriel-collins: In the Air Tonight | Another Day in Paradise | Sledgehammer | Against All Odds | You Can't Hurry Love | Solsbury Hill | You'll Be in My Heart | Sussudio | In Your Eyes | Don't Give Up
by-sting-knopfler: Englishman in New York | Shape of My Heart | Fields of Gold | Desert Rose | Fragile | Russians | If You Love Somebody Set Them Free | What It Is | Going Home
by-meat-loaf-alice: School's Out | Poison | I'd Do Anything for Love (But I Won't Do That) | Paradise by the Dashboard Light | Bat Out of Hell | No More Mr. Nice Guy | I'm Eighteen | Two Out of Three Ain't Bad
by-motley-twisted-poison: We're Not Gonna Take It | Kickstart My Heart | Every Rose Has Its Thorn | Girls, Girls, Girls | Home Sweet Home | I Remember You | 18 and Life | I Wanna Rock | Dr. Feelgood
by-tame-impala-mgmt-vampire: The Less I Know the Better | Kids | Electric Feel | Time to Pretend | A-Punk | Let It Happen | Little Dark Age | Oxford Comma | Elephant
by-iggy-lou: Walk on the Wild Side | Perfect Day | Lust for Life | The Passenger | I Wanna Be Your Dog | Sweet Jane | Heroin | I'm Waiting for the Man | Candy | Sunday Morning
by-kate-bjork-pj-patti: Running Up That Hill | Wuthering Heights | Because the Night | It's Oh So Quiet | Babooshka | Gloria | Army of Me | Hyperballad | This Woman's Work | Down by the Water
by-ghost-volbeat-greta: Mary on a Cross | Square Hammer | Dance Macabre | Highway Tune | Cirice | Safari Song | Still Counting | Black Smoke Rising | Lola Montez
act-american: Nirvana | Metallica | Elvis Presley | The Doors | Red Hot Chili Peppers | Guns N' Roses | Green Day | Bon Jovi | Aerosmith | Linkin Park | The Beach Boys
act-irish: U2 | The Cranberries | Thin Lizzy | Sinéad O'Connor | Snow Patrol | Van Morrison | My Bloody Valentine
act-french: Phoenix | Gojira | Johnny Hallyday | Indochine | Noir Désir | Téléphone | M83
act-italian: Måneskin | Lacuna Coil | Zucchero | Vasco Rossi | Rhapsody of Fire | Premiata Forneria Marconi | Ligabue
act-iberian: Héroes del Silencio | Mägo de Oz | Moonspell | Ska-P | Extremoduro | Los Bravos | Xutos & Pontapés
act-benelux: Within Temptation | Epica | Golden Earring | Shocking Blue | Focus | dEUS | Soulwax | The Gathering
act-brazilian: Sepultura | Os Mutantes | Legião Urbana | Angra | Titãs | Os Paralamas do Sucesso | Rita Lee | Raul Seixas | CSS
act-argentine: Soda Stereo | Charly García | Los Prisioneros | Enanitos Verdes | Gustavo Cerati | Fito Páez | Los Fabulosos Cadillacs | Luis Alberto Spinetta
act-mexican: Maná | Café Tacvba | Molotov | Caifanes | Zoé | The Warning | El Tri
act-swedish: ABBA | Europe | Ghost | Roxette | The Hives | The Cardigans | Opeth | In Flames | Sabaton
act-finnish: Nightwish | HIM | a-ha | Lordi | The Rasmus | Apocalyptica | Children of Bodom | Mayhem | Burzum
act-central-europe: Behemoth | Aphrodite's Child | Vangelis | Laibach | Vader | Omega | Rotting Christ | Barış Manço
act-soviet: t.A.T.u. | Kino | Pussy Riot | Molchat Doma | Aria | Okean Elzy | Jinjer
act-asia-africa: The HU | Orphaned Land | Bloodywood | CNBLUE | DAY6 | Barış Manço
band-1960s: The Beatles | The Rolling Stones | The Doors | Led Zeppelin | Pink Floyd | The Who | Black Sabbath | The Beach Boys | Deep Purple
band-1970s: Queen | AC/DC | KISS | Aerosmith | U2 | The Clash | Iron Maiden | Sex Pistols | Ramones | Eagles
band-1980s: Metallica | Nirvana | Guns N' Roses | Red Hot Chili Peppers | Bon Jovi | Green Day | R.E.M. | The Smiths
band-1990s: Linkin Park | Radiohead | Coldplay | Oasis | Foo Fighters | Blur | Muse | blink-182 | Pearl Jam | Rammstein | The Strokes
band-2000s: Arctic Monkeys | The Killers | Paramore | My Chemical Romance | Imagine Dragons | Fall Out Boy | Maroon 5 | Franz Ferdinand | Arcade Fire
band-2010s: Måneskin | Greta Van Fleet | 5 Seconds of Summer | BABYMETAL | Royal Blood | The Neighbourhood | Wet Leg | Fontaines D.C. | Sleep Token
act-body: Radiohead | Talking Heads | Nine Inch Nails | Motörhead | Heart | Small Faces | Portishead | The Flaming Lips | Machine Head
act-place: Boston | Chicago | Europe | Kansas | Asia | America | Arctic Monkeys | New York Dolls | Manic Street Preachers | Tokio Hotel
act-weapon: Guns N' Roses | Sex Pistols | Velvet Revolver | Bullet for My Valentine | War | The B-52's | The Sword
act-death: Megadeth | The Killers | Grateful Dead | Dead Kennedys | Slayer | Death | Death Cab for Cutie | Sepultura | Cannibal Corpse
act-family: Twisted Sister | Papa Roach | The Allman Brothers Band | Mumford & Sons | The Mamas & the Papas | Jonas Brothers | Wolfmother | The Doobie Brothers | Scissor Sisters
act-religion: Judas Priest | Nirvana | Genesis | Black Sabbath | Bad Religion | Lamb of God | Faith No More | The Jesus and Mary Chain | Stone Temple Pilots
act-clothes: The Velvet Underground | Suede | Velvet Revolver | Black Veil Brides | The Cardigans | Bikini Kill | Shoes | Helmet
act-time: Green Day | Vampire Weekend | Thirty Seconds to Mars | 5 Seconds of Summer | Midnight Oil | Three Days Grace | Nightwish | All Time Low | Happy Mondays
act-space: Thirty Seconds to Mars | The Mars Volta | UFO | Explosions in the Sky | Starsailor | Jefferson Starship | Mazzy Star | Bill Haley and His Comets | Freddie Mercury
act-storm: Rainbow | Snow Patrol | Hawkwind | Earth, Wind & Fire | Thunder | The Tornados | Lightning Bolt | Celtic Frost
act-and: Guns N' Roses | Simon & Garfunkel | Florence + the Machine | Mumford & Sons | Tom Petty and the Heartbreakers | Echo & the Bunnymen | Emerson, Lake & Palmer | Nick Cave & the Bad Seeds | Siouxsie and the Banshees
act-girl: Queen | Queens of the Stone Age | Iron Maiden | Twisted Sister | Scissor Sisters | girl in red | Violent Femmes | Wolfmother | Barenaked Ladies
act-man: The Beach Boys | Beastie Boys | Fall Out Boy | Kings of Leon | King Crimson | Men at Work | Prince | Manfred Mann
act-vehicle: Led Zeppelin | Jefferson Airplane | The Cars | Train | Jet | Death Cab for Cutie | Motörhead | REO Speedwagon | Black Rebel Motorcycle Club
act-metal: Metallica | Iron Maiden | Pearl Jam | Steely Dan | Silverchair | Iron Butterfly | Tin Machine | Goldfinger
act-monster: Imagine Dragons | Vampire Weekend | The Zombies | Rob Zombie | Ghost | White Zombie | Monster Magnet | DragonForce | Of Monsters and Men
act-water: Creedence Clearwater Revival | The Beach Boys | Roger Waters | Beach House | The Waterboys | Oceansize | Drowning Pool | Bay City Rollers | Wavves
act-fire: Arcade Fire | Earth, Wind & Fire | In Flames | The Flaming Lips | FireHouse | Bonfire | High on Fire | Ash
act-building: The Doors | Crowded House | Stone Temple Pilots | Dream Theater | 3 Doors Down | Bauhaus | Beach House | Tokio Hotel | The Wallflowers | Fear Factory
act-instrument: The Drums | Gong | Broken Bells | Sleigh Bells | Guitar Wolf | The Back Horn
act-nature: Guns N' Roses | The Stone Roses | Savage Garden | Screaming Trees | The Wallflowers | Porcupine Tree | The Vines | Rose Tattoo
act-light: The Darkness | Electric Light Orchestra | The Shadows | Bright Eyes | The Last Shadow Puppets | The Gaslight Anthem | Darkthrone | Dark Tranquillity
act-medicine: The Cure | Anthrax | Poison | Venom | Placebo | Jane's Addiction | Spin Doctors | Morphine | The War on Drugs
act-job: The Police | Judas Priest | twenty one pilots | Carpenters | Stone Temple Pilots | Manic Street Preachers | Leningrad Cowboys | Architects | The Presidents of the United States of America
act-crazy: Madness | Manic Street Preachers | Crazy Town | 10,000 Maniacs | Insane Clown Posse | Crazy Horse | Mad Season
act-size: Mr. Big | Little Richard | They Might Be Giants | Small Faces | Big Country | Little Feat | Big Star | Gentle Giant
act-letter-j: Jimi Hendrix | John Lennon | Joy Division | Judas Priest | Journey | Janis Joplin | Jethro Tull | Jack White | Jonas Brothers | Jet
act-letter-k: KISS | Korn | The Killers | Kings of Leon | The Kinks | Kansas | Kaiser Chiefs | Keane | Kate Bush | The Kooks
act-letter-v: Van Halen | The Velvet Underground | The Verve | Velvet Revolver | Vampire Weekend | Van Morrison | Volbeat | The Vines | Venom
act-letter-xyz: Yes | ZZ Top | Yeah Yeah Yeahs | The Yardbirds | The Zombies | X JAPAN | XTC | Yellowcard | The xx
act-letter-q: Queen | Queens of the Stone Age | Queensrÿche | Quiet Riot
act-letter-o: Oasis | Ozzy Osbourne | The Offspring | OneRepublic | One Direction | OK Go | Opeth | Of Monsters and Men
act-letter-u: U2 | UFO | Ugly Kid Joe | Ultravox | Uriah Heep | The Used | Underoath
act-letter-i: Iron Maiden | INXS | Iggy Pop | Imagine Dragons | Incubus | Interpol | Iron Butterfly
act-letter-n: Nirvana | Nickelback | Nine Inch Nails | Neil Young | Nightwish | No Doubt | New Order | The National | NOFX
act-letter-e: Elvis Presley | Eagles | Elton John | Eric Clapton | Evanescence | Europe | Electric Light Orchestra | The Everly Brothers | Extreme
act-letter-w: The Who | The White Stripes | Weezer | Whitesnake | Wings | Within Temptation | Wolfmother | The War on Drugs | W.A.S.P.
act-letter-l: Led Zeppelin | Linkin Park | Limp Bizkit | Lynyrd Skynyrd | Lou Reed | Lenny Kravitz | The Libertines | Lordi | The Lumineers
""")

ONE.update(table("""
song-royal: Killer Queen | God Save the Queen | Dancing Queen | Little Queenie | King of Pain | Lady Madonna | Kings and Queens
song-fire: Light My Fire | Great Balls of Fire | We Didn't Start the Fire | Fire | Sex on Fire | Ring of Fire | I'm on Fire | Burning Love | Beds Are Burning | Burning Down the House
song-water: Smoke on the Water | Black Water | The River | Heat Waves | Bridge Over Troubled Water | Take Me to the River | Yellow River | Rockaway Beach
song-storm: November Rain | Have You Ever Seen the Rain? | Riders on the Storm | Wind of Change | Dust in the Wind | Thunderstruck | Rock You Like a Hurricane | Purple Rain | Candle in the Wind | Blowin' in the Wind
song-sun: Here Comes the Sun | The House of the Rising Sun | Black Hole Sun | Island in the Sun | Sunshine of Your Love | Waterloo Sunset | Walking on Sunshine | Good Day Sunshine
song-moon: Bad Moon Rising | Starman | Life on Mars? | Man on the Moon | Walking on the Moon | A Sky Full of Stars | Ziggy Stardust | Champagne Supernova | Highway Star | Rocket Man
song-night: A Hard Day's Night | You Shook Me All Night Long | In the Air Tonight | Rock and Roll All Nite | Wonderful Tonight | Because the Night | Tonight, Tonight | Black Night | 2 Minutes to Midnight
song-god: Stairway to Heaven | Highway to Hell | Knockin' on Heaven's Door | Sympathy for the Devil | Tears in Heaven | God Save the Queen | Just Like Heaven | Hells Bells | God Only Knows | Bat Out of Hell
song-monster: Ghostbusters | Zombie | Werewolves of London | Monster | Monster Mash | Witchy Woman | Season of the Witch
song-kill: Killing in the Name | Live and Let Die | Killer Queen | Psycho Killer | Wanted Dead or Alive | Bela Lugosi's Dead | Angel of Death | Painkiller | The Queen Is Dead
song-dance: Dancing Queen | Dancing in the Dark | Let's Dance | I Bet You Look Good on the Dancefloor | I Can't Dance | Dancing With Myself | Dance, Dance | You Should Be Dancing
song-vehicle: Yellow Submarine | Rocket Man | Crazy Train | Pink Cadillac | Drive My Car | Little Red Corvette | Mystery Train | Last Train to Clarksville | Mercedes Benz | Peace Train
song-road: Highway to Hell | Highway Star | Road to Nowhere | Where the Streets Have No Name | Hit the Road Jack | Goodbye Yellow Brick Road | The Long and Winding Road | Streets of Philadelphia | Highway 61 Revisited
song-city: London Calling | Viva Las Vegas | New York State of Mind | L.A. Woman | Streets of Philadelphia | Englishman in New York | Walking in Memphis | Detroit Rock City | Werewolves of London | Folsom Prison Blues
song-country: Hotel California | Sweet Home Alabama | Born in the U.S.A. | American Idiot | Californication | American Pie | Africa | Back in the U.S.S.R. | Anarchy in the U.K. | Surfin' U.S.A. | Kashmir
song-girl: Brown Eyed Girl | Girls Just Want to Have Fun | Uptown Girl | American Girl | California Girls | Fat Bottomed Girls | Girls, Girls, Girls | Jessie's Girl | Girlfriend | About a Girl | Girls & Boys
song-man: Iron Man | Piano Man | Rocket Man | Boys Don't Cry | Man on the Moon | Simple Man | The Man Who Sold the World | The Boys Are Back in Town | Enter Sandman | Mr. Tambourine Man | Man in the Box
song-home: Sweet Home Alabama | The House of the Rising Sun | Burning Down the House | Jailhouse Rock | Our House | Mama, I'm Coming Home | Take Me Home, Country Roads | Home Sweet Home | Roadhouse Blues | Country House
song-money: Money | Money for Nothing | Taxman | Money, Money, Money | Money (That's What I Want) | Penny Lane | Rich Girl | Take the Money and Run
song-clothes: Blue Suede Shoes | Sharp Dressed Man | Sweater Weather | Venus in Furs | You Can Leave Your Hat On | Undone - The Sweater Song | Fairies Wear Boots | New Shoes | Old Brown Shoe
song-time: A Hard Day's Night | A Day in the Life | Eight Days a Week | New Year's Day | Beautiful Day | A Day in the Life | Perfect Day | Bad Day | 2 Minutes to Midnight | 100 Years | Lonely Day
song-dream: Dream On | Boulevard of Broken Dreams | Dreams | Sweet Dreams (Are Made of This) | California Dreamin' | Daydream Believer | Runnin' Down a Dream | Don't Dream It's Over | These Dreams | I'm Only Sleeping
song-weapon: War Pigs | Love Is a Battlefield | Tommy Gun | Bullet With Butterfly Wings | Janie's Got a Gun | Machine Gun | War | Brothers in Arms | Seven Nation Army | Happiness Is a Warm Gun
song-crazy: Crazy Train | Crazy Little Thing Called Love | Crazy | Mad World | Shine On You Crazy Diamond | Madness | She Drives Me Crazy | I'm Going Slightly Mad | Can I Play With Madness
song-run: Born to Run | Running Up That Hill | Walk This Way | Run to the Hills | Walk of Life | Walk on the Wild Side | Walking on the Moon | Running on Empty | I Walk the Line | Ride | Low Rider | Runaway
song-cry: Boys Don't Cry | Tears in Heaven | Don't Cry | No More Tears | Cryin' | Crying | When Doves Cry | As Tears Go By | Big Girls Don't Cry | Love Will Tear Us Apart
song-light: Light My Fire | There Is a Light That Never Goes Out | Dancing in the Dark | Blinded by the Light | Fear of the Dark | Starlight | Ride the Lightning | Moonlight Shadow | Paradise by the Dashboard Light | Shot in the Dark
song-man-name: Hey Jude | Johnny B. Goode | Jeremy | Daniel | Major Tom | Adam's Song | Tom Sawyer | Buddy Holly | Jumpin' Jack Flash | Maxwell's Silver Hammer | Romeo and Juliet
song-hello: Hello, Goodbye | Hello, I Love You | Goodbye Yellow Brick Road | Goodbye Stranger | Never Say Goodbye | Hello Mary Lou | Goodbye Blue Sky | Goodbye to Romance
song-flower: Every Rose Has Its Thorn | Bed of Roses | Fake Plastic Trees | Lemon Tree | Kiss From a Rose | Desert Rose | Octopus's Garden | Where the Wild Roses Grow | Build Me Up Buttercup | Wildflowers
song-instrument: While My Guitar Gently Weeps | Mr. Tambourine Man | Piano Man | Hells Bells | For Whom the Bell Tolls | Tubular Bells | Bell Bottom Blues | Guitar Man
song-family: Mother | Brothers in Arms | Mamma Mia | Carry On Wayward Son | Fortunate Son | Father and Son | Sister Christian | Mama, I'm Coming Home | Tie Your Mother Down | Mama Kin | Hey, Soul Sister
song-drug: Cocaine | Heroin | Lithium | Sex & Drugs & Rock & Roll | The Drugs Don't Work | Dr. Feelgood | Bad Medicine | Doctor Robert | Addicted to Love | Painkiller | Sister Morphine
song-media: Radio Ga Ga | Video Killed the Radio Star | Guerrilla Radio | Telephone Line | The Spirit of Radio | Radio | On the Radio | Mexican Radio | Car Radio | Hanging on the Telephone
song-compass: Southern Man | Go West | Southern Cross | Southern Accents | Girl From the North Country | North Country Blues | How the West Was Won and Where It Got Us | Only a Northern Song | East Jesus Nowhere
song-metal: Heart of Gold | Iron Man | Shine On You Crazy Diamond | Lucy in the Sky With Diamonds | Gold Dust Woman | Diamonds and Rust | Ruby Tuesday | Maxwell's Silver Hammer | Fields of Gold | Ruby | Silver Springs | Black Diamond
song-building: Another Brick in the Wall | Wonderwall | Knockin' on Heaven's Door | She Came In Through the Bathroom Window | I Bet You Look Good on the Dancefloor | Up on the Roof | Back Door Man
song-world: The Man Who Sold the World | Mad World | Rockin' in the Free World | Everybody Wants to Rule the World | It's the End of the World as We Know It | What a Wonderful World | Wonderful World | Ordinary World | All Around the World | Around the World
song-life: Stayin' Alive | It's My Life | Alive | A Day in the Life | Life on Mars? | Walk of Life | Bring Me to Life | Lust for Life | Once in a Lifetime | Life in the Fast Lane | Always Look on the Bright Side of Life | All My Life
song-free: Free Bird | Free Fallin' | I Want to Break Free | Rockin' in the Free World | Free as a Bird | Freedom | I'm Free | Set Me Free | Born Free | I Feel Free
song-baby: Plug In Baby | Babe I'm Gonna Leave You | It's All Over Now, Baby Blue | Baby Blue | Bye Bye Baby | Rock Your Baby | Cry Baby | Babe
song-blues: Summertime Blues | Folsom Prison Blues | Roadhouse Blues | Subterranean Homesick Blues | Yer Blues | I Guess That's Why They Call It the Blues | Still Got the Blues | Statesboro Blues
song-question: Who Are You | Where Is My Mind? | What's Up? | How Soon Is Now? | When I Come Around | Where the Streets Have No Name | Who Wants to Live Forever | When the Levee Breaks | Why Can't This Be Love | How You Remind Me | What's My Age Again?
song-repeat: Louie Louie | Radio Ga Ga | Sunday Bloody Sunday | Rebel Rebel | Tonight, Tonight | Money, Money, Money | Dance, Dance | Hey Hey, My My | Turn! Turn! Turn! | Gimme! Gimme! Gimme! (A Man After Midnight)
song-letter-j: Jump | Jailhouse Rock | Jeremy | Johnny B. Goode | Just Like Heaven | Jolene | Jumpin' Jack Flash | Jessie's Girl | Jealous Guy | Just Can't Get Enough
song-letter-k: Killing in the Name | Knockin' on Heaven's Door | Karma Police | Killer Queen | Kashmir | Kryptonite | Kickstart My Heart | Kids | Knights of Cydonia | Killing Me Softly With His Song
song-letter-v: Vertigo | Viva la Vida | Viva Las Vegas | Video Killed the Radio Star | Venus | Vienna | Violet Hill | Voodoo Child (Slight Return) | Valerie
song-letter-u: Under Pressure | Under the Bridge | Uprising | Uptown Girl | Use Somebody | Under My Thumb | Us and Them | Up Around the Bend
song-letter-qxz: Zombie | Ziggy Stardust | Zero | The Zephyr Song | Queen Bitch | Xanadu | Zooropa | Questions 67 and 68
song-alone: Alone | You'll Never Walk Alone | Owner of a Lonely Heart | Lonely Day | Only the Lonely | Lonely Boy | Are You Lonesome Tonight? | Sgt. Pepper's Lonely Hearts Club Band | I Think We're Alone Now
song-beautiful: Beautiful Day | Oh, Pretty Woman | You're Beautiful | The Beautiful People | Pretty Fly | Pretty in Pink | Pretty Vacant | Beautiful | Beautiful Ones
song-old-young: Old Man | Forever Young | Young Americans | Old Time Rock & Roll | When You Were Young | Young Folks | We Are Young | Too Old to Rock 'n' Roll: Too Young to Die
song-big-little: Crazy Little Thing Called Love | With a Little Help From My Friends | Little Wing | Little Red Corvette | Big Yellow Taxi | Big Girls Don't Cry | Little Lies | Bigmouth Strikes Again | Every Little Thing She Does Is Magic
song-party: Fight for Your Right (to Party) | Beach Party | Let's Have a Party | It's My Party | Party Hard | Party
song-kiss: Kiss | Kiss Me | Kiss From a Rose | Suck My Kiss | Last Kiss | Hold Me, Thrill Me, Kiss Me, Kill Me | Kiss Me Deadly | Then He Kissed Me
song-smile: Smile | Smile Like You Mean It | It Takes a Lot to Laugh, It Takes a Train to Cry | Laughing | Die With a Smile | Smiling Faces Sometimes | The Laughing Gnome
song-forever: Who Wants to Live Forever | Strawberry Fields Forever | Always | Live Forever | Always on My Mind | Never Tear Us Apart | Tomorrow Never Knows | Forever Young | Never Say Never | There Is a Light That Never Goes Out | Forever
song-today: Yesterday | Today | Tomorrow Never Knows | Tomorrow | Maybe Tomorrow | Yesterday's Papers | Tomorrow's Dream
song-sweet: Sweet Child o' Mine | Sweet Home Alabama | Sweet Emotion | Bitter Sweet Symphony | Sweet Dreams (Are Made of This) | Sweet Jane | Home Sweet Home | Sweet Caroline | Sweet Leaf
song-fool: Won't Get Fooled Again | The Fool on the Hill | Fool to Cry | Everybody's Fool | Ship of Fools | Why Do Fools Fall in Love | What a Fool Believes | Foolin' | Nobody's Fool
song-wild: Born to Be Wild | Wild Horses | Wild Thing | Walk on the Wild Side | Wild World | Wild Boys | Where the Wild Roses Grow | Wild Wild Life | Wildflowers
song-magic: Black Magic Woman | A Kind of Magic | Every Little Thing She Does Is Magic | Do You Believe in Magic | Magic | Magical Mystery Tour | Magic Man | Magic Bus | Magic Carpet Ride | This Magic Moment
song-break: Break On Through | Breaking the Law | I Want to Break Free | Boulevard of Broken Dreams | Heartbreaker | Break Stuff | Heartbreak Hotel | Breaking the Habit | Communication Breakdown | When the Levee Breaks | Jailbreak
song-lost: Losing My Religion | Loser | Lose Yourself | Lost in the Supermarket | She's Lost Control | Lost! | I'm a Loser | Lost Cause | Lost in the Flood
song-stop: Don't Stop Me Now | Don't Stop Believin' | Don't Stop | Can't Stop | Stop! In the Name of Love | Stop Crying Your Heart Out | Stop | Can't Stop Lovin' You | Stop Draggin' My Heart Around
song-soul: Heart and Soul | Soul Man | Soul Kitchen | Hey, Soul Sister | Soul to Squeeze | Tornado of Souls | Soul Sacrifice | Heart Full of Soul
song-believe: I'm a Believer | Daydream Believer | Believer | Do You Believe in Magic | I Believe in a Thing Called Love | Unbelievable | What a Fool Believes | Believe
song-good-bad: Good Vibrations | Bad Moon Rising | Bad to the Bone | Good Riddance (Time of Your Life) | Good Times Bad Times | You Give Love a Bad Name | Bad Reputation | Hello, Goodbye | Bad Day
song-happy-sad: Shiny Happy People | Only Happy When It Rains | Happiness Is a Warm Gun | Sad but True | Happy Xmas | Happy Together | Happy | Happy Jack | Sad Songs (Say So Much)
song-hot-cold: Hot Stuff | Cold as Ice | Hot Blooded | Hot for Teacher | Stone Cold Crazy | Cold Turkey | Some Like It Hot | Hot in the City | Hot Legs
song-fly: Learning to Fly | Fly Like an Eagle | Learn to Fly | Fly Away | Little Wing | Pretty Fly | Bullet With Butterfly Wings | Butterfly | Fly by Night | Come Fly With Me
song-stone: Like a Rolling Stone | Stoned | Papa Was a Rollin' Stone | Like a Stone | Stone Cold Crazy | Stone Free | Heart of Stone | Tombstone Blues | Set in Stone
song-high-low: Highway to Hell | Eight Miles High | High and Dry | Highway Star | Low Rider | High Hopes | Aces High | Rocky Mountain High | High Voltage | Low | Ain't No Mountain High Enough
song-song: Song 2 | Your Song | Immigrant Song | Rock and Roll Music | Redemption Song | Adam's Song | Lovesong | Listen to the Music | The Lemon Song | When the Music's Over | Alabama Song
song-school: School's Out | Hot for Teacher | Rock 'n' Roll High School | Be True to Your School | School Days | School | The Headmaster Ritual | Good Morning Little School Girl
album-1960s: Abbey Road | Sgt. Pepper's Lonely Hearts Club Band | Pet Sounds | Revolver | The Beatles | The Doors | Led Zeppelin | Rubber Soul | Tommy | Are You Experienced
album-2000s: American Idiot | Hybrid Theory | Parachutes | Toxicity | By the Way | Is This It | Meteora | Kid A | Hot Fuss | The Black Parade | Elephant | Fallen
album-2010s: AM | The Suburbs | Currents | Night Visions | Blackstar | Lonerism | El Camino | Wasting Light | Mylo Xyloto | The King of Limbs | Hardwired... to Self-Destruct
album-2020s: Hackney Diamonds | Power Up | Ordinary Man | 72 Seasons | The Slow Rush | Music of the Spheres | Unlimited Love | But Here We Are | Senjutsu | Letter to You | Medicine at Midnight
album-1969: Abbey Road | Led Zeppelin | Led Zeppelin II | Let It Bleed | Tommy | In the Court of the Crimson King | Yellow Submarine | Green River
album-1971: Led Zeppelin IV | Imagine | Who's Next | Sticky Fingers | L.A. Woman | Hunky Dory | Aqualung | Meddle | Master of Reality
album-1973: The Dark Side of the Moon | Houses of the Holy | Goodbye Yellow Brick Road | Band on the Run | Quadrophenia | Aladdin Sane | Goats Head Soup | Selling England by the Pound
album-1975: A Night at the Opera | Wish You Were Here | Born to Run | Physical Graffiti | Blood on the Tracks | Toys in the Attic | Young Americans | Fleetwood Mac
album-1977: Rumours | Never Mind the Bollocks, Here's the Sex Pistols | "Heroes" | Animals | News of the World | Bat Out of Hell | The Clash | Low | My Aim Is True
album-1979: The Wall | London Calling | Highway to Hell | Unknown Pleasures | Breakfast in America | In Through the Out Door | Dynasty | Tusk | Lodger
album-1980: Back in Black | The Game | Ace of Spades | Boy | Iron Maiden | British Steel | The River | Double Fantasy | Heaven and Hell | Blizzard of Ozz | Remain in Light | Closer
album-1984: Born in the U.S.A. | Purple Rain | 1984 | Ride the Lightning | The Unforgettable Fire | The Works | Powerslave | The Smiths | Reckless
album-1987: Appetite for Destruction | The Joshua Tree | Hysteria | Kiss Me, Kiss Me, Kiss Me | Music for the Masses | Strangeways, Here We Come | Kick | Among the Living | Document
album-1991: Nevermind | Ten | Metallica | Blood Sugar Sex Magik | Use Your Illusion I | Achtung Baby | Out of Time | Innuendo | Loveless | Badmotorfinger
album-1994: Dookie | Definitely Maybe | The Downward Spiral | Superunknown | MTV Unplugged in New York | Smash | Parklife | Grace | Weezer | Vitalogy | No Need to Argue
album-1997: OK Computer | The Colour and the Shape | Urban Hymns | Be Here Now | Blur | Pop | Dude Ranch | Sehnsucht | Time Out of Mind | Homogenic
album-animal: Animals | Diamond Dogs | Elephant | Horses | Stray Cats | Goats Head Soup | Tiger Army
album-body: Sticky Fingers | Heartbreaker | Blood Sugar Sex Magik | Blood on the Tracks | Brain Salad Surgery | Hand of Kindness | Heart | Heartattack and Vine
album-woman: Layla and Other Assorted Love Songs | Jane Doe | Ophelia | Lulu | Emma | Carolina | Violet
album-night: A Hard Day's Night | A Night at the Opera | Tonight's the Night | Night Visions | Midnights | A Night on the Town | Minutes to Midnight | Night Moves | Up All Night | Tonight
album-fire: The Unforgettable Fire | Burn | Fireball | Burnin' | Chariots of Fire | Fire of Unknown Origin | Slow Burn | Burnin' Sky
album-water: The River | Oceans | Green River | Tales From Topographic Oceans | Pacific Ocean Blue | Muddy Waters | Down by the River | Tidal
album-death: Death Magnetic | The Queen Is Dead | Kill 'Em All | Viva la Vida or Death and All His Friends | Deadwing | Killers | Dead Letters | Murder Ballads | Workingman's Dead | Dead Man's Party
album-city: London Calling | Nashville Skyline | Berlin | From Elvis in Memphis | New York | Hollywood Town Hall | Chicago | London Town | Boston
album-country: American Idiot | Hotel California | Breakfast in America | Born in the U.S.A. | Californication | Made in Japan | Made in England | Young Americans | Surfin' U.S.A. | Nebraska | Chinese Democracy
album-god: Highway to Hell | Bat Out of Hell | Heaven and Hell | Hell Freezes Over | South of Heaven | Cowboys From Hell | Hell Awaits | Shout at the Devil | Made in Heaven
album-food: Blood Sugar Sex Magik | Goats Head Soup | Breakfast in America | Eat a Peach | Chocolate Starfish and the Hot Dog Flavored Water | Strawberry Jam | Tangerine Dream | Sugar | American Pie | Tea for the Tillerman
album-royal: The Queen Is Dead | Queen | Queen II | In the Court of the Crimson King | The King of Limbs | King for a Day... Fool for a Lifetime | King Animal | Queen of the Damned | Kings of Metal
album-calendar: October | Wednesday Morning, 3 A.M. | Endless Summer | Black Sunday | December's Children (and Everybody's) | Thursday Afternoon | Sunday at Devil Dirt | Indian Summer | Summer Days (and Summer Nights!!)
album-love: Love | Loveless | Layla and Other Assorted Love Songs | Love Gun | Love Over Gold | Unlimited Love | Songs of Love and Hate | "Love and Theft" | Love at First Sting
album-world: The Man Who Sold the World | Jeff Wayne's Musical Version of The War of the Worlds | Brave New World | World Painted Blood | Around the World in a Day | Rock the World | The World Is a Ghetto | A New World Record | End of the World
album-dream: Siamese Dream | A Head Full of Dreams | Dream Theater | Teenage Dream | Daydream Nation | Tangerine Dream | Dreamland | Dreamboat Annie | Sleep Through the Static | Sleeping With Ghosts
album-weapon: War | Brothers in Arms | How to Dismantle an Atomic Bomb | Love Gun | The War of the Worlds | Electric Warrior | Shotgun Messiah | Under the Gun | Battle Born
album-moon: The Dark Side of the Moon | The Rise and Fall of Ziggy Stardust and the Spiders From Mars | Harvest Moon | Pink Moon | Bark at the Moon | Blackstar | Space Oddity | Moondance | Earthling | Star
album-rock: Rock 'n' Roll | Rock in Rio | Rock or Bust | It's Only Rock 'n Roll | Rock 'n' Roll Animal | Rock of Ages | School of Rock | Rock and Roll Over | Rock 'n' Roll High School | We Will Rock You | Rocks
album-man: The Man Who Sold the World | The Man-Machine | The Man Who | Boys Don't Cry | Boy | Iron Man | Boys for Pele | Man on the Moon | Journeyman | Lucky Man
album-light: The Dark Side of the Moon | Ride the Lightning | White Light/White Heat | Fear of the Dark | Darkness on the Edge of Town | Dark Passion Play | Wasting Light | Remain in Light | The Dark | Light Years | Lights Out | Darklands
album-vehicle: Yellow Submarine | Led Zeppelin | Car Wheels on a Gravel Road | Blue Train | The Cars | Slow Train Coming | Rocket to Russia | Mystery Train | Rockets
album-home: Bringing It All Back Home | Houses of the Holy | Home | Jailhouse Rock | Our House | Welcome Home | The House of Blue Light | Coming Home
album-metal: Metallica | Diamond Dogs | British Steel | Heavy Metal Thunder | Heart of Gold | Crystal Ball | Love Over Gold | Diamonds and Pearls | Steel Wheels | Iron Man | Ruby Vroom | Pearl | Metal Box | Fool's Gold | Kings of Metal | Iron Maiden | Iron Fist | Diamond Life
"""))

FIVE = {k: v[0] for k, v in table("""
by-police: Shambelle
by-megadeth: Set the World Afire
albums-cooper-meat-loaf: DaDa
members-glam-metal: Pete Willis
members-folk-rock: Joey Covington
members-glam: Mickey Finn
act-american: Moby Grape
act-irish: Horslips
act-french: Magma
act-italian: Area
act-iberian: Triana
act-benelux: The Outsiders
act-brazilian: Secos & Molhados
act-argentine: Vox Dei
act-mexican: Los Dug Dug's
act-swedish: Träd, Gräs och Stenar
act-finnish: Hurriganes
act-central-europe: The Plastic People of the Universe
act-soviet: Zvuki Mu
act-asia-africa: Witch
band-1960s: The Chocolate Watchband
band-1970s: Pere Ubu
band-1980s: Galaxie 500
band-1990s: The Dismemberment Plan
band-2000s: Wolf Parade
band-2010s: Parquet Courts
act-body: Bad Livers
act-place: Modern English
act-weapon: Spear of Destiny
act-death: The Dead Milkmen
act-family: Mother Earth
act-religion: Christian Death
act-clothes: The Leather Nun
act-time: Late of the Pier
act-space: Comets on Fire
act-storm: Tempest
act-and: Flotsam and Jetsam
act-girl: Girls Against Boys
act-man: Man or Astro-man?
act-vehicle: Camper Van Beethoven
act-metal: Silver Apples
act-monster: Goblin
act-water: The Sea and Cake
act-fire: Fire
act-building: The House of Love
act-instrument: Drums and Tuba
act-nature: The Grass Roots
act-light: The Lightning Seeds
act-medicine: The Germs
act-job: Bad Astronaut
act-crazy: Mad River
act-size: Giant Sand
act-letter-j: Jawbreaker
act-letter-k: Kaleidoscope
act-letter-v: The Vaselines
act-letter-xyz: Young Marble Giants
act-letter-q: Q65
act-letter-o: The Only Ones
act-letter-u: U.K.
act-letter-i: It Bites
act-letter-n: Neu!
act-letter-e: Eloy
act-letter-w: The Wipers
act-letter-l: Los Lobos
song-royal: Queen of the Highway
song-fire: Fire of Unknown Origin
song-water: Echo Beach
song-storm: Here Comes the Rain Again
song-sun: Set the Controls for the Heart of the Sun
song-moon: The Killing Moon
song-night: Night Moves
song-god: Heaven Is in Your Mind
song-monster: Zombie Dance
song-kill: Die, Die My Darling
song-dance: Safety Dance
song-vehicle: Cadillac Walk
song-road: Thunder Road
song-city: Detroit Breakdown
song-country: Vietnamese Baby
song-girl: Girl of My Dreams
song-man: Tin Soldier Man
song-home: The House at Pooneil Corners
song-money: Free Money
song-clothes: Bell Bottom Blues
song-time: 16 Days
song-dream: I Had Too Much to Dream (Last Night)
song-weapon: I'm the Gun
song-crazy: Madman Across the Water
song-run: Keep on Running
song-cry: 96 Tears
song-light: White Light/White Heat
song-man-name: Jimmy Jimmy
song-hello: Hello Hooray
song-flower: Marigold
song-instrument: Drums in the Night
song-family: Uncle John's Band
song-drug: The Needle and the Damage Done
song-media: Radio, Radio
song-compass: West of the Fields
song-metal: Sapphire Bullets of Pure Love
song-building: Green Door
song-world: World Shut Your Mouth
song-life: Life During Wartime
song-free: Free Range
song-baby: Baby's on Fire
song-blues: Dead Shrimp Blues
song-question: (What's So Funny 'bout) Peace, Love and Understanding
song-repeat: Neat Neat Neat
song-letter-j: Jocko Homo
song-letter-k: Kool Thing
song-letter-v: Virginia Plain
song-letter-u: Uncontrollable Urge
song-letter-qxz: X Offender
song-alone: Alone Again Or
song-beautiful: Beautiful World
song-old-young: Young Man Blues
song-big-little: Little Johnny Jewel
song-party: All Tomorrow's Parties
song-kiss: Kiss Off
song-smile: Laughing Stock
song-forever: Never Understand
song-today: Tomorrow, Wendy
song-sweet: Sweet Bird of Youth
song-fool: The Fool
song-wild: Wild in the Streets
song-magic: This Magic Moment
song-break: Breakdown
song-lost: Lost in the Flood
song-stop: Stop Your Sobbing
song-soul: Soul Kitchen
song-believe: Believe It or Not
song-good-bad: Good Day Today
song-happy-sad: Happy House
song-hot-cold: Hot Topic
song-fly: Fly on the Windscreen
song-stone: Stone Dead Forever
song-high-low: High School Confidential
song-song: This Is Not a Love Song
song-school: The Headmaster Ritual
album-1960s: Forever Changes
album-2000s: Turn On the Bright Lights
album-2010s: Benji
album-2020s: Ants From Up There
album-1969: Trout Mask Replica
album-1971: Tago Mago
album-1973: Raw Power
album-1975: Another Green World
album-1977: Marquee Moon
album-1979: Entertainment!
album-1980: Crocodiles
album-1984: Double Nickels on the Dime
album-1987: Locust Abortion Technician
album-1991: Laughing Stock
album-1994: Welcome to Sky Valley
album-1997: Dig Me Out
album-animal: Rain Dogs
album-body: Hearts and Bones
album-woman: Nico
album-night: Night Time
album-fire: Burning From the Inside
album-water: Ocean Rain
album-death: Death Church
album-city: Berlin
album-country: Americana
album-god: Heaven Up Here
album-food: Ogdens' Nut Gone Flake
album-royal: King of America
album-calendar: Black Sunday
album-love: Love It to Death
album-world: The World Won't Listen
album-dream: Dreamtime
album-weapon: Bullet
album-moon: Pink Moon
album-rock: Rock Bottom
album-man: The Boy With the Arab Strap
album-light: Darklands
album-vehicle: Submarine Bells
album-home: The House of Blue Light
album-metal: Metal Box
called-john: John Weinzierl
called-david: Dave Vanian
called-paul: Paul Leary
called-mike: Mike Watt
called-chris: Chris Cutler
called-tom: Tom Verlaine
called-steve: Steve Hillage
called-james: Jimmy Destri
called-peter: Peter Hammill
called-mark: Mark E. Smith
called-robert: Robert Quine
called-brian: Brian Robertson
called-nick: Nick McCabe
called-joe: Joe Lally
called-jeff: Jeff Pezzati
called-matt: Matt Lukin
called-tony: Tony Conrad
called-richard: Richard Hell
called-charlie: Charlie Benante
""").items()}
