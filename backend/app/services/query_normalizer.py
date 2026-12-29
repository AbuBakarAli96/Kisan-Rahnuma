"""Conservative offline spelling correction and agricultural phrase normalization."""
import re
import unicodedata
from functools import lru_cache

# Common farmer phrases, including a limited, deliberately explicit Roman Urdu vocabulary.
WORDS={
 'croo':'crop','crp':'crop','cropp':'crop','isssue':'issue','isue':'issue','problm':'problem','probem':'problem',
 'wheet':'wheat','whaet':'wheat','weat':'wheat','whet':'wheat','wheatt':'wheat','whteat':'wheat','wheattt':'wheat',
 'rize':'rice','rise':'rice','rcie':'rice','ric':'rice','padi':'paddy','pady':'paddy','padyy':'paddy',
 'cotten':'cotton','cottn':'cotton','coton':'cotton','cottonn':'cotton','cottan':'cotton','cotn':'cotton',
 'gandum':'wheat','gandam':'wheat','gandhum':'wheat','gehu':'wheat','gehun':'wheat',
 'chawal':'rice','dhaan':'rice','dhan':'rice','kapas':'cotton','kapaas':'cotton',
 'strips':'stripes','strip':'stripe','strpes':'stripes','strps':'stripes','strpie':'stripe',
 'grouth':'growth','groth':'growth','growt':'growth','grwth':'growth','grouwth':'growth',
 'leavs':'leaves','leafs':'leaves','leves':'leaves','leefs':'leaves','leav':'leaf','leef':'leaf',
 'yelw':'yellow','yelow':'yellow','yelllow':'yellow','yello':'yellow','yeloo':'yellow','yelloow':'yellow','yellw':'yellow',
 'patche':'patches','paches':'patches','pach':'patch','ptches':'patches','spotes':'spots','spoots':'spots',
 'noew':'now','vry':'very','veery':'very','cuting':'cutting','hart':'heart','hoperburn':'hopperburn','curley':'curly','frm':'from','plz':'please','pls':'please','wat':'what','wht':'what','hw':'how','shud':'should','u':'you',
 'fertlizer':'fertilizer','fertiliser':'fertilizer','fertiliserz':'fertilizer','fertlizr':'fertilizer','fertlizerr':'fertilizer','ferlizer':'fertilizer','fertliser':'fertilizer',
 'ureea':'urea','ureya':'urea','urya':'urea','nitrogn':'nitrogen','nitorgen':'nitrogen','phosphorous':'phosphorus',
 'irigaton':'irrigation','irrigaton':'irrigation','irigation':'irrigation','irrigtion':'irrigation','irrgation':'irrigation',
 'watr':'water','waterr':'water','wataring':'watering','weating':'watering','wattering':'watering',
 'diseas':'disease','desease':'disease','disses':'disease','desese':'disease','insectes':'insects','insekt':'insect',
 'whitfly':'whitefly','whitflie':'whitefly','whitflies':'whiteflies','whitefli':'whitefly','whtefly':'whitefly',
 'aplids':'aphids','aphidss':'aphids','bllworm':'bollworm','bollwrom':'bollworm','mealybugg':'mealybug','jasssid':'jassid',
 'harvst':'harvest','harvist':'harvest','harvasting':'harvesting','harvestng':'harvesting',
 'storag':'storage','stroage':'storage','storge':'storage','germnaton':'germination','germinaton':'germination','germnation':'germination',
 'sead':'seed','seedsz':'seeds','yeld':'yield','yeild':'yield','yiled':'yield','weads':'weeds','weeed':'weed','sowng':'sowing',
 'peelay':'yellow','peele':'yellow','pelay':'yellow','peeli':'yellow','pila':'yellow','peela':'yellow','zard':'yellow',
 'patay':'leaves','pattay':'leaves','patte':'leaves','pattay':'leaves','pata':'leaf',
 'fasal':'crop','fsl':'crop','pani':'water','paani':'water','khad':'fertilizer','khaad':'fertilizer','keera':'insect','keeray':'insects','kire':'insects','keeron':'insects',
 'daag':'spots','dhabbay':'patches','dhabay':'patches','dhabe':'patches','dhabbe':'patches','bimari':'disease','bemari':'disease','dawa':'treatment','dawai':'treatment',
 'beej':'seed','boyai':'sowing','buwai':'sowing','katai':'harvest','paidawar':'yield','ghas':'weeds','ghaass':'weeds','jari':'weeds',
}
PHRASES=[
 (r'\b(?:barh|barrh|badh)\s*(?:nahi|nai|ni)\s*(?:rahi|raha|rhi|rha)\b','not growing'),
 (r'\b(?:barh|barrh|badh)\s*(?:kam|kum)\b','slow growth'),
 (r'\b(?:growth|growing)\s+(?:kam|kum|bohat kam|boht kam)\b','slow growth'),
 (r'\b(?:pani|water)\s+(?:kab|kitna|kitni)\b','when to water'),
 (r'\b(?:kab|kitna|kitni)\s+(?:pani|water)\b','when to water'),
 (r'\b(?:khad|khaad|fertilizer)\s+(?:kitni|kitna|konsi|kaunsi)\b','which fertilizer'),
 (r'\b(?:konsi|kaunsi|kitni|kitna)\s+(?:khad|khaad|fertilizer)\b','which fertilizer'),
 (r'\b(?:paidawar|yield)\s+(?:kaise|kesay|kese|kaisy)\s+(?:barhaen|barhaye|barhayein|barhain|barhao)\b','increase yield'),
 (r'\b(?:fasal|crop)\s+(?:kab)\s+(?:katai|katni|katein)\b','when to harvest crop'),
 (r'\b(?:kia|kya)\s+(?:karu|karoon|karen|karain|krun|kron|karo)\b','what should i do'),
 (r'\b(?:kaise|kesay|kese|kaisy)\b','how'),
 (r'\b(?:mujhe|mjy|mujhay)\b','i need'),
 (r'\b(?:meri|mera|mere)\b','my'),
 (r'\b(?:nahi|nai|nahin)\b','not'),
 (r'\b(?:bohat|boht|bahut)\b','very'),
 (r'\b(?:kam|kum)\b','low'),
 (r'\b(?:chotay|chote|choti|chota)\b','small'),
 (r'\b(?:sookh|sukh)\s*(?:rahi|raha|rhe|gayi|gaye|gya)\b','drying'),
 (r'\b(?:ho rahe|ho rahi|ho gaye|ho gai|ho gaya|hain|hai|hy)\b','are'),
 (r'\bwhite\s*flies\b','whiteflies'),
 (r'\b(?:stem\s*borer|stem-borer)\b','stem borer'),
 (r'\bleaf\s*hopper\b','leafhopper'),
 (r'\bplanthopper\b','planthopper'),
 (r'\bmealy\s*bug\b','mealybug'),
 (r'\b(?:dead\s*heart|dead-heart)\b','deadheart'),
 (r'\b(?:white\s*head|white-head)\b','whitehead'),
 (r'\b(?:new|old|younger|older|upper|lower) leave\b',''), # special preservation below
]
VOCAB=set('wheat rice cotton paddy leaf leaves yellow yellowing patches stripes stripe rust growth growing stunted stunting brown green pale powder pustules planting sowing seed seedling seedlings fertilizer nitrogen phosphorus potassium sulfur deficiency nutrient nutrients irrigation watering harvest harvesting storage drying moisture germination emergence insects insect whitefly whiteflies aphid aphids thrips borer stem planthopper leafhopper jassid mealybug mites bollworm curled curling wilt wilting mosaic virus blight sheath mildew smut tan roots root disease diseases weeds weeding herbicide pesticide fungus fungal transplant transplanting tiller tillering salinity saline drainage yield productivity harvest farmer agriculture grain grains panicle panicles bolls boll spraying treatment resistant prevention'.split())
# Never rewrite short/common English terms or facts such as amounts, times or locations.
KEEP=set('where when how what why which with within without water was were they their them there this that these those our yours some same only not no very more many less much small slow normal soil field fields farm farms green red blue white brown black gold day days month months week weeks year years old new age weather price market computer phone password router rice rise nice like time lime role rust just want need know rain read yield dry die died dead low high now down flower flowers harvest hard warm cool heat date late rate crop crops leaf leaves left right good bad better seed food feed weed weeds grew grow grown grower grower test west east north south open close cold told sold fold kind find fine line shine wine take make bake care scare share plant plants plan plans stand stands starts stars stop step help hello yellow shallow shadow ground around pound found count mount cotton button bottom carton reason season sooner later brown crown drown water matter wetter better letter setter'.split())
KEEP.update('hi hey hello salam assalam assalamu alaikum assalamualaikum morning afternoon evening night goodbye yeah yep nope wrong something anything help issue issues problem problems trouble matter sick unwell facing experiencing flat strange unusual unfamiliar dying death emergence abnormally unusually tall pale deep shallow save saving cutting damage damaged disease changes change planting planted seedbed compare field today yesterday tomorrow early late nearby under over above below between through without across around very few missing symptoms symptom develop develops developing diagnosis cause causes treatment treatments trained label labels certified protection technology ratio rate actual affected planted applying sprayed remains remain working development develop developing stress depth direct variety rotation nursery field leaves small shorter tall taller falling fallen turning turned holes patches stem stems flowers flowering bolls boll guide help care cost price weather rain forecast normal growing not growth slowly properly enough very useful solution issue problem black white root roots burnt burn burning yellowing compared compare well under over between water too dry wet weak healthy wilt damp strong sticky inside outside'.split())
VOCAB.update('lodging fusarium verticillium bakanae smut leaffolder armyworm nematode nematodes germination fertilizer irrigation transplanting seedbed threshing flowering tillering drainage seedling damping'.split())
VOCAB.update(w for w in WORDS.values() if ' ' not in w)
@lru_cache(maxsize=8192)
def _dist(a,b):
    # Restricted Damerau-Levenshtein, handles extra/missing/reversed characters.
    n,m=len(a),len(b)
    prev2=None; prev=list(range(m+1))
    for i,x in enumerate(a,1):
        curr=[i]+[0]*m
        for j,y in enumerate(b,1):
            curr[j]=min(prev[j]+1,curr[j-1]+1,prev[j-1]+(x!=y))
            if prev2 is not None and j>1 and x==b[j-2] and a[i-2]==y: curr[j]=min(curr[j],prev2[j-2]+1)
        prev2,prev=prev,curr
    return prev[-1]
@lru_cache(maxsize=4096)
def correct_word(word):
    if word in WORDS: return WORDS[word] if word!='rise' else word
    if word in KEEP or word in VOCAB or len(word)<4: return word
    # Correct only unambiguous, nearby agricultural terms.
    collapsed=re.sub(r'(.)\1{2,}',r'\1\1',word)
    if collapsed in VOCAB: return collapsed
    max_d=1 if len(word)<=6 else 2
    choices=[]
    for std in VOCAB:
        if abs(len(word)-len(std))>max_d or (word[0]!=std[0] and len(word)<6): continue
        d=_dist(word,std)
        if d<=max_d: choices.append((d,std))
    choices.sort()
    if not choices or (len(choices)>1 and choices[0][0]==choices[1][0]): return word
    return choices[0][1]
@lru_cache(maxsize=1024)
def normalize(text):
    t=unicodedata.normalize('NFKC',str(text)).lower().replace('–','-').replace('—','-')
    for pat,sub in PHRASES[:-1]: t=re.sub(pat,sub,t)
    t=re.sub(r'\brise (?=crop|plant|field|paddy|seed|leaves)', 'rice ',t)
    t=re.sub(r'\b[a-z]+\b',lambda m:correct_word(m.group()),t)
    # Phrase normalization after spelling correction too.
    for pat,sub in PHRASES[:13]: t=re.sub(pat,sub,t)
    t=re.sub(r'\bdead heart\b','deadheart',t)
    t=re.sub(r'\b(?:new|old|younger|older|upper|lower) leave\b',lambda m:m.group()+'s',t)
    t=re.sub(r'\b(?:leaf|leaves) (?:are )?(?:turning|became|become) yellow\b','leaves yellow',t)
    t=re.sub(r'\b(?:not (?:grow|growing|developing)|growth (?:very )?low|low growth|growth rate (?:is )?(?:very |so |too )?(?:small|low|slow)|(?:grow|growing) (?:at |on )?(?:a )?(?:very )?(?:low|slow) (?:rate|ratio)|not growing (?:properly|well|normally))\b','slow growth',t)
    t=re.sub(r'\b(?:not developing|not getting taller|not increasing in size|not gaining height)\b','slow growth',t)
    return re.sub(r'\s+',' ',t).strip()[:800]
