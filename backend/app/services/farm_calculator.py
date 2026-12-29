import re
from decimal import Decimal, InvalidOperation
def farm_calculation(text):
    """Calculate seed quantities only when the farmer supplies both area and seed rate."""
    if not re.search(r'\b(?:seed|seeds)\b',text): return None
    if re.search(r'\b(?:pesticide|herbicide|fungicide|spray|poison|chemical|fertilizer|urea)\b',text): return None
    m=re.search(r'\b(\d+(?:\.\d+)?)\s*(?:kg|kilograms?)\s*(?:of\s+)?(?:seeds?\s+)?(?:per|/)\s*acre\b',text)
    a=re.search(r'\b(\d+(?:\.\d+)?)\s*acres?\b',text)
    if not m or not a: return None
    try:
        rate,area=Decimal(m.group(1)),Decimal(a.group(1))
        if not (0<rate<=100000 and 0<area<=1000000): return None
        def fmt(x): return format(x.normalize(),'f')
        total=fmt(rate*area)
        return f'Using the seed rate you supplied: {fmt(area)} acres × {fmt(rate)} kg per acre = {total} kg of seed. This calculates the amount using your rate; it is not a recommendation that this rate is right for your crop.'
    except InvalidOperation: return None
