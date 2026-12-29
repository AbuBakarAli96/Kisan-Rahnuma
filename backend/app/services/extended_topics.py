"""Additional crop-specific intents. Patterns cover concepts, not exact questions."""
import re
PATTERNS = {
 'wheat':{
  'stem_rust':r'stem rust|black rust|rust (?:on|in) (?:the )?stems?',
  'head_blight':r'fusarium head blight|head scab|scab|bleached (?:heads?|spikelets?)|pink (?:mold|mould|heads?)',
  'lodging':r'lodg(?:ing|ed)|(?:plants?|crop|stems?|wheat) (?:has |have |is |are )?(?:fallen|falling|leaning|bent|flattened)|fall(?:en|ing) over',
  'heat':r'heat(?: stress|wave)?|hot weather|high temperature|shriveled grains?|shrivelled grains?',
  'first_water':r'first (?:water|watering|irrigation)|crown root|(?:water|irrigation) (?:schedule|timing)|(?:when|how often).{0,25}(?:water|irrigat)',
  'seed_depth':r'seed(?:ing)? depth|sowing depth|how deep|deep sowing|too deep|shallow sowing|seed placement',
  'seed_rate':r'seed rate|seeding rate|how (?:much|many).{0,18}seeds?|seeds? (?:per|for) (?:acre|hectare)|kg of seed',
  'stand':r'thin stand|sparse stand|few (?:plants|tillers)|low plant population|gaps in (?:rows|field)|replant|re-sow',
  'nutrition_plan':r'(?:fertilizer|npk|urea|dap) (?:schedule|plan|timing)|when.{0,20}(?:fertilizer|urea|dap)',
 },
 'rice':{
  'tungro':r'tungro|rice virus|yellow orange (?:leaves|leaf)',
  'leaf_folder':r'leaf ?folder|folded leaves|leaves (?:are )?(?:folded|rolled)|white (?:scrapes|scraped marks)|silk in leaves',
  'bakanae':r'bakanae|foolish seedling|(?:unusually|abnormally|very) tall (?:plants?|seedlings?)|tall pale rice|(?:unusually|abnormally) tall and pale',
  'false_smut':r'false smut|spore balls?|(?:green|orange|black) balls? (?:on|instead of) grains?',
  'grain_quality':r'discolou?red grains?|black grains?|dark grains?|(?:grain|grains) (?:are )?(?:black|brown|discolou?red)|grain spots|grain quality',
  'rats':r'rats?|mice|rodents?|rat holes?|burrows?',
  'awd':r'\bawd\b|alternate wetting|wetting and drying|save (?:irrigation )?water|water saving|water tube',
  'flood':r'flood(?:ed|ing)?|submerged|too much water|deep water|uneven water|waterlog(?:ged|ging)',
  'direct_seed':r'\bdsr\b|direct[- ]seed(?:ed|ing)?|direct sowing|seed drill',
  'transplant':r'transplant(?:ing|ed)?|nursery|seedling age',
  'variety':r'variet(?:y|ies)|basmati|hybrid rice|coarse rice|best seed|sowing (?:date|time|month)|when.{0,20}(?:sow|plant)',
  'harvest_timing':r'harvest (?:time|timing|ready)|when.{0,20}(?:harvest|cut)|ripe panicles?',
  'storage_moisture':r'grain moisture|storage moisture|dry(?:ing)? paddy|dry(?:ing)? rice|storing rice|store rice|grain storage',
  'seed_health':r'certified seed|seed quality|seed purity|seed health|germination test',
 },
 'cotton':{
  'bacterial_blight':r'bacterial blight|angular leaf spot|black ?arm|black ?leg|angular spots?',
  'boll_rot':r'boll rot|rott(?:ed|ing|en) bolls?|black bolls?|bolls? (?:are )?(?:black|rotting|decaying)',
  'fusarium':r'fusarium|brown (?:vascular|inside stem)|brown inside (?:the )?stem',
  'verticillium':r'verticillium|yellow(?:ing)? between (?:the )?veins|interveinal yellowing',
  'seedling_disease':r'damping[- ]off|seedling rot|seedlings? (?:are )?(?:dying|dead)|stem base lesion|rotted seeds?',
  'nematodes':r'nematodes?|root[- ]knot|galls?|swollen roots?',
  'armyworm':r'armyworms?|caterpillars?|leaves (?:are )?eaten|chewed leaves|leaf holes',
  'flower_water':r'(?:water|irrigation|irrigate|watering).{0,35}(?:flowering|fruiting|boll formation)|(?:flowering|fruiting|boll formation).{0,35}(?:water|irrigation|irrigate)',
  'stand':r'thinning|plant population|thin stand|sparse stand|gap filling',
  'nutrition_plan':r'(?:fertilizer|npk|urea|dap) (?:schedule|plan|timing)|when.{0,20}(?:fertilizer|urea|dap)',
  'scouting':r'scout(?:ing)?|monitor(?:ing)? pests?|pest counts?|beneficial insects|natural enemies',
  'picking_quality':r'lint quality|cotton quality|contaminat(?:ion|ed)|clean picking|dirty cotton|wet cotton',
  'seed_health':r'certified seed|seed quality|seed treatment|germination test|seed health',
 }
}
COMMON={'rotation':r'crop rotation|rotate crops?|previous crop|crop sequence|crop after|stubble|residue management',
        'land_prep':r'land prep(?:aration)?|prepare (?:the )?(?:land|field|soil)|seedbed|plough(?:ing)?|plow(?:ing)?|tillage|levell?ing|bed and furrow|ridge planting'}
# Higher-priority specific or management intents; only use topics indexed for that crop.
def extended_topics(crop,text):
    return [topic for topic,pat in {**PATTERNS.get(crop,{}),**COMMON}.items() if re.search(r'\b(?:'+pat+r')\b',text,re.I)]
