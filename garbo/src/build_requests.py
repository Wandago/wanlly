import json
shots=json.load(open('plan/shots.json'))
STY=['eabd8497-65aa-4be0-9982-7732aa9abbce','0d4104e0-db96-4e3a-9005-8a20242d1f5a','131bad54-b1cf-453c-9519-9c14e60ae8aa']
REF={'juan':['832ed191-e66f-4cda-bc7c-a5b49d8626d4','cb1c08df-5f70-41af-80a0-61e7cfc6a141'],
     'handler_de':['b78fdc45-b2b9-4f9a-a3a8-39215a317401'],'handler_uk':['91da9bd7-6a5b-44ac-8ff2-ef70bb25562d'],
     'dictator':['34828b75-a87c-49e5-addc-6830837b2a2b'],'agents':['15b784ad-b384-4346-ac93-2a5ecc0ff4b9']}
DESC={'juan':"JUAN: thin man, absurdly tall egg-shaped shiny bald head, slick black hair only above big ears, small hooded sleepy eyes, long thin nose, THIN BLACK PENCIL MOUSTACHE, stubble dots, cream double-breasted trench coat, cobalt tie",
'handler_de':"GERMAN HANDLER: HUGE man, boulder-shaped jowly head, double chin, gold monocle on a chain, bulb nose, heavy brows, one gold tooth, dark cobalt peaked cap with red band, dark cobalt tunic with gold buttons and red collar tabs, no Nazi symbols",
'handler_uk':"BRITISH HANDLER: SHORT round man, black bowler hat, round face with blotchy rosy cheeks, huge pale cream walrus moustache, ginger side hair, red-and-gold plaid waistcoat, cobalt tweed jacket, red bow tie",
'dictator':"DICTATOR: caricature WWII dictator, small square black toothbrush moustache, side-parted black hair with a forelock, small hooded eyes, plain cobalt uniform jacket, black tie, plain red armband with NO symbol",
'agents':"IMAGINARY AGENTS: flat cream paper cut-out men with dashed red-ink outlines and simple faces, like paper dolls"}
HEAD=("A frame from the same hand-drawn animated short as the first three reference images: copy their exact rendering - flat cel-animation colour, crisp thin dark-brown ink contours, flat two-tone shading with hard shadow shapes, posterised painterly backgrounds with glowing light shafts and soft depth haze, warm film grain, dense hand-drawn pattern and tick texture on clothing; cobalt and periwinkle blues against salmon-pink light and cream, gold and red accents. Never copy characters from those three images. "
      "Caricature cast: big lumpy heads, small crowded features, small hooded eyes with lilac whites and thick lash lines, salmon-pink skin.")
TAIL=" Vertical 9:16 composition, keep the lower fifth of the frame free of faces. No text, no letters, no captions, no watermark."
reqs=[]
for s in shots:
    cast=[c for c in s['cast'] if c in REF]
    med=[{'value':v,'role':'image_references'} for v in STY]
    for c in cast:
        med+= [{'value':v,'role':'image_references'} for v in REF[c]]
    cd=' '.join(f"{DESC[c]} (see its character reference)." for c in cast)
    p=HEAD+(' Characters: '+cd if cd else '')+' SHOT: '+s['image_prompt']+TAIL
    reqs.append({'index':s['n'],'params':{'model':'nano_banana_pro','resolution':'2k','aspect_ratio':'9:16','use_unlim':False,'medias':med,'prompt':p}})
json.dump(reqs,open('plan/image_requests.json','w'),indent=0)
for i in range(0,len(reqs),12):
    json.dump(reqs[i:i+12],open(f'plan/batch_{i//12}.json','w'))
print(len(reqs), [len(json.dumps(reqs[i:i+12])) for i in range(0,len(reqs),12)])
