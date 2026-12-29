"""Local conversational hybrid RAG. ML labels query intent, not disease diagnosis.
The curated documents are the sole authority for practical agricultural guidance.
"""
import re

CROPS={'wheat':r'wheat|gandum|gehu|gehun','rice':r'rice|paddy|chawal|dhan','cotton':r'cotton|kapas'}
OTHER=r'maize|corn|potato(?:es)?|tomato(?:es)?|sugarcane|mango|onion|chickpea|mustard|barley|vegetables'
GREETING=r'(?:hi|hello|hey|salam|assalam[ -]?o[ -]?alaikum|assalamualaikum|assalamu alaikum|good morning|good afternoon|good evening|good night)[!. ]*'
OFF_TOPIC=r'\b(?:password|router|laptop|computer|phone|cricket|football|movie|politics|bitcoin|programming|coding|market price|sell price|stock price)\b'
FOLLOW=r'\b(?:what (?:should|can) i do|how (?:do|can|should) i|how (?:to|can i) (?:treat|control|prevent)|what treatment|what solution|it|this|that|them|these|they|yes|no|normal|weeks?|days?|months?|old|new|young|few|many|all|some|entire|spreading|stage|tillering|seedling|flowering|transplant|planted)\b'
from .query_normalizer import normalize
from .extended_topics import extended_topics
from .farm_calculator import farm_calculation

CROP_CHOICES=['Wheat','Rice','Cotton']
SYMPTOM_CHOICES=['Yellow leaves','Leaf spots','Slow growth','Visible insects','Wilting','Something else']
INTRO_CHOICES=['Yellow leaves','Leaf spots','Slow growth','Visible insects','Irrigation','Fertilizer','Sowing','Harvesting']
# These words describe a request for help, not an observable field symptom.
# A vague message should start a conversation rather than trigger a crop-care article.
VAGUE_WORDS=set(('wheat rice cotton paddy crop crops plant plants field fields farm farming '
    'my the a an i me we our you it this that there some any one all several many '
    'is are am was were have has had do does did got get getting having can could would '
    'should may might will want need please help advice advise tell ask question questions '
    'about for on in with to of and but or as at from so very not something anything '
    'issue issues problem problems trouble wrong matter bad good okay ok fine sick unwell '
    'affected happening going what how why new else assistance solution solutions '
    'more another much really bit little facing face experiencing ').split())

def vague_request(text):
    words=re.findall(r'[a-z]+|\d+', text.lower())
    return bool(words) and all(w in VAGUE_WORDS for w in words)

def greeting_text(current,period):
    if re.match(r'(?:salam|assalam)',current): return 'Wa Alaikum Assalam!'
    explicit=re.match(r'good (morning|afternoon|evening|night)',current)
    if explicit and explicit.group(1)!='night': return 'Good '+explicit.group(1)+'!'
    return {'morning':'Good morning!','afternoon':'Good afternoon!','evening':'Good evening!'}.get(period,'Hello!')

def find_crops(text):
    return [crop for crop,pat in CROPS.items() if re.search(r'\b(?:'+pat+r')\b',text,re.I)]

def has(text,pattern): return bool(re.search(pattern,text,re.I))

def positive(text):
    # Negative observations must not themselves generate a disease match.
    return re.sub(r'\b(?:no|without|not(?: any)?)\s+(?:visible\s+|any\s+|raised\s+|yellow\s+|orange\s+|brown\s+|white\s+)*(?:stripes?|spots?|patches?|insects?|pests?|whiteflies|aphids?|powder|rust|weeds?|curling|wilting|waterlogging|standing water|yellowing)\b',' ',text)

def detect_topics(crop,text):
    t=positive(text)
    topics=[]
    def add(topic,pattern):
        if has(t,pattern) and topic not in topics: topics.append(topic)
    if crop=='wheat':
        add('stripe_rust',r'\b(?:stripe rust|yellow rust|yellow\s+(?:orange\s+)?stripes?|stripes?\s+(?:are|is|look|looks)?\s*yellows?|yellow lines?|yellow-orange stripes?)\b')
        add('leaf_rust',r'\b(?:leaf rust|orange[- ]brown (?:spots?|pustules?)|rusty pustules|scattered orange)\b')
        add('mosaic',r'\b(?:mosaic|mottled|mottling|virus)\b')
        add('smut',r'\b(?:smut|black (?:heads?|ears?|spikes?|powder|grains?))\b')
        add('mildew',r'\b(?:powdery mildew|white (?:powder|coating|fungus)|gray powder)\b')
        add('tan_spot',r'\b(?:tan spot|brown (?:spots?|lesions?|marks?)|yellow halo)\b')
    if crop=='rice':
        add('blast',r'\b(?:blast|diamond[- ]shaped|spindle[- ]shaped|spindle lesions|pointed lesions)\b')
        add('sheath_blight',r'\b(?:sheath blight|sheath lesions|gray green lesions|spots near water level)\b')
        if 'sheath_blight' not in topics: add('blight',r'\b(?:bacterial blight|leaf blight|blight|water[- ]soaked streaks)\b')
        add('stem_borer',r'\b(?:stem borers?|stemborers?|deadheart|whitehead|central (?:shoot|tiller) (?:dry|dies|dead)|holes? in (?:the )?stem)\b')
        add('planthopper',r'\b(?:planthoppers?|hopperburn|hopper burn|brown hoppers?)\b')
        if 'blast' not in topics: add('brown_spot',r'\b(?:brown spots?|round (?:brown )?(?:spots?|lesions?)|oval (?:brown )?(?:spots?|lesions?))\b')
        add('zinc',r'\b(?:zinc|khaira|dusty brown spots?)\b')
        add('salinity',r'\b(?:salinity|saline|salty|salt stress)\b')
    if crop=='cotton':
        add('whitefly',r'\b(?:whitefly|whiteflies|white (?:insects?|bugs?|flies)|sticky (?:leaves|leaf)|honeydew)\b')
        add('thrips',r'\bthrips\b')
        add('bollworm',r'\b(?:bollworms?|pink worms?|worms? in (?:the )?bolls?)\b')
        add('curl',r'\b(?:leaf curl|curling leaves|leaves curl(?:ing)?|curled leaves)\b')
        add('wilt',r'\b(?:wilt|wilting|droop(?:ing)?|plants? (?:are )?dying|root rot)\b')
        add('jassid',r'\b(?:jassids?|leafhoppers?|hopperburn|hopper burn|yellow leaf edges)\b')
        add('mealybug',r'\b(?:mealybugs?|cottony insects?|fluffy white insects?|white cottony)\b')
        add('mites',r'\b(?:mites?|webbing|spider webs?|bronzing)\b')
        add('boll_drop',r'\b(?:shedding|fruit drop|boll drop|(?:bolls?|buds?|flowers?) (?:are )?(?:falling|dropping|shed)|(?:falling|dropping) (?:bolls?|buds?|flowers?))\b')
    add('aphid',r'\b(?:aphids?|greenbugs?|green insects?|green bugs?)\b')
    add('nitrogen',r'\b(?:nitrogen|urea)\b')
    add('growth',r'\b(?:stunt(?:ed|ing)?|poor growth|slow(?:ly)? (?:growth|growing)|(?:grow|grows|growing) (?:very )?slow(?:ly)?|growth|not grow(?:ing)?|small (?:plants?|crop)|short (?:plants?|crop)|low tillering|few tillers|weak (?:plants?|crop)|plants? (?:are |is )?(?:(?:too|very) )?small|growing (?:very )?slow)\b')
    add('yellowing',r'\b(?:yellow(?:ing|ish)?|pale|chlorosis|discolou?r(?:ed|ation)?|yellow patches|yellow leaves)\b')
    add('weeds',r'\b(?:weeds?|weeding|unwanted plants?|grass(?:es)? between)\b')
    add('water',r'\b(?:irrigat(?:e|ion|ing)|watering|waterlog(?:ged|ging)|flood(?:ed|ing)?|water stress|dry soil|soil (?:is )?(?:too )?(?:wet|dry)|standing water|drainage|drought|water (?:requirements?|need|the crop)|(?:how often|when|how much|what time).{0,35}water|water (?:when|how much)|water schedule|irrigation schedule)\b')
    add('nutrient',r'\b(?:fertili[sz](?:er|ation|e)|nutrients?|deficien(?:cy|t)|phosphorus|potassium|sulfur|sulphur)\b')
    add('planting',r'\b(?:when to (?:sow|plant|transplant)|(?:when|what time|what month|which month).{0,25}(?:sow|plant|transplant)|how to (?:sow|plant|grow)|sowing|seed (?:rate|variety)|variet(?:y|ies)|best seed|planting (?:date|time|season|method)|spacing|seedbed|seed rate|(?:sow|plant) (?:wheat|rice|cotton)|how to start (?:wheat|rice|cotton)|grow (?:wheat|rice|cotton))\b')
    add('harvest',r'\b(?:harvest(?:ing|ed)?|thresh(?:ing)?|picking|pick cotton|cut(?:ting)? (?:the )?crop|ripe grains?|maturity|mature (?:grain|crop)|when to cut)\b')
    add('storage',r'\b(?:stor(?:e|age|ing)|drying (?:the )?grain|grain moisture|warehouse|damp grain|preserve grain|post[- ]harvest|mould|mold)\b')
    add('germination',r'\b(?:germinat(?:ion|ing|e)|sprout(?:ing)?|poor emergence|not (?:coming up|sprouting|germinating)|gaps in rows|seed(?:s)? (?:did|do|are) not)\b')
    add('seed',r'\b(?:seed quality|certified seed|which seed|best seed|seed test|seed selection|seed(?:s)? for sowing)\b')
    add('yield',r'\b(?:yield|production|productivity|more grain|more bolls|increase harvest|empty grains|low output|less grain|less bolls|no grains?|grain(?:s)? (?:not filling|empty)|empty heads?|reduce(?:d)? harvest)\b')
    add('soil',r'\b(?:soil test|soil fertility|soil health|organic matter|manure|compost|soil preparation)\b')
    add('root',r'\b(?:root rot|root damage|black roots?|roots? (?:are )?(?:black|rotting)|root galls?)\b')
    add('pest',r'\b(?:pests?|insects?|bugs?|worms?|hopper|borer|mites?|leaf rollers?|caterpillars?|chewed leaves|eaten leaves|holes? in (?:the )?leaves|leaf holes)\b')
    add('disease',r'\b(?:disease|infection|fungus|fungal|lesions?|spots?|rot|sick plants?|dying leaves|drying leaves|damaged leaves)\b')
    for t in extended_topics(crop, text):
        if t not in topics: topics.append(t)
    return topics

def expanded(text,topics):
    terms={'stripe_rust':'yellow stripe rust elongated pustules','yellowing':'yellow leaves patches chlorosis discoloration','growth':'slow growth stunted plants small plants poor establishment low tillering','whitefly':'whitefly whiteflies sticky honeydew leaves','brown_spot':'brown spot round oval lesions','blast':'blast spindle diamond shaped pointed lesions','weeds':'weed competition weeds weeding','water':'irrigation watering water moisture drainage','nutrient':'fertilizer nutrient deficiency','nitrogen':'nitrogen pale older leaves','zinc':'zinc deficiency','leaf_rust':'leaf rust orange pustules','planting':'planting sowing seeds variety establishment','harvest':'harvest ripe maturity grain picking','storage':'dry storage grain moisture bags','germination':'seed germination emergence sprouting seedling','yield':'production yield productivity','soil':'soil fertility soil test nutrient root','seed':'seed quality recommended certified seed','stem_borer':'stem borer deadheart whitehead central shoot','planthopper':'planthopper hopperburn','sheath_blight':'sheath blight gray sheath lesions','tan_spot':'tan spot brown spots yellow halo','smut':'loose smut black head','mildew':'white powdery mildew','jassid':'jassid leafhopper margins','mealybug':'mealybug cottony insects','mites':'mites webbing bronzing','boll_drop':'buds flowers bolls shedding'}
    return text+' '+' '.join(terms[t] for t in topics if t in terms)

def merge_context(crop,current,prior,crops):
    prior=normalize(prior or '')
    prior_crops=find_crops(prior)
    if not prior or (prior_crops and crop not in prior_crops): return current
    crop_only=bool(re.fullmatch(r'(?:my\s+)?(?:'+CROPS[crop]+r')[.! ]*',current,re.I))
    now_topics=detect_topics(crop,current)
    prev_topics=detect_topics(crop,prior)
    # A fresh explicit crop question starts a new case, unless it is a crop-only reply.
    if crops and not crop_only and not has(current,r'\b(?:also|still|same|as i said|earlier|previous)\b'):
        # An explicit crop name can also occur in an answer to a clarification
        # (e.g. "my rice is 20 days old"). Keep case details when there is
        # topic overlap or the message supplies age/colour without a new topic.
        if now_topics and prev_topics and not set(now_topics)&set(prev_topics): return current
        if not now_topics and not has(current,FOLLOW+r'|\b(?:green|brown|flat|powder|raised|colour|color|border|roots?)\b'): return current
        if not prev_topics and not crop_only: return current
    # A new unrelated management request shouldn't inherit an earlier disease.
    if now_topics and prev_topics and not set(now_topics)&set(prev_topics) and has(current,r'\b(?:when|how)\b') and not has(current,FOLLOW): return current
    if not crop_only and not now_topics and not has(current,FOLLOW+r'|\b(?:green|brown|flat|powder|raised|colour|color|border|roots?)\b'): return current
    # Latest observations override earlier conflicting lesion descriptions.
    # e.g. "yellow stripes" then "yellow patches" should not diagnose stripe rust automatically.
    if has(current,r'\b(?:patches|patch|mottled|mosaic|blotches)\b') and not has(positive(current),r'\b(?:stripes?|stripe rust|yellow rust)\b'):
        prior=re.sub(r'\b(?:yellow\s+stripes?|stripes?\s+(?:are|is|look|looks)?\s*yellow|stripe rust|yellow rust)\b','yellow leaves',prior)
    if 'stripe_rust' in now_topics and not has(current,r'\bpatch(?:es)?\b'):
        prior=re.sub(r'\b(?:yellow\s+patch(?:es)?|mottled|mosaic|blotches)\b','yellow marks',prior)
    if current in prior: return prior[-800:]
    return (prior+' | '+current)[-800:]

def follow_up(crop,topic,case):
    if topic=='stripe_rust':
        if not has(case,r'\b(?:powder|pustules?|raised|rub|flat)\b'): return 'Do the stripes leave yellow-orange powder when you rub a leaf gently?'
    if topic=='yellowing':
        if not has(case,r'\b(?:powder|raised|flat|brown border|mottled|mosaic|pustules?)\b'): return 'Are the patches flat and green-yellow, brown-edged, or raised and powdery? This helps separate deficiency from leaf disease.'
        if not has(case,r'\b(?:old|older|new|young|lower|upper)\b'): return 'Did the yellowing start on the older lower leaves or on new leaves?'
    if topic=='growth':
        age=has(case,r'\b(?:\d+\s*(?:day|week|month)s?|seedling|tillering|flowering|transplanted|panicle)\b')
        colour=has(case,r'\b(?:yellow|green|brown|pale|colour|color)\b')
        if not age: return 'How many days or weeks ago was the crop planted or transplanted?'
        if not colour: return 'Are the leaves dark green, pale yellow, or marked with brown spots?'
        if not has(case,r'\b(?:weed|weeds|water|irrigation|soil|flooding)\b'): return 'Are weeds or uneven water levels noticeable in the weaker areas?'
    if topic=='disease':
        if not has(case,r'\b(?:yellow|brown|spots?|powder|dry|wilt|curl|black|rot)\b'):
            return 'What does the damage look like: spots, yellow leaves, dark stems, or wilting?'
    if topic=='pest' and not has(case,r'\b(?:white|black|green|brown|small|large|wing|wings|holes|sticky|caterpillar)\b'):
        return 'What do the insects look like, and where on the plant do you see them?'
    if topic in ('blast','brown_spot','blight','leaf_rust','whitefly','aphid','pest','curl','wilt') and not has(case,r'\b(?:spread|spreading|few|all|entire|whole field|some|plants affected)\b'):
        return 'Is the damage limited to a few plants or spreading across the field?'
    if topic in ('germination','seed') and not has(case,r'\b(?:days? ago|weeks? ago|\d+\s*(?:days?|weeks?)|planted|sown)\b'):
        return 'When did you sow the seed, and are the missing plants spread across the field or concentrated in patches?'
    if topic in ('water','nutrient','planting','yield') and not has(case,r'\b(?:district|village|lahore|multan|faisalabad|sahiwal|punjab|sindh|\d+\s*(?:days?|weeks?)|seedling|flowering|tillering|heading|stage)\b'):
        return 'Which district are you farming in, and what is the crop stage? I can use those details to narrow the guidance.'
    if topic=='overview':
        return 'What change did you notice first: leaf colour, spots, wilting, insects, or slow growth?'
    return None

def chat(predictor,retriever,query,crop_context=None,previous_question=None,greeting_period=None):
    current=normalize(query)
    crops=find_crops(current)
    crop=crops[0] if len(crops)==1 else crop_context
    base={'status':'needs_detail','crop':crop,'message':'','issue':None,'prediction':None,'steps':[],'sources':[],'follow_up':None,'choices':[],'context_query':previous_question,'generation_mode':'local retrieval + source-linked response','response_kind':'guidance','normalized_query':current,'retrieval':{'status':'not_run','policy':'answer_first'}}
    if re.fullmatch(GREETING,current,re.I):
        hello=greeting_text(current,greeting_period)
        if crop:
            return dict(base,message=f'{hello} You are growing {crop}. What would you like help with today?',choices=INTRO_CHOICES,context_query=crop)
        return dict(base,status='needs_crop',message=f'{hello} How can I help you today? Which crop are you growing?',choices=CROP_CHOICES)

    if re.fullmatch(r'(?:thank you|thanks|thankyou|shukriya|ok|okay|got it)[.! ]*',current):
        return dict(base,message='You’re welcome. If you notice any changes in the crop, tell me and I can help you check the next steps.')
    calculation=farm_calculation(current)
    if calculation:
        return dict(base,status='answered',message=calculation,issue='Seed amount calculation',response_kind='calculation',crop=crop,context_query=previous_question,generation_mode='deterministic calculation')
    if len(crops)>1 and has(current,r'\b(?:after|following|previous)\b'):
        crop=next((c for c in sorted(crops,key=lambda c:re.search(r'\b(?:'+CROPS[c]+r')\b',current).start())),crop)
        crops=[crop]
    if len(crops)>1 or (not crops and has(current,r'\b(?:'+OTHER+r')\b')):
        return dict(base,status='needs_crop',crop=None,context_query=None,message='I currently have agricultural guidance for wheat, rice and cotton. Please ask about one of these crops at a time.',choices=['Wheat','Rice','Cotton'])
    if has(current,r'\b(?:weather (?:today|tomorrow|forecast)|rain (?:today|tomorrow)|market price|price today|today.{0,20}price|mandi (?:rate|price)|current price|current market)\b'):
        return dict(base,status='no_evidence',message='For planning today’s farm work, check your district forecast and current mandi rate before scheduling irrigation, spraying, harvesting or selling. This offline assistant does not provide live weather or market-price data.')
    if not crop:
        return dict(base,status='needs_crop',crop=None,message='Of course, I can help. Which crop are you growing?',choices=CROP_CHOICES,context_query=current)
    if has(current,OFF_TOPIC):
        return dict(base,status='no_evidence',message='I can help with farming questions for wheat, rice and cotton. This question is outside my agricultural knowledge.')
    prior=normalize(previous_question or '')
    # Selecting a crop is not a question about crop care. Keep a symptom supplied
    # before crop selection; otherwise begin a fresh case and ask what happened.
    crop_only=bool(re.fullmatch(r'(?:my\s+)?(?:'+CROPS[crop]+r')[.! ]*',current,re.I))
    if crop_only:
        carry=bool(prior and crop_context is None and not find_crops(prior)
                   and not vague_request(prior) and detect_topics(crop,prior))
        if not carry:
            return dict(base,crop=crop,context_query=crop,message=f'You are growing {crop}. What is happening in your field, or what would you like to know?',choices=INTRO_CHOICES)
    # Vague requests have no observed symptom or actionable management topic.
    # A short request for next steps after a detailed question still uses its case.
    prior_crops=find_crops(prior)
    same_case=bool(prior and (not prior_crops or crop in prior_crops) and
                   (not crop_context or crop_context==crop))
    prior_topics=detect_topics(crop,prior) if same_case else []
    next_steps=has(current,r'\b(?:what (?:can|should) i do|what next|how (?:can|should|do) i|tell me more|what about|any solution)\b')
    affirmation=bool(re.fullmatch(r'(?:yes|yeah|yep|no|nope|sure|yes please)[.! ]*',current))
    if not crop_only and (vague_request(current) or (affirmation and not prior_topics)) and not (prior_topics and next_steps):
        second=vague_request(prior) and not re.fullmatch(r'(?:my\s+)?(?:'+CROPS[crop]+r')[.! ]*',prior,re.I) if prior else False
        if second:
            question=f'Let’s narrow it down. Which part of the {crop} plant looks affected: leaves, stems, roots, or the whole plant? Tell me what you can see.'
        else:
            question=f'I can help you work out what is wrong with your {crop}. What changes have you noticed in the plants?'
        return dict(base,crop=crop,context_query=current,message=question,choices=['Leaves','Stems','Roots','Whole plant'] if second else SYMPTOM_CHOICES)
    # If the farmer describes only the part of the plant, ask what is observed
    # on that part. Do not deliver a crop-care article before symptoms exist.
    part=re.fullmatch(r'(?:the |my )?(leaves?|stems?|roots?|whole plant|flowers?|bolls?|heads?)[.! ]*',current)
    if part and not prior_topics:
        name=part.group(1)
        if name.startswith('lea'):
            question='What do the leaves look like: yellow, spotted, curled, dry, or damaged by insects?'
            choices=['Yellow leaves','Leaf spots','Curled leaves','Visible insects']
        elif name.startswith('root'):
            question='Are the roots healthy and pale, dark or rotting, or damaged? Are plants also wilting?'
            choices=['Black roots','Root rot','Wilting']
        elif name.startswith('stem'):
            question='What do you see on the stems: holes, dark marks, broken stems, or wilting?'
            choices=['Holes in stems','Dark marks','Wilting']
        else:
            question=f'What change have you noticed in the {name}: unusual colour, poor growth, wilting, or insects?'
            choices=SYMPTOM_CHOICES
        return dict(base,crop=crop,context_query=(crop+' | '+prior+' | '+current)[-800:],message=question,choices=choices)
    # Short yes/no answers to the stripe-rust check refer to the question we
    # asked, not to an unrelated new topic. Preserve the observation explicitly.
    if same_case and 'stripe_rust' in prior_topics and not has(prior,r'\b(?:powder|pustules?|raised|rub|flat)\b'):
        if re.fullmatch(r'(?:yes|yeah|yep|yes it does|yes they do)[.! ]*',current):
            current='yes, yellow-orange powder when rubbed'
        elif re.fullmatch(r'(?:no|nope|no it does not|no they do not)[.! ]*',current):
            current='no powder when rubbed'
    case=merge_context(crop,current,previous_question,crops)
    base.update(crop=crop,context_query=case)
    topics=detect_topics(crop,case)
    pred=predictor.predict(crop,case)
    base['prediction']=pred
    if re.fullmatch(r'(?:my\s+)?(?:'+CROPS[crop]+r')[.! ]*',case):
        topics=[]  # broad crop guide below
    # For vague symptom queries use a multi-cause diagnostic guide, not a single diagnosis.
    specific=[t for t in topics if t not in ('growth','yellowing','disease','pest')]
    # Strong named symptoms take priority; generic leaf yellow/growth remains a triage case.
    available={t for doc in retriever.records['official'] if doc['crop']==crop for t in doc.get('topics',[])}
    ext=[t for t in extended_topics(crop,positive(case)) if t in available]
    # Recognize actual observed symptoms before interpreting a mentioned crop
    # stage (e.g. yellow leaves after transplanting is not a nursery question).
    diagnostic_ext={'stem_rust','head_blight','lodging','heat','leaf_folder','bakanae','false_smut','tungro','grain_quality','rats','boll_rot','fusarium','verticillium','bacterial_blight','seedling_disease','nematodes','armyworm','flood','stand'}
    primary=next((t for t in ext if t in diagnostic_ext),None)
    for t in ('stripe_rust','leaf_rust','smut','mildew','tan_spot','mosaic','sheath_blight','blast','blight','stem_borer','planthopper','zinc','salinity','mealybug','jassid','mites','whitefly','thrips','bollworm','curl','boll_drop','wilt','aphid','nitrogen'):
        if not primary and t in specific: primary=t; break
    if not primary and ext and not set(topics)&{'growth','yellowing','pest','disease'}:
        primary=ext[0]
    if primary=='whitefly' and 'aphid' in topics and has(case,r'\baphids?\b') and not has(case,r'\b(?:whitefly|whiteflies|white insects?)\b'): primary='aphid'
    if not primary:
        if 'brown_spot' in specific and ('growth' not in topics or has(case,r'\b(?:round|oval|circular)\b')): primary='brown_spot'
        elif any(t in topics for t in ('harvest','storage','germination','yield','seed','soil','root')): primary=next(t for t in ('storage','harvest','germination','yield','seed','soil','root') if t in topics)
        elif 'growth' in topics: primary='growth'
        elif 'yellowing' in topics: primary='yellowing'
        else: primary=next((t for t in ('weeds','water','nutrient','planting','pest','disease') if t in topics),None)
    # Management questions naming an input are not automatically deficiency diagnoses.
    if primary=='nitrogen' and has(current,r'\b(?:how much|when|which|how many|rate|dose|amount|per acre|apply|fertilizer)\b') and not has(positive(case),r'\b(?:yellow|pale|deficiency|stunted|slow growth)\b'):
        primary='nutrient'
    # If a crop has no matching specific passage, answer with a suitable crop guide,
    # not an unrelated disease. Generic no-topic cases may use strong lexical
    # evidence only when it clearly distinguishes the best candidate.
    if primary not in available: primary=None
    chemical_request=has(current,r'\b(?:spray|pesticide|insecticide|fungicide|herbicide|chemical|dose|medicine|mix)\b')
    if not primary and chemical_request: primary='spray_safety'
    # Management plans rather than deficiency or stress labels for routine input questions.
    routine=has(current,r'\b(?:how|when|which|schedule|plan|how much|apply|use|need|give)\b') and not has(positive(case),r'\b(?:yellow|pale|spots?|stunt\w*|slow growth|wilt\w*|dying|waterlog\w*|disease|deficien\w*)\b')
    if routine and primary=='water' and crop=='wheat': primary='first_water'
    if routine and primary=='nutrient' and 'nutrition_plan' in available: primary='nutrition_plan'

    retrieval_topics=[primary] if primary else []
    # Character and word similarity with a crop filter; only use curated evidence, never historical treatment answers.
    ranked=retriever.chat_rank(crop,expanded(case,topics),retrieval_topics,k=None,include_rejected=True)
    candidates=[r for r in ranked if r['eligible']][:30]
    aligned=[r for r in candidates if primary and primary in r.get('topics',[])]
    broad=primary in ('growth','yellowing','disease','pest','overview')
    if broad:
        triage=[r for r in aligned if r.get('role')=='triage']
        if primary=='yellowing': triage.sort(key=lambda r:'yellow' in r['problem'].lower(),reverse=True)
        if primary=='growth': triage.sort(key=lambda r:'growth' in r['problem'].lower(),reverse=True)
        selected=triage[:1]
        if not selected: selected=aligned[:1]
    else:
        selected=(aligned if primary else candidates)[:1]
    if not primary:
        # Avoid confident diagnoses from generic words or weak lexical overlap.
        # The general crop care passage answers unfamiliar descriptions safely.
        strong=bool(candidates and candidates[0]['normalized_score']>=.40 and
                    (len(candidates)==1 or candidates[0]['normalized_score']-candidates[1]['normalized_score']>=.035))
        if strong and candidates[0].get('role')!='specific':
            selected=candidates[:1]
        else:
            selected=[]
    if not selected:
        primary='overview'
        broad=True
        # Overview is a curated crop-level guide, not a claim that a symptom
        # matches a named disease. The response presents checks, not a diagnosis.
        guide=retriever.chat_rank(crop,case,['overview'],k=None)
        selected=[r for r in guide if 'overview' in r.get('topics',[])][:1]
    if not selected:
        # Only unreachable for the supplied index (all three crops have guides).
        return dict(base,status='no_evidence',message='Start by comparing affected and healthy plants, examining leaf colour, roots, soil moisture and visible insects. If damage is spreading, take a plant sample to your district agriculture office.')
    top=selected[0]
    if broad:
        # Retrieve diverse linked supporting evidence for practical checks, not several
        # competing specific diagnoses labelled as certain.
        supports=[r for r in aligned if r['id']!=top['id'] and r.get('role')!='triage']
        if primary=='yellowing' and crop=='wheat': supports.sort(key=lambda r:r.get('role')=='support',reverse=True)
        if primary=='growth' and crop=='rice':
            # Slow growth is nonspecific: cover weed competition and nutrient/soil testing.
            supports.sort(key=lambda r:('weeds' in r.get('topics',[]),'zinc' in r.get('topics',[]),r['score']),reverse=True)
        selected+=supports[:2]
    else:
        selected += [r for r in aligned if r['id']!=top['id'] and r['problem']==top['problem']][:2]
    management={'weeds','water','nutrient','planting','harvest','storage','seed','germination','yield','soil','overview','seed_depth','seed_rate','first_water','land_prep','heat','lodging','rotation','nutrition_plan','stand','variety','direct_seed','transplant','awd','flood','rats','harvest_timing','seed_health','storage_moisture','flower_water','scouting','picking_quality','grain_quality','spray_safety'}
    current_topics=detect_topics(crop,current)
    extra=[t for t in current_topics if t in management and t!=primary and t not in ({'water'} if primary in ('first_water','awd','flower_water','flood') else {'nutrient'} if primary=='nutrition_plan' else set())]
    if len(extra) and has(current,r'\b(?:and|also|plus|both)\b') and (primary in management or has(current,r'\b(?:how|when|which|what|should)\b')):
        secondary=extra[0]
        if routine and secondary=='nutrient' and 'nutrition_plan' in available: secondary='nutrition_plan'
        if routine and secondary=='water' and crop=='wheat': secondary='first_water'
        extra_rank=retriever.chat_rank(crop,expanded(case,[secondary]),[secondary],k=30)
        extra_doc=next((r for r in extra_rank if secondary in r.get('topics',[]) and r['id'] not in {d['id'] for d in selected}),None)
        if extra_doc: selected=selected[:1]+[extra_doc]
    # If a chemical was asked for, include conservative product-label guidance
    # without displacing the main crop-specific actions.
    if chemical_request and primary!='spray_safety':
        safe=next((r for r in retriever.chat_rank(crop,case,['spray_safety'],k=None) if 'spray_safety' in r['topics']),None)
        if safe and safe['id'] not in {r['id'] for r in selected}: selected=selected[:2]+[safe]
    # Include only distinct actions, and attach the actual source behind every step.
    steps=[]; seen=set()
    for i,r in enumerate(selected):
        actions=r.get('actions',[])
        if 'spray_safety' in r.get('topics',[]): actions=actions[:2]
        elif broad and i>0 and len(actions)>1: actions=actions[1:2]
        else: actions=actions[:(4 if i==0 else 1 if broad else 3)]
        for action in actions:
            if action not in seen: seen.add(action); steps.append({'text':action,'source_id':r['id']})
    note=''
    if broad and primary=='yellowing' and has(current,r'\bflat\b'):
        note='Flat patches are useful information. Check the individual marks rather than assuming stripe rust from yellow colour alone. '
    if broad and primary=='yellowing' and has(case,r'\b(?:new|young|upper)\b') and has(case,r'\b(?:old|older|lower)\b'):
        note='Because you said both new and old leaves have patches, I would not assume nitrogen deficiency from colour alone. '
    if broad and has(case,r'\b(?:soil (?:is )?normal|normal soil|soil moisture (?:is )?normal|soil (?:is )?fine)\b'):
        note+='Normal-looking soil makes obvious waterlogging or dryness less likely, but it does not rule out a nutrient or root problem. '
    if broad and primary=='yellowing' and has(current,r'\bpatch(?:es)?\b') and previous_question and not has(current,r'\b(?:old|new|older|younger)\b'):
        note+='The patchy pattern is useful: check individual marks rather than treating all yellowing as a fertilizer issue. '
    if primary=='stripe_rust': note='Yellow stripes on wheat can be a sign of stripe rust. '
    if broad and primary=='growth':
        note='Slow growth can have more than one cause. Here are the most useful checks before changing fertilizer or irrigation. '
        age=re.findall(r'\b\d+\s*(?:days?|weeks?|months?)\b',case)
        if age:
            note=f'At the age you reported ({age[-1]}), compare plants of the same age and establishment method. '
        if has(case,r'\b(?:leaves (?:are|look) green|green leaves|dark green)\b') and not has(case,r'\b(?:yellow|pale|brown)\b'):
            note+='Green leaves make classic nitrogen-yellowing symptoms less evident. Check weeds, water distribution and roots rather than automatically adding urea. '
    message=note+top['text']
    second_topic=next((r for r in selected if r['problem']!=top['problem'] and primary in management and not set(r.get('topics',[]))&{primary}),None)
    if second_topic: message+=' Also: '+second_topic['text']
    if broad and primary!='overview': message+=' These checks can help identify the cause before treatment.'
    elif primary not in management: message+=' Check the symptoms against your plants before deciding on treatment.'
    return dict(base,status='answered',retrieval={'status':'matched','policy':'answer_first'},issue=top['problem'],message=message,steps=steps[:8],sources=selected,follow_up=follow_up(crop,primary,case),response_kind='triage' if (broad or primary in management) else 'guidance')
