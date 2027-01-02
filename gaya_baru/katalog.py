"""Every picture the engine can draw by itself. names = words that name what is seen, with ! the ones that are the event itself; also = weaker words that fit it; longest = seconds it stays interesting."""
def _(set_, sees, hit, names='', also='', longest=4.5): c = lambda q: [w.strip('!') for w in q.split()]; return dict(set=set_, sees=sees.replace('!', ''), hit=hit.replace('!', ''), names=c(names), also=c(also), event=[w[1:] for w in (names + ' ' + also).split() if w[0] == '!'], longest=longest)
AKSI = dict(
    host_wash=_('wash', 'The host speaks to the viewer in the wash house while the washerwoman works behind him', 'the peak of his gesture', longest=6),
    show_dolly=_('wash', 'The washerwoman holds a washing dolly (a wooden pole with five peg legs) up to the viewer and turns it', 'the dolly turns', 'dolly legs peg pegs', 'pole stick tool machine wooden'),
    light_fire=_('wash', 'The washerwoman kneels and lights the fire under the big copper pot', 'the fire catches', 'fire !lit !light burn burned coal flame flames', 'heat hot matches'),
    boil_wash=_('wash', 'The washerwoman stirs white clothes in a steaming, boiling copper pot', 'the water comes to a strong !boil', '!boil !boiled !boiling !boils pot copper steam steaming stir stirred whites', 'hot water', 5),
    twist_dolly=_('wash', 'The washerwoman twists the dolly through wet clothes in a wooden tub', 'one full !twist', '!twist !twisted !twisting !scrub !scrubbed tub clothes laundry dolly pounded', 'wash washed washing arms hand hours', 5),
    tub_close=_('wash', 'Close view into the tub: the dolly churns clothes and suds', 'one full twist', 'tub suds soap soapy dolly churn churned clothes', 'water dirt dirty again'),
    mangle_start=_('wash', 'The host turns the big wheel of a mangle and its two rollers pull a wet sheet through', 'the wheel starts to !turn', 'mangle wringer handle !crank !cranked rollers roller', 'wheel !turn !turned machine iron', 5),
    squeeze_water=_('wash', 'Close view: the rollers squeeze water out of the sheet into a bucket', 'more water runs out', '!squeeze !squeezed !wring !wrung rollers sheet sheets bucket', 'water !press !pressed dripping wet', 4),
    rain_window=_('wash', 'Rain beats on the window', 'rain', 'rain rained raining rainy storm', 'wet weather winter', 3.5),
    days_pass=_('wash', 'Days and nights race past the window', 'the first night falls', 'days nights week weeks', 'day night hours', 4),
    hang_indoors=_('wash', 'The host hauls a rack of wet clothes up to the ceiling with a rope while it rains outside', 'the rack goes up', 'dry dried drying !hang !hung !hanging indoors ceiling rack overhead', 'rope line clothes head'),
    washday_wide=_('wash', 'The whole wash house at work: one twists the dolly, one turns the mangle', 'one full twist', 'washday laundry washing wash', 'work worked family everyone women house monday', 5),
    host_kitchen=_('kitchen', 'The host speaks to the viewer in the old kitchen, in front of the hearth', 'the peak of his gesture', longest=6),
    kitchen_wide=_('kitchen', 'The whole kitchen: a dog runs in a wheel on the wall, a rope turns the spit, the cook bastes the meat', 'the cook pours fat over the meat', 'kitchen kitchens cook cooked cooks rope', 'machine wheel house dinner', 5),
    dog_runs=_('kitchen', 'Close view: a small long dog runs inside the wheel', 'the dog runs', 'dog dogs paws breed', '!ran !run !running wheel legs engine !trotted'),
    meat_turns=_('kitchen', 'Close view: a joint of meat turns on the spit over the open fire', 'the meat turns', 'meat beef roast roasted roasting spit joint fire flames', 'hours dinner !turned !turning heat'),
    baste=_('kitchen', 'The cook scoops hot fat from the pan and pours it over the meat', 'the fat pours', 'fat dripping drippings !pour !poured !baste !basted ladle pan', 'cook spoon juices meat', 5),
    dog_waits=_('kitchen', 'A second dog sleeps in a basket by the hearth and wakes up', 'it opens its eyes and lifts its head', 'dog dogs basket', '!slept !sleep rest rested shift shifts second another'),
    host_street=_('street', 'The host speaks to the viewer on a Victorian street at dusk, people pass behind him', 'the peak of his gesture', longest=6),
    host_strolls=_('street', 'The host walks towards the viewer down the street and talks', '', longest=6),
    host_walks=_('street', 'The host walks along the street, seen from the side', '', 'walk walked walking miles steps', 'street streets foot went route rounds lamplighter lamplighters'),
    host_runs=_('street', 'The host runs along the street, seen from the side', '', 'run ran running hurry hurried rush rushed late', 'fast chase street', 4),
    crowd=_('street', 'A busy street full of working people, ladies, gentlemen and children', '', 'people crowd crowds crowded everyone workers city cities london town thousands millions', 'street streets busy factory', 5),
    carry_pole=_('street', 'The host walks down the street at dusk with a very long pole on his shoulder', '', 'pole stick carried', 'rounds walked job dawn morning bamboo lamplighter lamplighters', 4.2),
    tap_window=_('street', 'The host taps an upstairs window with a very long pole', 'the first !tap hits the glass', '!tap !tapped !tapping !knock !knocked knocker window windows !rattled', 'pole alarm glass clock', 5),
    sleeper_wakes=_('street', 'Behind an upstairs window a candle is lit and a sleeper in a nightcap yawns', 'the candle lights up', '!wake !woke !waking !awake sleep slept asleep sleeper candle candles bed !yawned bedroom', 'night up window', 5),
    tip_cap=_('street', 'The host, holding his long pole, touches his cap in greeting', 'he touches the cap', '!thanks !thank goodbye !greeted !greeting cap', 'polite hello farewell', 4),
    lamp_lit=_('street', 'The host lights a gas street lamp with a long pole that has a flame at its tip', 'the lamp lights up', 'lamp lamps lamplighter lamplighters gas gaslight gaslights gaslit !glow', '!light lights !lit dark darkness pole flame', 5),
    lamp_out=_('street', 'The host reaches up with his pole and puts a gas street lamp out', 'the lamp goes dark', '!extinguished !extinguish !extinguishing !snuffed', '!out lamp lamps lamplighter dawn morning dark gas', 4.5),
    news_boy=_('street', 'A newspaper boy waves a paper and shouts', 'he waves the paper and shouts', 'newspaper newspapers paper papers news newsboy newsboys !shout !shouted !shouting', 'boy boys child children sold sell selling'),
    flower_girl=_('street', 'A flower girl with a basket holds out a small bunch of flowers', 'she holds out the flowers', 'flower flowers violets bunch roses', 'girl girls child children !sold !sell !selling basket'))
WIDE = dict(wash='washday_wide', kitchen='kitchen_wide', street='crowd')      # the place at work: fits a line that names nothing in particular
TALK = dict(wash='host_wash', kitchen='host_kitchen', street='host_street'); SPEAKS = ('host_wash', 'host_kitchen', 'host_street', 'host_strolls')
GEST = dict(open='spreads both hands, explaining', you='points straight at the viewer', big='hands wide apart: something big or many', small='hands close together: something small', me='hand on his chest', shrug='shoulders up, palms out: a question or a surprise', hip='hand on the hip, one hand open: the ending')
PLACES = dict(wash='a British wash house about 1880', kitchen='a big British kitchen of about 1700 to 1850, with an open hearth, a spit and a turnspit dog', street='a street of terraced houses in a Victorian town, about 1870 to 1900, at dusk or dawn')
